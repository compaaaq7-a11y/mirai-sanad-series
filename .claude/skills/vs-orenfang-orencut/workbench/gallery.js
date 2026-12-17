(() => {
  const list = document.getElementById('dock-list');
  const search = document.getElementById('dock-search');
  const count = document.getElementById('dock-count');
  const status = document.getElementById('dock-message');
  const prompt = document.getElementById('dock-prompt');
  const promptText = document.getElementById('dock-prompt-text');
  const promptStatus = document.getElementById('dock-prompt-status');
  const libraryVideo = document.getElementById('video');
  const viewSearch = new Map();
  let data;
  let request;
  let active;
  let view;
  const el = (tag, cls, text) => Object.assign(document.createElement(tag), {className:cls, ...(text === undefined ? {} : {textContent:text})});
  const episode = slot => /^\d+$/.test(String(slot)) ? `第 ${slot} 期` : slot;
  const note = text => { status.hidden = !text; status.textContent = text || ''; };
  function markSelected() {
    const id = new URLSearchParams(location.search).get('id');
    for (const link of list.querySelectorAll('.dock-detail')) {
      if (view === false && link.closest('.dock-card').dataset.id === id) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    }
  }
  function showPrompt(item) {
    const url = path => new URL(path, location.origin).href;
    const studio = item.publicStudio || url(`/studio.html?id=${encodeURIComponent(item.id)}#library`);
    promptText.value = [
      `以 OrenCut ${item.id} 号组件「${item.title}」为参考，按下面的要求制作动效。`,
      '',
      '我希望的效果：[在这里写画面怎么动、标题内容、节奏、时长或替换素材]',
      '',
      `组件 Studio：${studio}`,
      ...(item.sourceZip ? [`单组件 ZIP：${url(item.sourceZip)}`] : []),
      `静音预览（本机）：${url('/' + item.video)}`,
      '如果你不能访问本机链接，请告诉我需要上传预览视频、素材还是组件 ZIP；不要假设已看到。',
    ].join('\n');
    promptStatus.textContent = '';
    prompt.showModal();
  }
  document.getElementById('dock-prompt-dismiss').addEventListener('click', () => prompt.close());
  promptText.addEventListener('input', () => { promptStatus.textContent = ''; });
  document.getElementById('dock-prompt-copy').addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(promptText.value);
      promptStatus.textContent = '已复制';
    } catch {
      promptText.focus();
      promptText.select();
      promptStatus.textContent = '已选中文本，请按 ⌘C 或 Ctrl+C 复制。';
    }
  });
  function stop(restorePoster = true) {
    if (!active) return;
    const {card,video,image,item} = active;
    video.pause();
    card.setAttribute('aria-pressed', 'false');
    card.setAttribute('aria-label', `播放 ${item.title}`);
    if (restorePoster) {
      video.hidden = true;
      image.hidden = false;
      active = null;
    }
  }
  function makeCard(item, index) {
    const frame = el('article','dock-card');
    frame.dataset.id = item.id;
    const card = el('button','dock-preview-toggle');
    card.type = 'button';
    card.setAttribute('aria-label', `播放 ${item.title}`);
    card.setAttribute('aria-pressed', 'false');
    const picture = el('span',`dock-picture${item.portrait ? ' is-portrait' : ''}`);
    const image = el('img','dock-poster');
    image.src = '/' + item.poster;
    image.alt = '';
    image.loading = index < 5 ? 'eager' : 'lazy';
    image.decoding = 'async';
    const video = el('video','dock-preview');
    video.hidden = true;
    video.muted = true;
    video.defaultMuted = true;
    video.playsInline = true;
    video.loop = true;
    video.preload = 'none';
    video.setAttribute('aria-hidden', 'true');
    const play = el('span','dock-play');
    play.setAttribute('aria-hidden','true');
    picture.append(image,video,play);
    if (Number.isFinite(item.seconds)) picture.append(el('span','dock-duration',`${Number(item.seconds.toFixed(1))} 秒`));
    const details = el('div','dock-copy');
    const actions = el('div','dock-card-actions');
    const help = el('button','dock-ai','给 AI');
    help.type = 'button';
    help.setAttribute('aria-label','给 AI 用法');
    help.setAttribute('aria-haspopup','dialog');
    help.title = '给 AI 的用法';
    help.addEventListener('click', () => showPrompt(item));
    actions.append(el('span','dock-meta',[item.group,episode(item.slot),item.version].filter(Boolean).join(' · ')),help);
    const title = el('div','dock-card-title');
    const detailLink = el('a','dock-detail',item.title);
    detailLink.href = `?id=${encodeURIComponent(item.id)}#library`;
    detailLink.title = '在中间查看组件设置';
    detailLink.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      const studio = globalThis.orencutStudio;
      if (!studio) { note('组件设置正在加载，请稍后再试。'); return; }
      try {
        stop();
        studio.select(item.id);
        note('');
        markSelected();
      } catch (error) { note(error.message); }
    });
    title.append(el('span','dock-title-static',item.title),detailLink);
    details.append(title,actions);
    card.append(picture);
    frame.append(card,details);
    video.addEventListener('error', () => {
      if (active?.card !== card) return;
      stop();
      note('该组件暂时无法预览。');
    });
    card.addEventListener('click', async () => {
      note('');
      if (active?.card === card && !video.paused) { stop(false); return; }
      if (active?.card !== card) stop();
      if (view === false) libraryVideo.pause();
      active = {card,video,image,item};
      if (!video.hasAttribute('src')) { video.poster = image.src; video.src = '/' + item.video; }
      image.hidden = true;
      video.hidden = false;
      card.setAttribute('aria-pressed','true');
      card.setAttribute('aria-label',`暂停 ${item.title}`);
      try { await video.play(); }
      catch (error) {
        if (active?.card !== card || error.name === 'AbortError') return;
        stop();
        note('该组件暂时无法预览。');
      }
    });
    return frame;
  }
  function draw() {
    if (!data) return;
    stop();
    const terms = search.value.toLocaleLowerCase().trim().replace(/^#(?=\d)/, '').split(/\s+/).filter(Boolean);
    const matches = data.filter(item => {
      const text = [item.id,item.title,item.group,episode(item.slot),item.version,...(item.keywords ?? [])].join(' ').toLocaleLowerCase();
      return terms.every(term => text.includes(term) || item.id === term.padStart(2,'0'));
    });
    list.replaceChildren(...matches.map(makeCard));
    list.scrollTop = 0;
    count.textContent = `${matches.length} / ${data.length}`;
    note(matches.length ? '' : '没有匹配的组件。');
    markSelected();
  }
  search.addEventListener('input', draw);
  libraryVideo.addEventListener('play', () => { if (view === false) stop(); });
  new MutationObserver(markSelected).observe(document.getElementById('name'), {childList:true});
  window.addEventListener('orencut:mode', event => {
    if (view !== event.detail) {
      stop();
      if (view !== undefined) viewSearch.set(view, search.value);
      view = event.detail;
      const nextSearch = viewSearch.get(view) ?? '';
      if (search.value !== nextSearch) { search.value = nextSearch; draw(); }
      else markSelected();
    }
    if (data || request) return;
    note('正在加载组件库…');
    request = fetch('/_workbench/gallery.json')
      .then(reply => { if (!reply.ok) throw new Error('Gallery request failed'); return reply.json(); })
      .then(rows => { data = rows; draw(); })
      .catch(() => { note('组件库没能加载，请刷新后重试。'); })
      .finally(() => { request = null; });
  });
})();

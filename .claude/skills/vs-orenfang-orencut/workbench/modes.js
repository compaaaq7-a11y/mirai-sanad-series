(() => {
  const libraryButton = document.getElementById('mode-library');
  const cutButton = document.getElementById('mode-cut');
  const library = document.getElementById('workbench-library');
  const cut = document.getElementById('workbench-cut');
  const gallery = document.getElementById('cut-gallery');
  const frame = document.getElementById('cut-frame');
  const loading = document.getElementById('cut-loading');
  const brand = document.getElementById('workbench-brand');
  const editorOrigin = frame.dataset.editorOrigin;
  const storageKey = 'orencut.cut.project';
  const validProject = id => typeof id === 'string' && /^[A-Za-z0-9_-]{12}$/.test(id);

  function editorEntry() {
    let project;
    try { project = sessionStorage.getItem(storageKey); } catch { /* Storage may be disabled. */ }
    return validProject(project) ? `/_workbench/open?project=${encodeURIComponent(project)}` : '/_workbench/open';
  }

  window.addEventListener('message', event => {
    if (event.source !== frame.contentWindow || event.origin !== editorOrigin || event.data?.type !== 'orencut:cut-project') return;
    const {project} = event.data;
    if (!validProject(project) && project !== null) return;
    try {
      if (project === null) sessionStorage.removeItem(storageKey);
      else sessionStorage.setItem(storageKey, project);
    } catch { /* Without storage the server resumes the most recent project. */ }
  });

  function render() {
    const editing = location.hash !== '#library';
    const destination = editing ? cut : library;
    if (gallery.parentElement !== destination) destination.prepend(gallery);
    library.hidden = editing;
    cut.hidden = !editing;
    libraryButton.setAttribute('aria-pressed', !editing);
    cutButton.setAttribute('aria-pressed', editing);
    if (editing) {
      library.querySelector('video').pause();
      if (!frame.hasAttribute('src')) frame.src = editorEntry();
    }
    window.dispatchEvent(new CustomEvent('orencut:mode', {detail:editing}));
  }

  function select(which) {
    const next = new URL(location.href);
    next.hash = which;
    if (location.href !== next.href) history.pushState(null, '', next);
    render();
  }

  libraryButton.addEventListener('click', () => select('library'));
  cutButton.addEventListener('click', () => select('cut'));
  brand.addEventListener('click', () => { if (location.hash === '#library') select('cut'); });
  window.addEventListener('hashchange', render);
  frame.addEventListener('load', () => {
    if (!frame.hasAttribute('src')) return;
    loading.hidden = true;
    frame.contentWindow?.postMessage({type:'orencut:track-cut-project'}, editorOrigin);
  });
  render();
})();

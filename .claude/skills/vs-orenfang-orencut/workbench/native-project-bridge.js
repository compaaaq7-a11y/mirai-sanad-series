(() => {
  if (window.parent === window) return;
  let hostOrigin;
  function report() {
    if (!hostOrigin) return;
    const project = /^\/projects\/([A-Za-z0-9_-]{12})(?:\/|$)/.exec(location.pathname)?.[1] ?? null;
    window.parent.postMessage({type:'orencut:cut-project', project}, hostOrigin);
  }
  window.addEventListener('message', event => {
    if (event.source !== window.parent || !/^http:\/\/127\.0\.0\.1:\d+$/.test(event.origin)
        || event.data?.type !== 'orencut:track-cut-project') return;
    hostOrigin = event.origin;
    report();
  });
  // The pinned OpenFilm editor emits popstate for its in-app project switches as well as Back/Forward.
  window.addEventListener('popstate', report);
})();

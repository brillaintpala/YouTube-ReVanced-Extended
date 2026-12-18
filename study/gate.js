(() => {
  if (!['m.youtube.com','www.youtube.com'].includes(location.hostname)) return null;
  if (!window.studyGate) {
    const gate = window.studyGate = { approved: '', pending: null };
    function identify(url) {
      if (url.pathname === '/watch') return url.searchParams.get('v');
      if (/^\/(shorts|live)\//.test(url.pathname)) return url.pathname.split('/')[2];
    }
    document.addEventListener('click', event => {
      const a = event.target.closest('a[href]');
      if (!a) return;
      const id = identify(new URL(a.href));
      if (!id || id === gate.approved) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      const card = a.closest('ytm-video-with-context-renderer,ytm-compact-video-renderer,ytm-video-renderer,yt-lockup-view-model,ytm-shorts-lockup-view-model');
      const title = card?.querySelector('h3,h4,.yt-lockup-metadata-view-model__title')?.textContent || a.getAttribute('aria-label') || a.textContent;
      gate.pending = [id, title.trim().slice(0,300)];
    }, true);
    document.addEventListener('play', event => {
      if (event.target instanceof HTMLMediaElement && (!gate.approved || identify(new URL(location.href)) !== gate.approved)) event.target.pause();
    },true);
  }
  const gate = window.studyGate;
  gate.approved = APPROVED_ID;
  const v = document.querySelector('video');
  const allowed = gate.approved && location.pathname === '/watch' && new URL(location.href).searchParams.get('v') === gate.approved;
  if (v && !allowed) v.pause();
  const pending = gate.pending;
  gate.pending = null;
  return [pending, allowed && v && !v.paused ? Array.from(document.querySelectorAll('.ytp-caption-segment'),n => n.textContent).join(' ').slice(0,500) : ''];
})()

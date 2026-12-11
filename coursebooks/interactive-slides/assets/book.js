// Interactive slides for statistics: copy buttons, live previews, the contents menu, the recipe filter.
(function () {
  var live = document.getElementById('live');
  function say(t) { if (live) { live.textContent = ''; setTimeout(function () { live.textContent = t; }, 30); } }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
    return new Promise(function (ok, no) {
      var ta = document.createElement('textarea'); ta.value = text; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy') ? ok() : no(); } catch (e) { no(e); }
      document.body.removeChild(ta);
    });
  }
  document.addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-copy]');
    if (b) {
      var src = document.getElementById(b.getAttribute('data-copy')); if (!src) return;
      var label = b.getAttribute('data-label') || b.textContent; b.setAttribute('data-label', label);
      copyText(src.textContent).then(function () { b.textContent = 'Copied'; say('Copied to the clipboard.'); },
                                     function () { b.textContent = 'Press Ctrl+C'; say('Copy did not work. Select the code and copy it.'); var r = document.createRange(); r.selectNodeContents(src); var s = getSelection(); s.removeAllRanges(); s.addRange(r); });
      setTimeout(function () { b.textContent = label; }, 1800);
      return;
    }
    var fo = ev.target.closest('[data-fold]');
    if (fo) { var card = fo.closest('.codecard'), isOpen = card.classList.toggle('open'); fo.setAttribute('aria-expanded', isOpen ? 'true' : 'false'); fo.textContent = isOpen ? 'Hide setup lines' : 'Show setup lines'; return; }
    var r = ev.target.closest('[data-run]');
    if (r) {
      var stage = r.closest('.stage'), f = document.createElement('iframe');
      f.src = r.getAttribute('data-run'); f.title = r.getAttribute('data-title') || 'Live slides'; f.setAttribute('allow', 'fullscreen'); f.setAttribute('loading', 'lazy');
      stage.innerHTML = ''; stage.appendChild(f); f.focus(); say('The live slides are loaded. Use the arrow keys to move between slides.');
      return;
    }
    var m = ev.target.closest('.menu');
    if (m) { var open = document.body.classList.toggle('nav-open'); m.setAttribute('aria-expanded', open ? 'true' : 'false'); return; }
    var c = ev.target.closest('[data-filter]');
    if (c) {
      var want = c.getAttribute('data-filter');
      document.querySelectorAll('[data-filter]').forEach(function (x) { x.setAttribute('aria-pressed', x === c ? 'true' : 'false'); });
      var shown = 0;
      document.querySelectorAll('[data-level]').forEach(function (t) { var on = want === 'All' || t.getAttribute('data-level') === want; t.hidden = !on; if (on) shown++; });
      say(shown + ' recipes shown.');
    }
  });
  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape' && document.body.classList.contains('nav-open')) { document.body.classList.remove('nav-open'); var m = document.querySelector('.menu'); if (m) { m.setAttribute('aria-expanded', 'false'); m.focus(); } }
  });
})();

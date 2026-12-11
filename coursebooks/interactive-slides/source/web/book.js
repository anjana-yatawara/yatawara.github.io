// Interactive slides for statistics: copy buttons, live previews, full screen, the contents menu, the slide finder.
(function () {
  var live = document.getElementById('live');
  function say(t) { if (live) { live.textContent = ''; setTimeout(function () { live.textContent = t; }, 30); } }

  function run(stage, b) {
    var f = document.createElement('iframe');
    f.src = b.getAttribute('data-run') || b.getAttribute('data-full'); f.title = b.getAttribute('data-title') || 'Live slides'; f.setAttribute('allow', 'fullscreen');
    stage.innerHTML = ''; stage.appendChild(f); return f;
  }
  var find = document.getElementById('find');
  if (find) find.addEventListener('input', function () {
    var q = find.value.trim().toLowerCase().replace(/\s+/g, ' '), shown = 0, tiles = document.querySelectorAll('.tile[data-text]');
    var phrase = [].some.call(tiles, function (t) { return t.getAttribute('data-text').indexOf(q) >= 0; });
    tiles.forEach(function (t) { var x = t.getAttribute('data-text'), on = !q || (phrase ? x.indexOf(q) >= 0 : q.split(' ').every(function (w) { return x.indexOf(w) >= 0; })); t.hidden = !on; if (on) shown++; });
    document.querySelectorAll('.group').forEach(function (g) { g.hidden = !g.querySelector('.tile:not([hidden])'); });
    document.querySelector('.empty').hidden = shown > 0;
    clearTimeout(find._t); find._t = setTimeout(function () { say(shown + (shown === 1 ? ' slide' : ' slides') + ' shown.'); }, 400);
  });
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
    if (r) { var f = run(r.closest('.stage'), r); f.focus(); say('The live slides are loaded. Use the arrow keys to move between slides.'); return; }
    var fu = ev.target.closest('[data-full]');
    if (fu) {
      var st = fu.closest('.card').querySelector('.stage'), fr = st.querySelector('iframe') || run(st, fu);
      if (st.requestFullscreen) st.requestFullscreen().then(function () { fr.focus(); }, function () { window.open(fu.getAttribute('data-full'), '_blank', 'noopener'); });
      else if (st.webkitRequestFullscreen) { st.webkitRequestFullscreen(); fr.focus(); }
      else window.open(fu.getAttribute('data-full'), '_blank', 'noopener');
      return;
    }
    var m = ev.target.closest('.menu');
    if (m) { var open = document.body.classList.toggle('nav-open'); m.setAttribute('aria-expanded', open ? 'true' : 'false'); return; }
  });
  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape' && document.body.classList.contains('nav-open')) { document.body.classList.remove('nav-open'); var m = document.querySelector('.menu'); if (m) { m.setAttribute('aria-expanded', 'false'); m.focus(); } }
  });
})();

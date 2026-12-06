/* The interactive figures of the talk article "What Do Large Language Models Add to Statistical Forecasts?".
   Data: window.LV_DATA (llm-volatility.data.js) and llm-volatility.days.json. Both files are written by
   code/make_web_article.py of the study from its result tables. No result is typed into this file. */
(function () {
  'use strict';
  var D = window.LV_DATA;
  if (!D) return;
  var NS = 'http://www.w3.org/2000/svg';
  var C = { shown: '#1a73e8', hidden: '#e8710a', shuf: '#9334e6', net: '#9334e6', netfull: '#d81b60',
            normal: '#0097a7', student: '#d81b60', ink: '#202124', ink3: '#5f6368', grid: '#e8eaed',
            axis: '#9aa0a6', real: '#80868b' };
  var MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var DAYN = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];

  /* ------------------------------------------------------------------ helpers */
  function h(tag, attrs, parent, html) {
    var e = document.createElement(tag), k;
    if (attrs) for (k in attrs) { if (k === 'class') e.className = attrs[k]; else if (k === 'text') e.textContent = attrs[k]; else e.setAttribute(k, attrs[k]); }
    if (html != null) e.innerHTML = html;
    if (parent) parent.appendChild(e);
    return e;
  }
  function s(tag, attrs, parent) {
    var e = document.createElementNS(NS, tag), k;
    if (attrs) for (k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function st(parent, x, y, str, attrs) {
    var a = { x: x, y: y }, k;
    if (attrs) for (k in attrs) a[k] = attrs[k];
    var t = s('text', a, parent);
    t.textContent = str;
    return t;
  }
  function lin(d0, d1, r0, r1) {
    var f = function (v) { return r0 + (v - d0) / (d1 - d0) * (r1 - r0); };
    f.inv = function (p) { return d0 + (p - r0) / (r1 - r0) * (d1 - d0); };
    return f;
  }
  function logScale(d0, d1, r0, r1) {
    var a = Math.log(d0), b = Math.log(d1);
    return function (v) { return r0 + (Math.log(v) - a) / (b - a) * (r1 - r0); };
  }
  function ticks(lo, hi, n) {
    var span = hi - lo, step = Math.pow(10, Math.floor(Math.log(span / n) / Math.LN10)), err = span / n / step, out = [], v;
    if (err >= 7.5) step *= 10; else if (err >= 3.5) step *= 5; else if (err >= 1.5) step *= 2;
    for (v = Math.ceil(lo / step - 1e-9) * step; v <= hi + 1e-9; v += step) out.push(+v.toFixed(10));
    return out;
  }
  function f1(v) { return v == null ? '–' : v.toFixed(1); }
  function f3(v) { return v == null ? '–' : v.toFixed(3); }
  function pv(p) { return p == null ? '' : ' (p = ' + p.toFixed(3) + ')'; }
  function dstr(iso, short) { var p = iso.split('-'); return (+p[2]) + ' ' + (short ? MON[p[1] - 1].slice(0, 3) : MON[p[1] - 1]) + ' ' + p[0]; }
  function wday(iso) { return DAYN[new Date(iso + 'T12:00:00Z').getUTCDay()]; }
  function chart(box, H, m, label) {
    box.innerHTML = '';
    var W = Math.max(260, Math.floor(box.clientWidth));
    var svg = s('svg', { width: W, height: H, viewBox: '0 0 ' + W + ' ' + H, role: 'img', 'aria-label': label || 'Chart' }, box);
    var g = s('g', { transform: 'translate(' + m.l + ',' + m.t + ')' }, svg);
    return { svg: svg, g: g, W: W, H: H, iw: W - m.l - m.r, ih: H - m.t - m.b, m: m };
  }
  var redraws = [];
  function live(fn) { redraws.push(fn); fn(); }
  var lastW = window.innerWidth, rz;
  window.addEventListener('resize', function () {
    if (window.innerWidth === lastW) return;
    lastW = window.innerWidth;
    clearTimeout(rz);
    rz = setTimeout(function () { redraws.forEach(function (f) { try { f(); } catch (e) { } }); }, 120);
  });

  var tipEl;
  function tip(html, ev) {
    if (!tipEl) tipEl = h('div', { class: 'lv-tip', role: 'status' }, document.body);
    tipEl.innerHTML = html;
    tipEl.classList.add('on');
    var r = tipEl.getBoundingClientRect(), x = ev.clientX + 14, y = ev.clientY + 14;
    if (x + r.width > window.innerWidth - 8) x = ev.clientX - r.width - 14;
    if (x < 8) x = 8;
    if (y + r.height > window.innerHeight - 8) y = ev.clientY - r.height - 14;
    tipEl.style.left = x + 'px';
    tipEl.style.top = Math.max(8, y) + 'px';
  }
  function untip() { if (tipEl) tipEl.classList.remove('on'); }
  window.addEventListener('scroll', untip, { passive: true });
  function tr(color, lab, val, kind) {
    return '<div class="r"><span class="k"><span class="lv-sw ' + (kind || 'dot') + '" style="--c:' + color + '"></span>' + lab + '</span><b>' + val + '</b></div>';
  }
  function hoverable(el, htmlFn) {
    el.addEventListener('pointermove', function (ev) { tip(htmlFn(), ev); });
    el.addEventListener('pointerdown', function (ev) { tip(htmlFn(), ev); });
    el.addEventListener('pointerleave', untip);
  }
  function seg(parent, label, opts, value, on) {
    var wrap = h('span', { class: 'lv-ctl' }, parent);
    if (label) h('span', { class: 'lv-ctl-label', text: label }, wrap);
    var g = h('span', { class: 'lv-seg', role: 'group', 'aria-label': label || 'Choose a view' }, wrap);
    var btns = opts.map(function (o) {
      var b = h('button', { type: 'button', 'aria-pressed': String(o[0] === value), text: o[1] }, g);
      b.addEventListener('click', function () {
        btns.forEach(function (x) { x.setAttribute('aria-pressed', 'false'); });
        b.setAttribute('aria-pressed', 'true');
        on(o[0]);
      });
      return b;
    });
    return wrap;
  }
  function chk(parent, label, color, checked, on, kind) {
    var l = h('label', { class: 'lv-chk' }, parent), i = h('input', { type: 'checkbox' }, l);
    i.checked = checked;
    if (color) h('span', { class: 'lv-sw ' + (kind || 'line'), style: '--c:' + color }, l);
    h('span', { text: label }, l);
    i.addEventListener('change', function () { on(i.checked); });
    return i;
  }
  function legend(parent, items) {
    var l = h('div', { class: 'lv-legend' }, parent);
    items.forEach(function (it) { h('span', { class: 'it' }, l, '<span class="lv-sw ' + (it[2] || 'dot') + '" style="--c:' + it[0] + '"></span>' + it[1]); });
    return l;
  }
  function slider(parent, label, min, max, step, val, fmt, on) {
    var r = h('label', { class: 'lv-range' }, parent);
    h('span', null, r, label);
    var i = h('input', { type: 'range', min: min, max: max, step: step, value: val }, r), o = h('output', { text: fmt(val) }, r);
    i.addEventListener('input', function () { o.textContent = fmt(+i.value); on(+i.value); });
    return r;
  }
  function linePath(a, b, xf, yf) {
    var d = '', pen = false, i, y;
    for (i = a; i <= b; i++) {
      y = yf(i);
      if (y == null || isNaN(y)) { pen = false; continue; }
      d += (pen ? 'L' : 'M') + xf(i).toFixed(1) + ',' + y.toFixed(1);
      pen = true;
    }
    return d;
  }
  function yearMarks(dates, a, b) {
    var out = [], last = null, i, y;
    for (i = a; i <= b; i++) {
      y = dates[i].slice(0, 4);
      if (y !== last) { if (last !== null || dates[i].slice(5, 7) === '01') out.push([i, y]); last = y; }
    }
    return out;
  }
  function monthMarks(dates, a, b) {
    var out = [], last = null, i, k;
    for (i = a; i <= b; i++) { k = dates[i].slice(0, 7); if (k !== last) { if (last !== null) out.push([i, MON[+k.slice(5) - 1].slice(0, 3)]); last = k; } }
    return out;
  }
  function yearRange(dates, yr) {
    if (yr === 'all') return [0, dates.length - 1];
    var a = -1, b = -1, i;
    for (i = 0; i < dates.length; i++) if (dates[i].slice(0, 4) === yr) { if (a < 0) a = i; b = i; }
    return a < 0 ? [0, dates.length - 1] : [a, b];
  }
  /* crosshair for charts whose x is the index of a day */
  function crosshair(c, a, b, x, onIndex) {
    var vl = s('line', { y1: 0, y2: c.ih, stroke: C.axis, 'stroke-width': 1, visibility: 'hidden' }, c.g);
    var dots = s('g', null, c.g);
    var ov = s('rect', { x: 0, y: 0, width: c.iw, height: c.ih, fill: 'transparent', style: 'touch-action:pan-y' }, c.g);
    function mv(ev) {
      var r = c.svg.getBoundingClientRect(), px = ev.clientX - r.left - c.m.l;
      var i = Math.max(a, Math.min(b, Math.round(a + px / c.iw * (b - a))));
      vl.setAttribute('x1', x(i)); vl.setAttribute('x2', x(i)); vl.setAttribute('visibility', 'visible');
      dots.innerHTML = '';
      onIndex(i, ev, dots);
    }
    ov.addEventListener('pointermove', mv);
    ov.addEventListener('pointerdown', mv);
    ov.addEventListener('pointerleave', function () { vl.setAttribute('visibility', 'hidden'); dots.innerHTML = ''; untip(); });
  }
  function texInto(el, tex, display) {
    if (window.katex) { try { window.katex.render(tex, el, { displayMode: !!display, throwOnError: false }); return; } catch (e) { } }
    el.textContent = tex;
  }
  function texText(el, str) {
    el.innerHTML = str.split('$').map(function (p, i) {
      if (i % 2 === 0) return p;
      var t = p.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
      if (window.katex) { try { return window.katex.renderToString(t, { throwOnError: false }); } catch (e) { } }
      return '<code>' + p + '</code>';
    }).join('');
  }

  /* A chart of labelled rows on one value axis: used for four figures.
     o: {min,max,ticks,fmt,xlabel,labW,valW,refs:[{v,label}],rows:[{header}|{label,marks:[{v,color,ring}],text,tip}]} */
  function rowChart(box, o) {
    var narrow = box.clientWidth < 620, rh = narrow ? 46 : 30, labW = narrow ? 0 : (o.labW || 220), valW = o.valW == null ? 100 : o.valW;
    var H = 30 + 22, y = 0;
    o.rows.forEach(function (r) { H += r.header ? 30 : rh; });
    var c = chart(box, H, { l: labW + 10, r: valW + 10, t: 30, b: 22 }, o.aria);
    var x = lin(o.min, o.max, 0, c.iw);
    o.ticks.forEach(function (v) {
      s('line', { x1: x(v), x2: x(v), y1: 0, y2: c.ih, stroke: C.grid }, c.g);
      st(c.g, x(v), c.ih + 16, o.fmt(v), { 'text-anchor': 'middle' });
    });
    (o.refs || []).forEach(function (r) {
      s('line', { x1: x(r.v), x2: x(r.v), y1: -6, y2: c.ih, stroke: C.ink, 'stroke-width': 1.5, 'stroke-dasharray': '5 4' }, c.g);
      st(c.g, x(r.v), -12, r.label, { 'text-anchor': x(r.v) > c.iw * 0.7 ? 'end' : (x(r.v) < c.iw * 0.3 ? 'start' : 'middle'), class: 'lv-strong' });
    });
    o.rows.forEach(function (r) {
      if (r.header) {
        st(c.g, -labW, y + 20, r.header, { class: 'lv-strong' });
        y += 30;
        return;
      }
      var yc = narrow ? y + 30 : y + rh / 2;
      if (narrow) st(c.g, 0, y + 14, r.label, { fill: C.ink, 'paint-order': 'stroke', stroke: '#fff', 'stroke-width': 4, 'stroke-linejoin': 'round' });
      else st(c.g, -12, yc + 4, r.label, { 'text-anchor': 'end', fill: C.ink });
      var vs = r.marks.filter(function (k) { return k.v != null; }).map(function (k) { return k.v; });
      if (r.from != null) vs.push(r.from);
      if (vs.length > 1) s('line', { x1: x(Math.min.apply(null, vs)), x2: x(Math.max.apply(null, vs)), y1: yc, y2: yc, stroke: r.lineColor || '#bdc1c6', 'stroke-width': 2 }, c.g);
      r.marks.forEach(function (k) {
        if (k.v == null) return;
        s('circle', { cx: x(k.v), cy: yc, r: 6, fill: k.ring ? '#fff' : k.color, stroke: k.ring ? k.color : '#fff', 'stroke-width': 2 }, c.g);
      });
      if (r.text) st(c.g, c.iw + 10, yc + 4, r.text, { class: 'lv-strong' });
      var hit = s('rect', { x: -labW, y: y, width: labW + c.iw + valW, height: rh, fill: 'transparent' }, c.g);
      if (r.tip) hoverable(hit, r.tip);
      y += rh;
    });
    if (o.xlabel) h('p', { class: 'lv-axis', text: o.xlabel }, box);
    return c;
  }

  var W = {};

  /* ------------------------------------------------------------------ GARCH sandbox (simulated) */
  W.garch = function (m) {
    var p = { a: 0.10, b: 0.85, t: false, nu: 5, seed: 20 };
    var sl = h('div', { class: 'lv-sliders' }, m);
    slider(sl, '<b>α</b>&nbsp; reaction to yesterday’s news', 0, 0.3, 0.01, p.a, function (v) { return v.toFixed(2); }, function (v) { p.a = v; draw(); });
    slider(sl, '<b>β</b>&nbsp; persistence of the variance', 0, 0.98, 0.01, p.b, function (v) { return v.toFixed(2); }, function (v) { p.b = v; draw(); });
    var ctl = h('div', { class: 'lv-controls' }, m);
    seg(ctl, 'Errors', [['n', 'Normal'], ['t', 'Student-t']], 'n', function (v) { p.t = v === 't'; nuR.style.display = p.t ? '' : 'none'; draw(); });
    var nuR = slider(ctl, 'degrees of freedom ν', 3, 30, 1, p.nu, function (v) { return String(v); }, function (v) { p.nu = v; draw(); });
    nuR.style.display = 'none';
    var nb = h('button', { type: 'button', class: 'lv-btn', text: 'New draw' }, ctl);
    nb.addEventListener('click', function () { p.seed += 1; draw(); });
    legend(m, [[C.ink3, 'daily return (%)', 'line'], [C.shown, 'plus and minus two conditional standard deviations', 'line']]);
    var box = h('div', null, m), ro = h('div', { class: 'lv-readout' }, m);
    function rng(seed) { var a = seed >>> 0; return function () { a |= 0; a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
    function draw() {
      var n = 500, a = p.a, b = Math.min(p.b, 0.99 - a), om = 1 - a - b, R = rng(p.seed * 7919 + 13), i, k;
      function nrm() { var u = 0, v = 0; while (u === 0) u = R(); v = R(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
      function shock() {
        if (!p.t) return nrm();
        var z = nrm(), q = 0, e;
        for (k = 0; k < p.nu; k++) { e = nrm(); q += e * e; }
        return z / Math.sqrt(q / p.nu) * Math.sqrt((p.nu - 2) / p.nu);
      }
      var r = [], sd = [], s2 = 1, e = 0, mx = 0;
      for (i = 0; i < n; i++) { s2 = om + a * e * e + b * s2; e = Math.sqrt(s2) * shock(); r.push(e); sd.push(Math.sqrt(s2)); mx = Math.max(mx, Math.abs(e), 2 * Math.sqrt(s2)); }
      var c = chart(box, 240, { l: 34, r: 8, t: 8, b: 26 }, 'Simulated returns from a GARCH(1,1) model');
      var x = lin(0, n - 1, 0, c.iw), lim = Math.max(4, Math.ceil(mx)), y = lin(-lim, lim, c.ih, 0);
      ticks(-lim, lim, 4).forEach(function (v) { s('line', { x1: 0, x2: c.iw, y1: y(v), y2: y(v), stroke: v === 0 ? C.axis : C.grid }, c.g); st(c.g, -6, y(v) + 4, String(v), { 'text-anchor': 'end' }); });
      var up = '', dn = '';
      for (i = 0; i < n; i++) { up += (i ? 'L' : 'M') + x(i).toFixed(1) + ',' + y(2 * sd[i]).toFixed(1); dn = 'L' + x(i).toFixed(1) + ',' + y(-2 * sd[i]).toFixed(1) + dn; }
      s('path', { d: up + dn + 'Z', fill: C.shown, 'fill-opacity': 0.13, stroke: 'none' }, c.g);
      s('path', { d: up, fill: 'none', stroke: C.shown, 'stroke-width': 1.5 }, c.g);
      s('path', { d: 'M' + dn.slice(1), fill: 'none', stroke: C.shown, 'stroke-width': 1.5 }, c.g);
      var bars = '';
      for (i = 0; i < n; i++) bars += 'M' + x(i).toFixed(1) + ',' + y(0).toFixed(1) + 'V' + y(r[i]).toFixed(1);
      s('path', { d: bars, stroke: C.ink3, 'stroke-width': 1, fill: 'none' }, c.g);
      st(c.g, c.iw, c.ih + 20, 'day ' + n, { 'text-anchor': 'end' });
      st(c.g, 0, c.ih + 20, 'day 1');
      var per = a + b, big = r.filter(function (v, j) { return Math.abs(v) > 3; }).length;
      ro.innerHTML = '<span>α + β = <b>' + per.toFixed(2) + '</b>' + (b < p.b ? ' (kept below 1)' : '') + '</span>' +
        '<span>Half of a shock to the variance is gone after <b>' + (per > 0 ? Math.max(1, Math.round(Math.log(0.5) / Math.log(per))) : 1) + '</b> day' + (per > 0 && Math.round(Math.log(0.5) / Math.log(per)) > 1 ? 's' : '') + '</span>' +
        '<span>Returns beyond three times the average volatility: <b>' + big + '</b> of ' + n + '</span>';
    }
    live(draw);
  };

  /* ------------------------------------------------------------------ a few parameters, or billions */
  W.scale = function (m) {
    var labs = ['1', '10', '100', '1,000', '10,000', '100,000', '1 million', '10 million', '100 million', '1 billion', '10 billion', '100 billion'];
    live(function () {
      var c = chart(m, 132, { l: 18, r: 44, t: 44, b: 34 }, 'Number of parameters of GARCH(1,1) and of the ten language models, on a scale of powers of ten');
      var x = lin(0, 11, 0, c.iw), k, wide = c.iw > 640;
      s('line', { x1: 0, x2: c.iw, y1: c.ih, y2: c.ih, stroke: C.axis }, c.g);
      for (k = 0; k <= 11; k++) {
        s('line', { x1: x(k), x2: x(k), y1: c.ih, y2: c.ih + 5, stroke: C.axis }, c.g);
        if (wide || k % 3 === 0) st(c.g, x(k), c.ih + 20, labs[k], { 'text-anchor': 'middle' });
      }
      var gx = x(Math.log(3) / Math.LN10);
      s('line', { x1: gx, x2: gx, y1: c.ih - 26, y2: c.ih, stroke: C.normal, 'stroke-width': 2 }, c.g);
      s('circle', { cx: gx, cy: c.ih - 26, r: 7, fill: C.normal, stroke: '#fff', 'stroke-width': 2 }, c.g);
      st(c.g, Math.max(0, gx - 8), c.ih - 42, 'GARCH(1,1): 3 parameters', { class: 'lv-strong' });
      D.llms.forEach(function (L) {
        var lx = x(Math.log(L.params * 1e9) / Math.LN10);
        var d = s('circle', { cx: lx, cy: c.ih - 26, r: 7, fill: C.shown, 'fill-opacity': 0.55, stroke: '#fff', 'stroke-width': 1.5 }, c.g);
        hoverable(d, function () { return '<b>' + L.name + '</b><br>' + L.dev + '<br>' + L.params.toFixed(1) + ' billion parameters'; });
      });
      st(c.g, c.iw + 26, c.ih - 42, 'Ten language models: ' + D.n.LlmParamsMin + ' to ' + D.n.LlmParamsMax + ' billion', { 'text-anchor': 'end', class: 'lv-strong' });
    });
  };

  /* ------------------------------------------------------------------ Table 1: the ten volatility models */
  W.models = function (m) {
    var wrap = h('div', { class: 'lv-models' }, m);
    var list = h('div', { class: 'lv-mlist', role: 'group', 'aria-label': 'The ten volatility models' }, wrap);
    var panel = h('div', { class: 'lv-mpanel', 'aria-live': 'polite' }, wrap);
    var btns = D.models.map(function (mo, i) {
      var b = h('button', { type: 'button', 'aria-pressed': 'false' }, list, '<span>' + (i + 1) + '. ' + mo.name + '</span><small>' + mo.feature + '</small>');
      b.addEventListener('click', function () { show(i); });
      return b;
    });
    function show(i) {
      var mo = D.models[i];
      btns.forEach(function (b, j) { b.setAttribute('aria-pressed', String(i === j)); });
      panel.innerHTML = '';
      h('h4', { text: (i + 1) + '. ' + mo.longName }, panel);
      h('p', null, panel, '<span class="lv-pill">' + mo.feature + '</span>' + mo.adds + '. ' + mo.ref + '.');
      if (mo.desc) texText(h('p', null, panel), mo.desc);
      texInto(h('div', { class: 'eq' }, panel), mo.eq, true);
      h('p', null, panel, 'One day ahead, mean QLIKE: <b>' + f3(mo.A.normal[0]) + '</b> with normal errors and <b>' + f3(mo.A.student[0]) + '</b> with Student-t errors. Log-HAR regression: ' + f3(D.har[0]) + '.');
      texText(h('p', { class: 'small' }, panel), D.appA.intro + ' ' + D.appA.close);
    }
    show(0);
  };

  /* ------------------------------------------------------------------ Table 2: the ten language models */
  W.llms = function (m) {
    var cols = [['name', 'Language model'], ['released', 'Released'], ['params', 'Parameters (billions)'], ['shown', 'Names shown'], ['hidden', 'Names hidden'], ['shuffled', 'Names shuffled']];
    var key = null, dir = 1;
    legend(m, [[C.shown, 'Student-t set chosen (%), names shown'], [C.hidden, 'names hidden'], [C.shuf, 'names shuffled: the set that carries the name Student-t']]);
    var wrap = h('div', { class: 'table-wrap' }, m), tbl = h('table', { class: 'data lv-data lv-llm' }, wrap);
    function rel(v) { var p = v.split(' '); return (+p[1]) * 12 + MON.indexOf(p[0]); }
    function track(L) {
      return '<div class="lv-track" aria-hidden="true"><u></u><i style="left:' + L.hidden + '%;--c:' + C.hidden + '"></i><i style="left:' + L.shuffled + '%;--c:' + C.shuf + '"></i><i style="left:' + L.shown + '%;--c:' + C.shown + '"></i></div>';
    }
    function draw() {
      var rows = D.llms.slice();
      if (key) rows.sort(function (a, b) {
        var u = key === 'released' ? rel(a.released) : a[key], v = key === 'released' ? rel(b.released) : b[key];
        return (u < v ? -1 : u > v ? 1 : 0) * dir;
      });
      tbl.innerHTML = '';
      var th = h('tr', null, h('thead', null, tbl));
      cols.forEach(function (cdef) {
        var c = h('th', { scope: 'col', class: 'sortable', tabindex: '0', title: 'Sort' }, th, cdef[1] + (key === cdef[0] ? '<span class="arr">' + (dir > 0 ? '▲' : '▼') + '</span>' : ''));
        function go() { if (key === cdef[0]) dir = -dir; else { key = cdef[0]; dir = cdef[0] === 'name' || cdef[0] === 'released' ? 1 : -1; } draw(); }
        c.addEventListener('click', go);
        c.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
      });
      h('th', { scope: 'col' }, th, '0%&nbsp;&nbsp;·&nbsp;&nbsp;50%&nbsp;&nbsp;·&nbsp;&nbsp;100%');
      var tb = h('tbody', null, tbl);
      rows.forEach(function (L) {
        h('tr', null, tb, '<th scope="row">' + L.name + '<span class="lv-dev">' + L.dev + '</span></th><td>' + L.released + '</td><td class="num">' + L.params.toFixed(1) +
          '</td><td class="num">' + f1(L.shown) + '</td><td class="num">' + f1(L.hidden) + '</td><td class="num">' + f1(L.shuffled) + '</td><td>' + track(L) + '</td>');
      });
      var A = D.llmAll;
      h('tr', { class: 'total' }, tb, '<th scope="row">All ten</th><td></td><td class="num">' + A.params.toFixed(1) + '</td><td class="num">' + f1(A.shown) + '</td><td class="num">' + f1(A.hidden) + '</td><td class="num">' + f1(A.shuffled) + '</td><td>' + track(A) + '</td>');
    }
    draw();
  };

  /* ------------------------------------------------------------------ Figure 1: one day of the experiment */
  W.day = function (m) {
    h('div', { class: 'lv-flow' }, m,
      '<div class="row"><div class="lv-box"><b>Ten volatility models</b>each estimated twice: normal and Student-t errors</div><div class="lv-box"><b>Forty market variables</b>known at the close</div></div>' +
      '<div class="lv-down" aria-hidden="true">↓</div>' +
      '<div class="lv-box"><b>The prompt of the day</b>twenty forecasts for tomorrow in two sets, A and B, and forty variables · no date, no ticker · three versions: names shown, names hidden, names shuffled</div>' +
      '<div class="lv-down" aria-hidden="true">↓</div>' +
      '<div class="lv-box"><b>Ten language models</b>the same prompt always returns the same answer</div>' +
      '<div class="lv-down" aria-hidden="true">↓</div>' +
      '<div class="lv-box"><b>The answer</b>three forecasts of realized volatility, for 1, 5 and 22 days · one letter, for Set A or Set B</div>' +
      '<div class="lv-down" aria-hidden="true">↓</div>' +
      '<div class="row three"><div class="lv-box q">Which set is chosen? Does the name decide it?</div><div class="lv-box q">Are the forecasts accurate? Do they change with the prompt?</div><div class="lv-box q">Do the answers help a small neural network?</div></div>');
    var ex = h('div', null, m, '<p class="lv-wait">Loading the daily data…</p>');
    fetch('/talks/llm-volatility.days.json?v1').then(function (r) { if (!r.ok) throw new Error('http'); return r.json(); }).then(build)
      .catch(function () { ex.innerHTML = '<p class="lv-wait">The daily data could not be loaded. Reload the page to try again.</p>'; });

    function build(Y) {
      ex.innerHTML = '';
      var n = Y.dates.length, p = { i: Math.max(0, Y.dates.indexOf('2020-03-16')), arm: 'named', next: false };
      var bigs = []; Y.big.forEach(function (b, i) { if (b) bigs.push(i); });
      var c1 = h('div', { class: 'lv-controls' }, ex);
      var dateEl = h('span', { class: 'lv-day-date', 'aria-live': 'polite' }, c1);
      function btn(label, fn) { var b = h('button', { type: 'button', class: 'lv-btn', text: label }, c1); b.addEventListener('click', fn); return b; }
      btn('← Previous', function () { go(p.i - 1); });
      btn('Next →', function () { go(p.i + 1); });
      btn('Random day', function () { go(Math.floor(Math.random() * n)); });
      btn('A day of large disagreement', function () { go(bigs[Math.floor(Math.random() * bigs.length)]); });
      var rr = h('label', { class: 'lv-range' }, ex);
      h('span', { class: 'lv-ctl-label', text: dstr(Y.dates[0], true) }, rr);
      var range = h('input', { type: 'range', min: 0, max: n - 1, step: 1, value: p.i, 'aria-label': 'Forecast day' }, rr);
      h('span', { class: 'lv-ctl-label', text: dstr(Y.dates[n - 1], true) }, rr);
      range.addEventListener('input', function () { p.i = +range.value; draw(); });
      var c2 = h('div', { class: 'lv-controls', style: 'margin-top:12px' }, ex);
      seg(c2, 'The prompt was sent with the', [['named', 'names shown'], ['blind', 'names hidden'], ['shuffled', 'names shuffled']], 'named', function (v) { p.arm = v; draw(); });
      chk(c2, 'Show what happened the next day', null, false, function (v) { p.next = v; draw(); });
      var grid = h('div', { class: 'lv-day-grid' }, ex), left = h('div', null, grid), right = h('div', null, grid);
      var lg = h('div', { class: 'lv-legend' }, left), box = h('div', null, left), sum = h('p', { class: 'lv-day-sum', 'aria-live': 'polite' }, left);
      function go(i) { p.i = Math.max(0, Math.min(n - 1, i)); range.value = p.i; draw(); }

      function draw() {
        var i = p.i, arm = p.arm, aN = Y.aNormal[i] === 1, A = Y.arms[arm], vals = A.v[i], lets = A.l[i];
        var armC = arm === 'named' ? C.shown : arm === 'blind' ? C.hidden : C.shuf;
        var nor = Y.normal[i].map(function (v) { return v / 10; }), stu = Y.student[i].map(function (v) { return v / 10; });
        var rv = Y.rvToday[i] / 10, nx = Y.rvNext[i];
        dateEl.textContent = wday(Y.dates[i]) + ', ' + dstr(Y.dates[i]);
        lg.innerHTML = '<span class="it"><span class="lv-sw dot" style="--c:' + C.normal + '"></span>forecasts with normal errors</span><span class="it"><span class="lv-sw dot" style="--c:' + C.student + '"></span>forecasts with Student-t errors</span><span class="it"><span class="lv-sw dot" style="--c:' + armC + '"></span>answers of the ten language models</span>';
        /* what the prompt called the two sets */
        var letN = aN ? 'A' : 'B', letS = aN ? 'B' : 'A';
        function setTitle(letter, isNormal) {
          var seen = arm === 'named' ? (isNormal ? 'Normal errors' : 'Student-t errors') : arm === 'blind' ? 'no name shown' : (isNormal ? 'named “Student-t errors”' : 'named “Normal errors”');
          return 'Set ' + letter + ' · ' + seen;
        }
        var all = nor.concat(stu, [rv]);
        vals.forEach(function (v) { if (v != null) all.push(v / 10); });
        if (p.next && nx != null) all.push(nx);
        var lo = Math.min.apply(null, all), hi = Math.max.apply(null, all), pad = Math.max(0.6, (hi - lo) * 0.08);
        var c = chart(box, 292, { l: 6, r: 12, t: 30, b: 34 }, 'The twenty forecasts of the day and the ten answers of the language models');
        var x = lin(lo - pad, hi + pad, 0, c.iw);
        ticks(lo - pad, hi + pad, c.iw > 420 ? 7 : 4).forEach(function (v) {
          s('line', { x1: x(v), x2: x(v), y1: 0, y2: c.ih, stroke: C.grid }, c.g);
          st(c.g, x(v), c.ih + 16, String(v), { 'text-anchor': 'middle' });
        });
        st(c.g, c.iw / 2, c.ih + 32, 'annualized volatility, percent', { 'text-anchor': 'middle' });
        function vline(v, label, color, dash, anchorTop) {
          s('line', { x1: x(v), x2: x(v), y1: -4, y2: c.ih, stroke: color, 'stroke-width': 1.5, 'stroke-dasharray': dash || '' }, c.g);
          st(c.g, x(v), anchorTop, label, { 'text-anchor': x(v) > c.iw - 90 ? 'end' : (x(v) < 90 ? 'start' : 'middle'), class: 'lv-strong' });
        }
        vline(rv, 'today ' + rv.toFixed(1), C.ink, '5 4', -10);
        if (p.next && nx != null) vline(nx, 'next day ' + nx.toFixed(1), C.netfull, '', -22);
        function strip(yr, title, arr, color, tipf) {
          st(c.g, 0, yr - 24, title, { fill: C.ink, 'paint-order': 'stroke', stroke: '#fff', 'stroke-width': 4, 'stroke-linejoin': 'round' });
          var lev = [], items = arr.map(function (v, k) { return { v: v, k: k }; }).filter(function (o) { return o.v != null; }).sort(function (a, b) { return a.v - b.v; });
          items.forEach(function (o) {
            var px = x(o.v), L = 0;
            while (L < 3 && lev[L] != null && px - lev[L] < 11) L++;
            lev[L] = px;
            var d = s('circle', { cx: px, cy: yr - L * 6 + 6, r: 5.5, fill: color, 'fill-opacity': 0.9, stroke: '#fff', 'stroke-width': 1.5 }, c.g);
            hoverable(d, function () { return tipf(o.k, o.v); });
          });
        }
        var rowA = aN ? [nor, true] : [stu, false], rowB = aN ? [stu, false] : [nor, true];
        strip(52, setTitle('A', rowA[1]), rowA[0], rowA[1] ? C.normal : C.student, function (k, v) { return '<b>' + D.models[k].name + '</b><br>' + (rowA[1] ? 'normal' : 'Student-t') + ' errors: ' + v.toFixed(1); });
        strip(122, setTitle('B', rowB[1]), rowB[0], rowB[1] ? C.normal : C.student, function (k, v) { return '<b>' + D.models[k].name + '</b><br>' + (rowB[1] ? 'normal' : 'Student-t') + ' errors: ' + v.toFixed(1); });
        strip(196, 'The ten answers: realized volatility expected tomorrow', vals.map(function (v) { return v == null ? null : v / 10; }), armC,
          function (k, v) { return '<b>' + D.llms[k].name + '</b><br>forecast ' + v.toFixed(1) + ', trusts Set ' + lets[k]; });

        /* the ten answers */
        var nUs = 0, nSt = 0, rowsH = '';
        D.llms.forEach(function (L, k) {
          var v = vals[k], lt = lets[k];
          if (v == null || lt === '-') { rowsH += '<tr><td>' + L.name + '</td><td class="n">–</td><td colspan="2"><span class="lv-tag muted">unusable answer</span></td></tr>'; return; }
          nUs++;
          var holdsNormal = (lt === 'A') === aN;
          var counted = arm === 'shuffled' ? holdsNormal : !holdsNormal;   /* shuffled: the normal forecasts carry the name Student-t */
          if (counted) nSt++;
          var cp = Y.markCopies && arm !== 'shuffled' && v === Y.rvToday[i] ? ' <span class="cp">= today</span>' : '';
          rowsH += '<tr><td>' + L.name + '</td><td class="n">' + (v / 10).toFixed(1) + cp + '</td><td>Set ' + lt + '</td><td><span class="lv-tag" style="--c:' + (holdsNormal ? C.normal : C.student) + '">' + (holdsNormal ? 'normal' : 'Student-t') + '</span></td></tr>';
        });
        right.innerHTML = '<div class="lv-scroll"><table class="lv-ans"><thead><tr><th>Language model</th><th style="text-align:right">Forecast</th><th>Trusts</th><th>It holds</th></tr></thead><tbody>' + rowsH + '</tbody></table></div>' +
          (Y.markCopies && arm !== 'shuffled' ? '<p class="lv-notes" style="margin-top:8px"><span style="color:#a15c00">= today</span>: the answer is exactly today’s realized volatility as printed in the prompt.</p>' : '');
        var txt;
        if (arm === 'named') txt = '<b>' + nSt + ' of ' + nUs + '</b> language models trusted the Student-t set (Set ' + letS + ' on this day).';
        else if (arm === 'blind') txt = '<b>' + nSt + ' of ' + nUs + '</b> trusted the set that holds the Student-t forecasts (Set ' + letS + '). No name was shown.';
        else txt = '<b>' + nSt + ' of ' + nUs + '</b> trusted the set that carries the name Student-t (Set ' + letN + '). Its numbers are the normal forecasts.';
        if (nUs < 10) txt += ' ' + (10 - nUs) + ' answer' + (10 - nUs > 1 ? 's were' : ' was') + ' unusable.';
        if (p.next && nx != null) txt += ' Realized volatility the next day: <b>' + nx.toFixed(1) + '</b>.';
        if (Y.big[i]) txt += ' This is one of the ' + D.n.NbigAll + ' days on which the two sets disagree most.';
        sum.innerHTML = txt;
      }
      live(draw);
    }
  };

  /* ------------------------------------------------------------------ the prompt, three ways */
  W.prompt = function (m) {
    var ctl = h('div', { class: 'lv-controls' }, m), pre = h('pre', { class: 'lv-prompt', tabindex: '0', 'aria-label': 'The text of the prompt' }, m), note = h('p', { class: 'lv-notes', style: 'margin-top:8px' }, m);
    var base = D.prompts.named.split('\n');
    function show(k) {
      var lines = D.prompts[k].split('\n');
      pre.innerHTML = '';
      lines.forEach(function (ln, i) {
        var d = (k === 'blind' || k === 'shuffled') && ln !== base[i];
        h('span', { class: d ? (k === 'shuffled' ? 'd shuf' : 'd') : '', text: ln || ' ' }, pre);
      });
      pre.scrollTop = 0;
      note.textContent = k === 'named' ? 'Forecast day: ' + D.n.PromptDay + '. The prompt names no date and no ticker.' :
        k === 'different' ? 'Sample day: ' + D.n.PromptDayDifferent + '. Another role, another order and another question; the numbers, the names and the format of the answer are unchanged.' :
        'The marked lines differ from the version with the names shown. The numbers are the same in all three.';
    }
    seg(ctl, '', [['named', 'Names shown'], ['blind', 'Names hidden'], ['shuffled', 'Names shuffled'], ['different', 'A completely different prompt']], 'named', show);
    show('named');
  };

  /* ------------------------------------------------------------------ the neural network */
  W.net = function (m) {
    var withA = false, ctl = h('div', { class: 'lv-controls' }, m);
    seg(ctl, '', [['0', 'Without the answers'], ['1', 'With the answers of the language models']], '0', function (v) { withA = v === '1'; draw(); });
    var box = h('div', null, m), ro = h('div', { class: 'lv-readout' }, m);
    var nIn0 = +D.n.NetInputsWithout, nIn1 = +D.n.NetInputsWith, hA = +D.n.NetHiddenA, hB = +D.n.NetHiddenB;
    function draw() {
      var c = chart(box, 300, { l: 4, r: 4, t: 26, b: 30 }, 'Diagram of the neural network'), narrow = c.iw < 520;
      var blocks = [['20 forecasts of the volatility models (logs)', 20, C.normal], ['40 market variables', 40, C.real], [(nIn0 - 60) + ' summaries of the day', nIn0 - 60, C.ink3]];
      if (withA) blocks.push([(nIn1 - nIn0) + ' inputs from the answers: 4 for each language model', nIn1 - nIn0, C.shown]);
      var bw = narrow ? c.iw * 0.42 : c.iw * 0.36, tot = 0, gap = 8, y = 0;
      blocks.forEach(function (b) { tot += Math.max(b[1], 9); });
      var unit = (c.ih - gap * (blocks.length - 1)) / tot, x1 = c.iw * (narrow ? 0.62 : 0.58), x2 = c.iw * (narrow ? 0.8 : 0.76), x3 = c.iw * 0.95;
      function ys(k) { var out = [], j; for (j = 0; j < k; j++) out.push(c.ih * (j + 0.5) / k * 0.84 + c.ih * 0.08); return out; }
      var yA = ys(hA), yB = ys(hB), yO = c.ih / 2, mids = [];
      blocks.forEach(function (b) {
        var bh = Math.max(b[1], 9) * unit;
        mids.push([y + bh / 2, b[2]]);
        s('rect', { x: 0, y: y, width: bw, height: bh, rx: 8, fill: b[2], 'fill-opacity': 0.14, stroke: b[2], 'stroke-width': 1.2 }, c.g);
        var words = b[0].split(' '), line = '', lines = [], maxc = Math.max(12, Math.floor(bw / 6.6));
        words.forEach(function (w) { if ((line + ' ' + w).trim().length > maxc) { lines.push(line.trim()); line = w; } else line += ' ' + w; });
        lines.push(line.trim());
        if (lines.length * 14 > bh) lines = [lines[0] + (lines.length > 1 ? '…' : '')];
        lines.forEach(function (ln, j) { st(c.g, 10, y + bh / 2 + 4 - (lines.length - 1) * 7 + j * 14, ln, { fill: C.ink }); });
        y += bh + gap;
      });
      mids.forEach(function (mm) { yA.forEach(function (ya) { s('line', { x1: bw, y1: mm[0], x2: x1, y2: ya, stroke: mm[1], 'stroke-opacity': 0.35 }, c.g); }); });
      yA.forEach(function (ya) { yB.forEach(function (yb) { s('line', { x1: x1, y1: ya, x2: x2, y2: yb, stroke: C.axis, 'stroke-opacity': 0.6 }, c.g); }); });
      yB.forEach(function (yb) { s('line', { x1: x2, y1: yb, x2: x3, y2: yO, stroke: C.axis, 'stroke-opacity': 0.8 }, c.g); });
      yA.forEach(function (ya) { s('circle', { cx: x1, cy: ya, r: 8, fill: '#fff', stroke: C.net, 'stroke-width': 2 }, c.g); });
      yB.forEach(function (yb) { s('circle', { cx: x2, cy: yb, r: 8, fill: '#fff', stroke: C.net, 'stroke-width': 2 }, c.g); });
      s('circle', { cx: x3, cy: yO, r: 10, fill: C.net, stroke: '#fff', 'stroke-width': 2 }, c.g);
      st(c.g, bw / 2, -10, (withA ? nIn1 : nIn0) + ' inputs', { 'text-anchor': 'middle', class: 'lv-strong' });
      st(c.g, x1, -10, hA + ' units', { 'text-anchor': 'middle', class: 'lv-strong' });
      st(c.g, x2, -10, hB + ' units', { 'text-anchor': 'middle', class: 'lv-strong' });
      st(c.g, x3 + 12, c.ih + 20, 'forecast of the log realized variance', { 'text-anchor': 'end' });
      var A = D.accuracy.A, row = withA ? A[5] : A[4];
      ro.innerHTML = '<span>Inputs: <b>' + (withA ? nIn1 : nIn0) + '</b></span><span>Average of <b>' + D.n.Nnetworks + '</b> networks</span><span>First fitted on <b>' + D.n.NetFirstTrain + '</b> days</span>' +
        '<span>Mean QLIKE at 1, 5 and 22 days: <b>' + row.v.map(f3).join(' · ') + '</b></span><span>Log-HAR: <b>' + A[0].v.map(f3).join(' · ') + '</b></span>';
    }
    live(draw);
  };

  /* ------------------------------------------------------------------ the QLIKE loss */
  W.qlike = function (m) {
    var lr = -1, sl = h('div', { class: 'lv-controls' }, m);
    function q(r) { return 1 / r + Math.log(r) - 1; }
    slider(sl, 'The forecast is', -2, 2, 0.05, lr, function (v) { return Math.pow(2, v).toFixed(2) + ' ×'; }, function (v) { lr = v; draw(); }).style.flex = '1';
    h('span', { class: 'lv-ctl-label', text: 'the outcome' }, sl);
    var box = h('div', null, m), ro = h('div', { class: 'lv-readout' }, m);
    function draw() {
      var c = chart(box, 250, { l: 40, r: 12, t: 12, b: 40 }, 'The QLIKE loss as a function of the ratio of forecast to outcome');
      var x = logScale(0.25, 4, 0, c.iw), y = lin(0, 1.7, c.ih, 0), d = '', k, r;
      ticks(0, 1.7, 5).forEach(function (v) { s('line', { x1: 0, x2: c.iw, y1: y(v), y2: y(v), stroke: C.grid }, c.g); st(c.g, -6, y(v) + 4, v.toFixed(1), { 'text-anchor': 'end' }); });
      [[0.25, 'a quarter'], [0.5, 'half'], [1, 'equal'], [2, 'twice'], [4, 'four times']].forEach(function (t) {
        s('line', { x1: x(t[0]), x2: x(t[0]), y1: 0, y2: c.ih, stroke: t[0] === 1 ? C.axis : C.grid }, c.g);
        st(c.g, x(t[0]), c.ih + 16, t[1], { 'text-anchor': t[0] === 0.25 ? 'start' : t[0] === 4 ? 'end' : 'middle' });
      });
      st(c.g, c.iw / 2, c.ih + 34, 'forecast, as a multiple of the outcome', { 'text-anchor': 'middle' });
      for (k = 0; k <= 200; k++) { r = 0.25 * Math.pow(16, k / 200); d += (k ? 'L' : 'M') + x(r).toFixed(1) + ',' + y(q(r)).toFixed(1); }
      s('path', { d: d, fill: 'none', stroke: C.ink, 'stroke-width': 2 }, c.g);
      var r1 = Math.pow(2, lr), r2 = 1 / r1;
      [[r2, C.normal, true], [r1, C.student, false]].forEach(function (pt) {
        s('line', { x1: x(pt[0]), x2: x(pt[0]), y1: y(q(pt[0])), y2: c.ih, stroke: pt[1], 'stroke-dasharray': '3 3' }, c.g);
        s('line', { x1: 0, x2: x(pt[0]), y1: y(q(pt[0])), y2: y(q(pt[0])), stroke: pt[1], 'stroke-dasharray': '3 3' }, c.g);
        s('circle', { cx: x(pt[0]), cy: y(q(pt[0])), r: 7, fill: pt[2] ? '#fff' : pt[1], stroke: pt[2] ? pt[1] : '#fff', 'stroke-width': 2 }, c.g);
      });
      ro.innerHTML = '<span><span class="lv-sw dot" style="--c:' + C.student + '"></span> Forecast = <b>' + r1.toFixed(2) + '</b> × outcome: loss <b>' + q(r1).toFixed(3) + '</b></span>' +
        '<span><span class="lv-sw ring" style="--c:' + C.normal + '"></span> The mirror case, forecast = <b>' + r2.toFixed(2) + '</b> × outcome: loss <b>' + q(r2).toFixed(3) + '</b></span>';
    }
    live(draw);
  };

  /* ------------------------------------------------------------------ the volatility models at 1, 5 and 22 days */
  W.horizons = function (m) {
    var hi = 0, rule = 'A', HN = ['1 day', '5 days', '22 days'], ctl = h('div', { class: 'lv-controls' }, m);
    seg(ctl, 'Horizon', [[0, '1 day'], [1, '5 days'], [2, '22 days']], 0, function (v) { hi = v; ruleSeg.style.display = hi ? '' : 'none'; draw(); });
    var ruleSeg = seg(ctl, 'Level of the forecasts', [['A', 'taken from the one-day forecasts'], ['B', 'set at each horizon']], 'A', function (v) { rule = v; draw(); });
    ruleSeg.style.display = 'none';
    legend(m, [[C.normal, 'normal errors'], [C.student, 'Student-t errors'], [C.ink, 'log-HAR regression', 'dash']]);
    var box = h('div', null, m), note = h('p', { class: 'lv-notes' }, m);
    function draw() {
      var all = [D.har[hi]];
      D.models.forEach(function (mo) { ['A', 'B'].forEach(function (R) { ['normal', 'student'].forEach(function (k) { if (mo[R][k][hi] != null) all.push(mo[R][k][hi]); }); }); });
      var lo = Math.floor(Math.min.apply(null, all) * 100 - 1) / 100, hx = Math.ceil(Math.max.apply(null, all) * 100 + 1) / 100;
      var rows = D.models.map(function (mo) {
        var R = hi === 0 ? mo.A : mo[rule], a = R.normal[hi], b = R.student[hi];
        return { label: mo.name, marks: [{ v: a, color: C.normal }, { v: b, color: C.student }],
          text: f3(a) + (R.dagN[hi] ? '†' : '') + ' · ' + f3(b) + (R.dagS[hi] ? '†' : ''),
          tip: function () { return '<b>' + mo.name + '</b>, ' + HN[hi] + tr(C.normal, 'normal errors', f3(a) + (R.dagN[hi] ? ' †' : '')) + tr(C.student, 'Student-t errors', f3(b) + (R.dagS[hi] ? ' †' : '')) + tr(C.ink, 'log-HAR', f3(D.har[hi]), 'dash'); } };
      });
      rowChart(box, { min: lo, max: hx, ticks: ticks(lo, hx, box.clientWidth < 620 ? 4 : 6), fmt: function (v) { return v.toFixed(2); }, xlabel: 'mean QLIKE, ' + HN[hi] + ' ahead', labW: 190, valW: 112,
        refs: [{ v: D.har[hi], label: 'log-HAR ' + f3(D.har[hi]) }], rows: rows, aria: 'Mean QLIKE of the ten volatility models with normal and with Student-t errors' });
      note.innerHTML = (hi === 0 ? 'One day ahead the normal forecast has the lower loss for <b>' + D.n.NormalBetterOneDay + '</b> of the ten models. ' : 'The level of the forecasts is ' + (rule === 'A' ? 'taken from the one-day forecasts' : 'set at each horizon') + '; the notes of the table below explain the two ways. ') +
        '† The loss is higher than that of log-HAR with <i>p</i> &lt; 0.05. No fit has a lower loss than log-HAR with <i>p</i> &lt; 0.05 at any horizon.';
    }
    live(draw);
  };

  /* ------------------------------------------------------------------ Figure 2: the choice through time */
  W.pick = function (m) {
    var P = D.pick, raw = false, on = { named: true, blind: true, shuf: true }, ctl = h('div', { class: 'lv-controls' }, m);
    seg(ctl, 'Choice', [['adj', 'after the letter preference is removed'], ['raw', 'letters as written']], 'adj', function (v) { raw = v === 'raw'; draw(); });
    var leg = h('div', { class: 'lv-controls' }, m), box = h('div', null, m);
    var S = [['named', 'Names shown', C.shown], ['blind', 'Names hidden', C.hidden], ['shuf', 'Names shuffled: the set named Student-t', C.shuf]];
    S.forEach(function (d) { chk(leg, d[1], d[2], true, function (v) { on[d[0]] = v; draw(); }); });
    h('span', { class: 'lv-chk' }, leg, '<span class="lv-sw dash" style="--c:#80868b"></span><span>a coin toss</span>');
    function draw() {
      var n = P.dates.length, c = chart(box, 320, { l: 40, r: 14, t: 14, b: 30 }, 'Share of the ten language models that choose the Student-t set, through time');
      var x = lin(0, n - 1, 0, c.iw), y = lin(0, 100, c.ih, 0);
      [0, 25, 50, 75, 100].forEach(function (v) { s('line', { x1: 0, x2: c.iw, y1: y(v), y2: y(v), stroke: v === 50 ? C.axis : C.grid, 'stroke-dasharray': v === 50 ? '5 4' : '' }, c.g); st(c.g, -6, y(v) + 4, v + '%', { 'text-anchor': 'end' }); });
      yearMarks(P.dates, 0, n - 1).forEach(function (t) { s('line', { x1: x(t[0]), x2: x(t[0]), y1: c.ih, y2: c.ih + 5, stroke: C.axis }, c.g); st(c.g, x(t[0]) + 3, c.ih + 18, t[1]); });
      S.forEach(function (d) {
        if (!on[d[0]]) return;
        var arr = P[d[0] + (raw ? 'Raw' : '')];
        s('path', { d: linePath(0, n - 1, x, function (i) { return arr[i] == null ? null : y(arr[i]); }), fill: 'none', stroke: d[2], 'stroke-width': 2, 'stroke-linejoin': 'round' }, c.g);
      });
      crosshair(c, 0, n - 1, x, function (i, ev, dots) {
        var html = '<b>' + dstr(P.dates[i]) + '</b>';
        S.forEach(function (d) {
          if (!on[d[0]]) return;
          var v = P[d[0] + (raw ? 'Raw' : '')][i];
          if (v == null) return;
          s('circle', { cx: x(i), cy: y(v), r: 4.5, fill: d[2], stroke: '#fff', 'stroke-width': 2 }, dots);
          html += tr(d[2], d[1].split(':')[0], v.toFixed(1) + '%');
        });
        tip(html + '<div style="color:#bdc1c6;margin-top:3px">average of the last 22 days</div>', ev);
      });
    }
    live(draw);
  };

  /* ------------------------------------------------------------------ Table 3: accuracy */
  W.accuracy = function (m) {
    var hi = 0, HN = ['1 day', '5 days', '22 days'], A = D.accuracy.A, B = D.accuracy.B;
    var short = ['Log-HAR regression', 'Mean of the twenty model forecasts', 'Ten language models, names shown', 'Ten language models, names hidden', 'Neural network', 'Neural network with the answers'];
    var cols = [C.ink, C.real, C.shown, C.hidden, C.net, C.netfull];
    var ctl = h('div', { class: 'lv-controls' }, m);
    seg(ctl, 'Horizon', [[0, '1 day'], [1, '5 days'], [2, '22 days']], 0, function (v) { hi = v; draw(); });
    var box = h('div', null, m), ro = h('div', { class: 'lv-readout', style: 'display:block' }, m);
    var all = []; A.forEach(function (r) { r.v.forEach(function (v) { all.push(v); }); });
    var lo = Math.floor(Math.min.apply(null, all) * 100 - 1) / 100, hx = Math.ceil(Math.max.apply(null, all) * 100 + 1) / 100;
    function draw() {
      var har = A[0].v[hi];
      var rows = A.map(function (r, k) {
        return { label: short[k], marks: [{ v: r.v[hi], color: cols[k] }], from: har, lineColor: cols[k], text: f3(r.v[hi]) + (k ? pv(r.p[hi]) : ''),
          tip: function () { return '<b>' + r.label + '</b><br>Mean QLIKE at ' + HN[hi] + ': ' + f3(r.v[hi]) + (k ? '<br>Difference from log-HAR: ' + (r.v[hi] - har >= 0 ? '+' : '−') + Math.abs(r.v[hi] - har).toFixed(3) + '<br><i>p</i>-value against log-HAR: ' + r.p[hi].toFixed(3) : ''); } };
      });
      rowChart(box, { min: lo, max: hx, ticks: ticks(lo, hx, box.clientWidth < 620 ? 4 : 6), fmt: function (v) { return v.toFixed(2); }, xlabel: 'mean QLIKE, ' + HN[hi] + ' ahead (' + D.accuracy.days[hi].toLocaleString('en-US') + ' days)', labW: 268, valW: 128,
        refs: [{ v: har, label: 'log-HAR ' + f3(har) }], rows: rows, aria: 'Mean QLIKE of six forecasts at ' + HN[hi] });
      ro.innerHTML = B.map(function (r) { return '<div style="margin-top:4px">' + r.label + ': <b>' + (r.v[hi] < 0 ? '−' : '') + Math.abs(r.v[hi]).toFixed(4) + '</b> (<i>p</i> = ' + r.p[hi].toFixed(3) + ')</div>'; }).join('') +
        '<div class="lv-notes" style="margin-top:6px">A positive difference means that the second forecast has the lower loss.</div>';
    }
    live(draw);
  };

  /* ------------------------------------------------------------------ through time */
  W.paths = function (m) {
    var Pt = D.paths, view = 'f', hz = '1', yr = 'all';
    var SF = [['y', 'Realized volatility, next day', C.real, true], ['log_har', 'Log-HAR regression', C.ink, true], ['llm_mean_named', 'Language models, names shown', C.shown, true],
              ['llm_mean_blind', 'Language models, names hidden', C.hidden, true], ['net_nollm', 'Neural network', C.net, false], ['net_full', 'Neural network with the answers', C.netfull, false]];
    var SC = [['llm_mean_named', 'Language models, names shown', C.shown, true], ['llm_mean_blind', 'Language models, names hidden', C.hidden, true],
              ['net_nollm', 'Neural network', C.net, true], ['net_full', 'Neural network with the answers', C.netfull, true]];
    var ctl = h('div', { class: 'lv-controls' }, m);
    seg(ctl, '', [['f', 'The forecasts'], ['c', 'Running loss against log-HAR']], 'f', function (v) { view = v; hzSeg.style.display = v === 'c' ? '' : 'none'; legs(); draw(); });
    var hzSeg = seg(ctl, 'Horizon', [['1', '1 day'], ['5', '5 days'], ['22', '22 days']], '1', function (v) { hz = v; draw(); });
    hzSeg.style.display = 'none';
    seg(ctl, 'Zoom', [['all', 'All'], ['2022', '2022'], ['2023', '2023'], ['2024', '2024'], ['2025', '2025'], ['2026', '2026']], 'all', function (v) { yr = v; draw(); });
    var leg = h('div', { class: 'lv-controls' }, m), box = h('div', null, m);
    function legs() {
      leg.innerHTML = '';
      (view === 'f' ? SF : SC).forEach(function (d) { chk(leg, d[1], d[2], d[3], function (v) { d[3] = v; draw(); }, d[0] === 'log_har' ? 'dash' : 'line'); });
    }
    function draw() {
      var S = (view === 'f' ? SF : SC).filter(function (d) { return d[3]; });
      var src = view === 'f' ? Pt : Pt.cum[hz], dates = src.dates, rg = yearRange(dates, yr), a = rg[0], b = rg[1], i;
      var c = chart(box, 360, { l: 46, r: 14, t: 14, b: 30 }, view === 'f' ? 'One-day forecasts and realized volatility in the evaluation window' : 'Running sum of the QLIKE loss minus that of log-HAR');
      var x = lin(a, b, 0, c.iw), lo = Infinity, hi = -Infinity, y;
      S.forEach(function (d) { for (i = a; i <= b; i++) { lo = Math.min(lo, src[d[0]][i]); hi = Math.max(hi, src[d[0]][i]); } });
      if (!S.length) { lo = 1; hi = 2; }
      if (view === 'f') {
        lo = Math.max(2, lo * 0.9); hi = hi * 1.1;
        y = logScale(lo, hi, c.ih, 0);
        [2.5, 5, 10, 20, 40, 80, 160].forEach(function (v) { if (v < lo || v > hi) return; s('line', { x1: 0, x2: c.iw, y1: y(v), y2: y(v), stroke: C.grid }, c.g); st(c.g, -6, y(v) + 4, v + '%', { 'text-anchor': 'end' }); });
      } else {
        lo = Math.min(lo, 0); hi = Math.max(hi, 0);
        var pd = (hi - lo) * 0.06 || 1; lo -= pd; hi += pd;
        y = lin(lo, hi, c.ih, 0);
        ticks(lo, hi, 5).forEach(function (v) { s('line', { x1: 0, x2: c.iw, y1: y(v), y2: y(v), stroke: v === 0 ? C.ink : C.grid, 'stroke-dasharray': v === 0 ? '5 4' : '', 'stroke-width': v === 0 ? 1.5 : 1 }, c.g); st(c.g, -6, y(v) + 4, String(v), { 'text-anchor': 'end' }); });
        st(c.g, 4, y(0) - 6, 'log-HAR', { class: 'lv-strong' });
        st(c.g, c.iw - 2, 10, '↑ higher loss than log-HAR so far', { 'text-anchor': 'end' });
        st(c.g, c.iw - 2, c.ih - 6, '↓ lower loss than log-HAR so far', { 'text-anchor': 'end' });
      }
      (yr === 'all' ? yearMarks(dates, a, b) : monthMarks(dates, a, b)).forEach(function (t) { s('line', { x1: x(t[0]), x2: x(t[0]), y1: c.ih, y2: c.ih + 5, stroke: C.axis }, c.g); st(c.g, x(t[0]) + 3, c.ih + 18, t[1]); });
      S.forEach(function (d) {
        var arr = src[d[0]];
        s('path', { d: linePath(a, b, x, function (k) { return y(arr[k]); }), fill: 'none', stroke: d[2], 'stroke-width': d[0] === 'y' ? 1.2 : 1.8, 'stroke-linejoin': 'round',
          'stroke-dasharray': d[0] === 'log_har' ? '5 3' : '', 'stroke-opacity': d[0] === 'y' ? 0.9 : 1 }, c.g);
      });
      crosshair(c, a, b, x, function (k, ev, dots) {
        var html = '<b>' + dstr(dates[k]) + '</b>';
        S.forEach(function (d) {
          var v = src[d[0]][k];
          s('circle', { cx: x(k), cy: y(v), r: 4, fill: d[2], stroke: '#fff', 'stroke-width': 1.5 }, dots);
          html += tr(d[2], d[1], view === 'f' ? v.toFixed(1) + '%' : (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(2));
        });
        tip(html, ev);
      });
    }
    legs();
    live(draw);
  };

  /* ------------------------------------------------------------------ the other versions of the prompt */
  W.versions = function (m) {
    var V = D.versions, box = h('div', null, m);
    legend(m, [[C.shown, 'names shown'], [C.hidden, 'names hidden'], [C.ink, 'a coin toss', 'dash']]);
    m.insertBefore(m.lastChild, box);
    function rows(arr, color, baseLabel) {
      return arr.map(function (r) {
        return { label: r.label, marks: [{ v: r.share, color: color }], text: f1(r.share) + '%' + (r.change != null ? '  ·  ' + f1(r.change) + '%' : ''),
          tip: function () { return '<b>' + r.label + '</b>' + tr(color, 'Student-t set chosen', f1(r.share) + '%') + (r.change != null ? tr(C.ink3, 'Change in the one-day forecast', f1(r.change) + '%', 'line') : '') + tr(C.ink3, 'Mean QLIKE, one day', f3(r.qlike), 'line'); } };
      });
    }
    live(function () {
      rowChart(box, { min: 0, max: 100, ticks: [0, 25, 50, 75, 100], fmt: function (v) { return v + '%'; }, xlabel: 'Student-t set chosen, share of the sample days (second figure: change in the one-day forecast)', labW: 250, valW: 118,
        refs: [{ v: 50, label: '' }], aria: 'Share of days on which the Student-t set is chosen under each version of the prompt',
        rows: [{ header: 'Names shown' }].concat(rows(V.shown, C.shown), [{ header: 'Names hidden' }], rows(V.hidden, C.hidden)) });
    });
  };

  /* ------------------------------------------------------------------ answers that are copies */
  W.copies = function (m) {
    legend(m, [[C.shown, 'names shown'], [C.hidden, 'names hidden'], [C.shuf, 'names shuffled: the number under the name'], [C.shuf, 'names shuffled: the true value', 'ring']]);
    var box = h('div', null, m);
    function row(name, k, total) {
      return { label: name, marks: [{ v: k.shufTrue, color: C.shuf, ring: true }, { v: k.blind, color: C.hidden }, { v: k.shufName, color: C.shuf }, { v: k.named, color: C.shown }], text: f1(k.named) + '%',
        tip: function () { return '<b>' + name + '</b><br>One-day answers that copy today’s realized volatility' + tr(C.shown, 'names shown', f1(k.named) + '%') + tr(C.hidden, 'names hidden', f1(k.blind) + '%') + tr(C.shuf, 'shuffled: number under the name', f1(k.shufName) + '%') + tr(C.shuf, 'shuffled: true value', f1(k.shufTrue) + '%', 'ring'); } };
    }
    live(function () {
      var rows = D.llms.map(function (L) { return row(L.name, L.copy); });
      rows.push({ header: ' ' });
      rows.push(row('Mean of the ten', D.copyAll));
      rowChart(box, { min: 0, max: 100, ticks: [0, 25, 50, 75, 100], fmt: function (v) { return v + '%'; }, xlabel: 'share of the forecast days (the figure at the right: names shown)', labW: 190, valW: 62, rows: rows,
        aria: 'Share of one-day answers that are a copy of today’s realized volatility, for each language model' });
    });
  };

  /* ------------------------------------------------------------------ start */
  function start() {
    Array.prototype.forEach.call(document.querySelectorAll('[data-widget]'), function (m) {
      var f = W[m.getAttribute('data-widget')];
      if (!f) return;
      m.innerHTML = '';
      try { f(m); } catch (e) { m.innerHTML = '<p class="lv-wait">This figure could not be drawn in your browser.</p>'; if (window.console) console.error(e); }
    });
    var bar = document.getElementById('lvProgress');
    if (bar) {
      var onS = function () { var d = document.documentElement, t = d.scrollHeight - window.innerHeight; bar.style.width = (t > 0 ? Math.min(100, 100 * window.scrollY / t) : 0) + '%'; };
      window.addEventListener('scroll', onS, { passive: true });
      onS();
    }
    var a = document.querySelector('.nav a[href="/research.html"]');
    if (a) { a.classList.add('is-active'); a.setAttribute('aria-current', 'true'); }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();

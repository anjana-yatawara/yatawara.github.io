"""Open every rendered deck, walk the slides, operate every control, report errors, and save a poster image of each deck."""
import asyncio, sys, pathlib, subprocess, time, re, io
sys.path.insert(0, 'src')
from decks_all import D
from playwright.async_api import async_playwright
from PIL import Image
import os
PORT = int(os.environ.get('PORT', 8766)); SITE = os.environ.get('DECKS_DIR', 'decks/_site'); OUT = pathlib.Path(os.environ.get('POSTERS', 'posters')); OUT.mkdir(exist_ok=True)
PREP = {'13-build': ['Add 100'] * 3, '18-steps': ['Next step'] * 3, 'r-bootstrap': ['Add 500'] * 2, 'r-bias': ['Add 1000'], 'r-monte-carlo': ['Add 1000'] * 2, 'r-metropolis': ['Add 500'] * 2, '14-play': ['__play__'], '06-reveal': ['__next__'] * 3}
IGNORE = ('source-sans-pro', 'GLOBAL is not defined', 'favicon')
ERRJS = '''(() => { const s = document.querySelector('.reveal .slides section.present'); if (!s) return ['no slide'];
  const bad = [...s.querySelectorAll('.observablehq--error, [class*="ojs-error"], .callout-important')].map(e => e.innerText.slice(0, 160));
  const t = s.innerText; for (const w of ['NaN', 'undefined', 'Infinity', 'RuntimeError', 'SyntaxError', 'OJS ', 'toFixed', '${', 'Math.']) if (t.includes(w)) bad.push('text has ' + w + ': ' + t.replace(/\\s+/g, ' ').slice(Math.max(0, t.indexOf(w) - 60), t.indexOf(w) + 40));
  if (s.scrollHeight > 705) bad.push('content is taller than the slide: ' + s.scrollHeight + 'px of 700');
  const h = s.querySelector('h2'); if (h && h.offsetHeight > 1.5 * parseFloat(getComputedStyle(h).lineHeight)) bad.push('title wraps: ' + h.textContent);
  s.querySelectorAll('a[href], button, input, select, textarea, [tabindex]').forEach(e => { if (e.disabled || e.tabIndex < 0 || e.offsetParent === null) return; const r = e.getBoundingClientRect(); if (r.width < 8 || r.height < 8) bad.push('tiny focusable ' + e.tagName + ' ' + (e.title || e.textContent.trim().slice(0, 20))); });
  return bad; })()'''
AXE = 'tools/node_modules/axe-core/axe.min.js'
AXERUN = "axe.run(document, {runOnly: ['wcag2a','wcag2aa','wcag21a','wcag21aa']}).then(r => r.violations.map(v => v.id + ' [' + v.impact + '] x' + v.nodes.length + ' ' + v.nodes.slice(0,2).map(n => n.target.join(' ')).join(' | ')))"
only = sys.argv[1:]
async def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=SITE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    problems = 0
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
            for d in D:
                slug = d['slug']
                if only and slug not in only: continue
                pg = await b.new_page(viewport={'width': 1200, 'height': 800}); errs = []
                pg.on('pageerror', lambda e: errs.append('PAGEERROR ' + str(e)[:160]))
                pg.on('console', lambda m: errs.append('CONSOLE ' + m.text[:160]) if m.type == 'error' else None)
                await pg.goto(f'http://localhost:{PORT}/{slug}.html'); await pg.wait_for_function('window.Reveal && Reveal.isReady()', timeout=20000); await pg.wait_for_timeout(2500)
                n = await pg.evaluate('Reveal.getTotalSlides()'); found = []
                await pg.add_script_tag(path=AXE)
                await pg.evaluate(f'Reveal.slide({min(d["poster"], n - 1)})'); await pg.wait_for_timeout(1200)
                for lab in PREP.get(slug, []):
                    if lab == '__play__': await pg.click('section.present button:text-is("Play")'); await pg.wait_for_timeout(5000); await pg.click('section.present button:text-is("Pause")')
                    elif lab == '__next__': await pg.evaluate('Reveal.next()')
                    else: await pg.click(f'section.present button:text-is("{lab}")')
                    await pg.wait_for_timeout(350)
                await pg.wait_for_timeout(500)
                png = await pg.screenshot(); Image.open(io.BytesIO(png)).convert('RGB').save(OUT / f'{slug}.webp', quality=84, method=6)
                for i in range(n):
                    await pg.evaluate(f'Reveal.slide({i})'); await pg.wait_for_timeout(700)
                    found += [f'slide {i}: {x}' for x in await pg.evaluate(ERRJS)]
                    found += [f'slide {i} axe: {x}' for x in await pg.evaluate(AXERUN)]
                    # operate every control on this slide
                    k = await pg.evaluate('''(() => { const s = document.querySelector('section.present'); let k = 0;
                      const fire = (e, t) => e.dispatchEvent(new Event(t, {bubbles: true}));
                      s.querySelectorAll('input[type=range]').forEach(e => { const v = e.value; for (const x of [e.min, e.max, v]) { e.value = x; fire(e, 'input'); k++; } });
                      s.querySelectorAll('input[type=radio]').forEach(e => { e.click(); k++; });
                      s.querySelectorAll('select').forEach(e => { [...e.options].forEach((o, j) => { e.selectedIndex = j; fire(e, 'input'); fire(e, 'change'); k++; }); });
                      s.querySelectorAll('button').forEach(e => { if (!e.closest('.reveal .controls, .slide-menu-button')) { e.click(); e.click(); k++; } });
                      s.querySelectorAll('input[type=checkbox]').forEach(e => { e.click(); k++; });
                      return k; })()''')
                    if k:
                        await pg.wait_for_timeout(1200); found += [f'slide {i} after controls: {x}' for x in await pg.evaluate(ERRJS)]
                        # extremes: all sliders at min, then all at max
                        for which in ('min', 'max'):
                            await pg.evaluate('''(w) => { document.querySelector('section.present').querySelectorAll('input[type=range]').forEach(e => { e.value = e[w]; e.dispatchEvent(new Event('input', {bubbles: true})); }); }''', which)
                            await pg.wait_for_timeout(500); found += [f'slide {i} sliders at {which}: {x}' for x in await pg.evaluate(ERRJS)]
                        await pg.evaluate('''() => document.querySelector('section.present').querySelectorAll('input[type=checkbox]').forEach(e => { if (e.checked) e.click(); })''')
                errs = [e for e in errs if not any(s in e for s in IGNORE) and 'Failed to load resource' not in e]
                found = list(dict.fromkeys(found))
                if found or errs: problems += 1; print('✗', slug, n, 'slides'); [print('    ', x[:230]) for x in (found + errs)[:6]]
                else: print('✓', slug, n)
                await pg.close()
            await b.close()
    finally: srv.terminate()
    print('decks with problems:', problems)
asyncio.run(main())

"""Every control must change something on its slide. Move each slider to both ends, pick each option, and compare the slide before and after."""
import asyncio, sys, subprocess, time, os
sys.path.insert(0, 'src')
from decks_all import D
from playwright.async_api import async_playwright
PORT = int(os.environ.get('PORT', 8774))
FP = "(() => { const s = document.querySelector('section.present'); return s.innerText + '|' + [...s.querySelectorAll('svg')].map(v => v.outerHTML.length + ':' + v.outerHTML.slice(-4000)).join(','); })()"
ACT = '''async ([i, k]) => {
  const s = document.querySelector('section.present'), f = [...s.querySelectorAll('form[class*="oi-"]')][i];
  const fire = (e) => { e.dispatchEvent(new Event('input', {bubbles: true})); e.dispatchEvent(new Event('change', {bubbles: true})); };
  const r = f.querySelector('input[type=range]'), radios = [...f.querySelectorAll('input[type=radio]')], sel = f.querySelector('select');
  if (r && !r.disabled) { r.value = k === 0 ? r.min : r.max; fire(r); return 'range'; }
  if (radios.length) { const o = radios[k % radios.length]; if (o.disabled) return ''; o.click(); return 'radio'; }
  if (sel) { sel.selectedIndex = k % sel.options.length; fire(sel); return 'select'; }
  return '';
}'''
async def main(only):
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=os.environ.get('DECKS_DIR', 'decks/_site'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    bad = []
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
            for d in D:
                if only and d['slug'] not in only: continue
                pg = await b.new_page(viewport={'width': 1200, 'height': 800})
                await pg.goto(f"http://localhost:{PORT}/{d['slug']}.html"); await pg.wait_for_function('window.Reveal && Reveal.isReady()'); await pg.wait_for_timeout(1500)
                n = await pg.evaluate('Reveal.getTotalSlides()')
                for sl in range(n):
                    await pg.evaluate(f'Reveal.slide({sl})'); await pg.wait_for_timeout(900)
                    nf = await pg.evaluate("document.querySelectorAll('section.present form[class*=\"oi-\"]').length")
                    for i in range(nf):
                        label = await pg.evaluate("(i) => ([...document.querySelectorAll('section.present form[class*=\"oi-\"]')][i].querySelector('label')?.textContent || '').trim()", i)
                        prints = {await pg.evaluate(FP)}; kind = ''
                        for k in range(3):
                            kind = await pg.evaluate(ACT, [i, k]) or kind
                            await pg.wait_for_timeout(450); prints.add(await pg.evaluate(FP))
                        if kind and len(prints) < 2: bad.append(f"{d['slug']} slide {sl}: '{label}' ({kind}) changes nothing")
                await pg.close()
                print('done', d['slug'], flush=True)
            await b.close()
    finally: srv.terminate()
    for x in bad: print('DEAD', x)
    print(len(bad), 'dead controls')
asyncio.run(main(sys.argv[1:]))

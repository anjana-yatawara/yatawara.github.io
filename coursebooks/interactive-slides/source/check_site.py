"""Check the built book: links, copy text, the accessibility scanner on every page, and screenshots."""
import asyncio, sys, pathlib, subprocess, time, re, html
from playwright.async_api import async_playwright
S = pathlib.Path('site'); PORT = 8771; AXE = 'tools/node_modules/axe-core/axe.min.js'
shots = sys.argv[1:]
def links():
    bad = []
    for f in S.glob('*.html'):
        t = f.read_text()
        for m in re.finditer(r'(?:href|src|data-run|data-full)="([^"]+)"', t):
            u = html.unescape(m.group(1))
            if u.startswith(('http', 'mailto:', '#')): continue
            p = S / u.split('#')[0].split('?')[0]
            if not p.exists(): bad.append(f'{f.name}: {u}')
    return bad
async def main():
    print('broken local links:', links()[:10])
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=S, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
            ctx = await b.new_context(viewport={'width': 1440, 'height': 900}); pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
            viol = {}; copybad = []; over = []
            for f in sorted(S.glob('*.html')):
                await pg.goto(f'http://localhost:{PORT}/{f.name}'); await pg.wait_for_timeout(250 if f.name != 'index.html' else 2500)
                await pg.add_script_tag(path=AXE)
                v = await pg.evaluate("axe.run(document, {runOnly: ['wcag2a','wcag2aa','wcag21a','wcag21aa','best-practice']}).then(r => r.violations.map(v => v.id + ' x' + v.nodes.length + ' ' + v.nodes[0].target.join(' ')))")
                if v: viol[f.name] = v
                # every Download link next to a code card must hold exactly the text that Copy copies
                pairs = await pg.evaluate("[...document.querySelectorAll('.codecard')].map(c => [c.querySelector('code').textContent, (c.querySelector('a[download]') || {getAttribute: () => null}).getAttribute('href')])")
                for text, href in pairs:
                    if href and (S / href).read_text().rstrip('\n') != text.rstrip('\n'): copybad.append(f'{f.name}: {href}')
                w = await pg.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth')
                if w > 1: over.append(f'{f.name} desktop +{w}px')
            print('pages with accessibility findings:', len(viol)); [print('  ', k, v[:4]) for k, v in list(viol.items())[:8]]
            print('copy text differs from file:', copybad[:5]); print('script errors:', errs[:5])
            m = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2); mp = await m.new_page()
            for f in sorted(S.glob('*.html')):
                await mp.goto(f'http://localhost:{PORT}/{f.name}'); await mp.wait_for_timeout(200)
                w = await mp.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth')
                if w > 1: over.append(f'{f.name} phone +{w}px')
            print('pages wider than the screen:', over[:10])
            for name in shots:
                await pg.goto(f'http://localhost:{PORT}/{name}'); await pg.wait_for_timeout(3500 if name == 'index.html' else 900); await pg.screenshot(path=f'/tmp/site_{name}.png')
                await mp.goto(f'http://localhost:{PORT}/{name}'); await mp.wait_for_timeout(3000 if name == 'index.html' else 700); await mp.screenshot(path=f'/tmp/site_{name}_phone.png')
            # the live preview and the copy button
            await pg.goto(f'http://localhost:{PORT}/09-curve.html'); await pg.click('[data-run]'); await pg.wait_for_timeout(5000)
            fr = pg.frame_locator('.stage iframe'); print('live preview has a slider:', await fr.locator('input[type=range]').count() > 0)
            await ctx.grant_permissions(['clipboard-read', 'clipboard-write']); await pg.click('[data-copy]'); await pg.wait_for_timeout(300)
            clip = await pg.evaluate('navigator.clipboard.readText()'); href = await pg.get_attribute('.codecard a[download]', 'href'); print('copy button copied the file:', href, clip.rstrip() == (S / href).read_text().rstrip(), '| button says:', await pg.inner_text('[data-copy]'))
            # the finder on the ready-made page
            await pg.goto(f'http://localhost:{PORT}/recipes.html'); await pg.fill('#find', 't test'); await pg.wait_for_timeout(600)
            print('finder "t test" shows:', await pg.evaluate("[...document.querySelectorAll('.tile:not([hidden]) b')].map(b => b.innerText).join(' | ')"))
            await pg.fill('#find', 'zzzz'); await pg.wait_for_timeout(400); print('no match message shown:', await pg.is_visible('.empty'))
            await b.close()
    finally: srv.terminate()
asyncio.run(main())

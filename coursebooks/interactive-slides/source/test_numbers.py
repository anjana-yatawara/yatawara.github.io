"""Set the controls of each tool, read the numbers the slide shows, and compare them with R.

Each case: (slug, settings, checks). Settings are applied in order, by the control's label.
A check is (kind, regex, R expression). The regex pulls the shown value out of the slide text.
{code0}, {code1} in an R expression stand for the R code the slide itself prints.
kinds: num (number, compared to the shown decimals), nums (comma list), str (exact text), p (probability shown by fmtp).
"""
import asyncio, sys, subprocess, time, re, json, pathlib
from playwright.async_api import async_playwright
sys.path.insert(0, 'tests')
PORT = 8768
SET = '''async ([lab, val]) => {
  const s = document.querySelector('section.present');
  const f = [...s.querySelectorAll('form[class*="oi-"]')].find(f => (f.querySelector('label')?.textContent || '').trim() === lab);
  if (!f) return 'no control ' + lab;
  const rng = f.querySelector('input[type=range]'), num = f.querySelector('input[type=number]');
  const radios = [...f.querySelectorAll('input[type=radio]')], sel = f.querySelector('select'), txt = f.querySelector('input[type=text]');
  if (rng) { num.value = val; num.dispatchEvent(new Event('input', {bubbles: true})); if (Math.abs(+rng.value - val) > 1e-9) return 'could not set ' + lab + ' to ' + val + ' (slider shows ' + rng.value + ')'; }
  else if (radios.length) { const r = radios.find(r => r.parentElement.textContent.trim() === val); if (!r) return 'no option ' + val; r.click(); }
  else if (sel) { const i = [...sel.options].findIndex(o => o.textContent.trim() === val); if (i < 0) return 'no option ' + val; sel.selectedIndex = i; sel.dispatchEvent(new Event('input', {bubbles: true})); }
  else if (txt) { txt.value = val; txt.dispatchEvent(new Event('input', {bubbles: true})); }
  else return 'unknown control ' + lab;
  return '';
}'''
CLICK = '''(lab) => { const b = [...document.querySelectorAll('section.present button')].find(b => b.textContent.trim() === lab); if (!b) return 'no button ' + lab; b.click(); return ''; }'''
READ = '''() => { const s = document.querySelector('section.present');
  return {text: s.innerText.replace(/\\s+/g, ' '), codes: [...s.querySelectorAll('.cell-output-display code')].map(c => c.textContent)}; }'''

def load_cases():
    import importlib
    cases = []
    for f in sorted(pathlib.Path('tests').glob('cases_*.py')):
        cases += importlib.import_module(f.stem).CASES
    return cases

def decimals(s):
    return len(s.split('.')[1]) if '.' in s else 0

async def collect(cases, only):
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=__import__('os').environ.get('DECKS_DIR', 'decks/_site'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    out = []
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
            pg = None; cur = None
            for slug, settings, checks in cases:
                if only and slug.partition('#')[0] not in only: continue
                if slug != cur:
                    if pg: await pg.close()
                    pg = await b.new_page(viewport={'width': 1200, 'height': 800}); cur = slug
                    base, _, idx = slug.partition('#')
                    await pg.goto(f'http://localhost:{PORT}/{base}.html#/{idx or 1}'); await pg.wait_for_function('window.Reveal && Reveal.isReady()'); await pg.wait_for_timeout(2500)
                err = ''
                for lab, val in settings:
                    e = await pg.evaluate(CLICK, lab[7:]) if lab.startswith('button:') else await pg.evaluate(SET, [lab, val])
                    err = err or e; await pg.wait_for_timeout(250 if not lab.startswith('button:') else 400)
                await pg.wait_for_timeout(500)
                got = await pg.evaluate(READ)
                got['ojs'] = {}
                for name in sorted({m for _, _, e in checks for m in re.findall(r'\{ojs:(\w+)\}', e)}):
                    got['ojs'][name] = await pg.evaluate("(n) => window._ojs.ojsConnector.mainModule.value(n).then(v => JSON.stringify(v))", name)
                out.append((slug, settings, checks, got, err))
            await b.close()
    finally: srv.terminate()
    return out

def run_r(exprs):
    script = 'options(digits = 15)\n' + ''.join(f'cat(tryCatch({{v <- {e}; if (is.character(v)) paste(v, collapse = "|") else paste(format(v, digits = 15), collapse = "|")}}, error = function(err) paste("ERROR", conditionMessage(err))), "\\n", sep = "")\n' for e in exprs)
    pathlib.Path('/tmp/check.R').write_text(script)
    r = subprocess.run(['Rscript', '/tmp/check.R'], capture_output=True, text=True)
    lines = r.stdout.split('\n')
    if r.returncode or len(lines) < len(exprs): print(r.stderr[-2000:]); sys.exit(1)
    return lines[:len(exprs)]

def main():
    only = sys.argv[1:]
    cases = load_cases()
    res = asyncio.run(collect(cases, only))
    jobs = []  # (index into res, check, shown, rexpr)
    fails = []
    for i, (slug, settings, checks, got, err) in enumerate(res):
        if err: fails.append(f'{slug} {settings}: {err}'); continue
        for kind, rx, rexpr in checks:
            m = re.search(rx, got['text'])
            if not m: fails.append(f'{slug} {settings}: pattern {rx!r} not in: {got["text"][-300:]}'); continue
            e = rexpr
            for k, c in enumerate(got['codes']): e = e.replace('{code%d}' % k, c)
            for name, js in got.get('ojs', {}).items(): e = e.replace('{ojs:%s}' % name, 'jsonlite::fromJSON(r"---(' + js + ')---")')
            jobs.append((i, kind, m.group(1), e))
    vals = run_r([j[3] for j in jobs])
    n_ok = 0
    for (i, kind, shown, e), v in zip(jobs, vals):
        slug, settings = res[i][0], res[i][1]
        ok = False
        if v.startswith('ERROR'): fails.append(f'{slug} {settings}: R error for {e}: {v}'); continue
        if kind == 'str': ok = shown.strip() == v.strip()
        elif kind == 'p':
            x = float(v); shown = shown[2:] if shown.startswith('= ') else shown
            if shown == '< 0.0001': ok = 0 < x < 0.0001
            elif shown == '> 0.9999': ok = 0.9999 < x < 1
            elif shown in ('0', '1'): ok = abs(x - float(shown)) < 1e-12
            else: ok = abs(float(shown) - x) <= 0.5 * 10 ** -decimals(shown) + 1e-9
        elif kind == 'num':
            x = float(v); sh = shown.replace(' ', '').replace('+', '').replace('−', '-').replace(',', ''); ok = abs(float(sh) - x) <= 0.5 * 10 ** -decimals(sh) + 1e-9
        elif kind.startswith('abs:'):
            x = float(v); ok = abs(float(shown.replace('−', '-')) - x) <= float(kind[4:])
        elif kind.startswith('approx:'):
            x = float(v); ok = abs(float(shown.replace('−', '-')) - x) <= float(kind[7:]) * abs(x)
        elif kind == 'nums':
            a = [s.strip().replace('−', '-') for s in shown.split(',')]; xs = [float(t) for t in v.split('|')]
            ok = len(a) == len(xs) and all(abs(float(s) - x) <= 0.5 * 10 ** -decimals(s) + 1e-9 for s, x in zip(a, xs))
        if ok: n_ok += 1
        else: fails.append(f'{slug} {settings}: shown {shown!r} but R says {v!r} for {e}')
    print(f'{n_ok} checks agree with R')
    for f in fails: print('FAIL', f)
    print(f'{len(fails)} failures')

if __name__ == '__main__': main()

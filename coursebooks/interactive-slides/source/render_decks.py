"""Write every example deck into decks/ (a Quarto project, so the libraries are shared) and render them."""
import sys, pathlib, subprocess, shutil
sys.path.insert(0, 'src')
from decks_all import D
P = pathlib.Path('decks'); P.mkdir(exist_ok=True)
(P / '_quarto.yml').write_text('project:\n  type: website\n  output-dir: _site\nwebsite:\n  title: "Example decks"\n')
(P / 'index.qmd').write_text('---\ntitle: "Example decks"\n---\n\nExample decks for the guide.\n')
keep = {'_quarto.yml', 'index.qmd'}
for d in D:
    (P / (d['slug'] + '.qmd')).write_text(d['qmd']); keep.add(d['slug'] + '.qmd')
    for name, text in d['files'].items(): (P / name).write_text(text); keep.add(name)
for f in P.glob('*.qmd'):
    if f.name not in keep: f.unlink()
only = sys.argv[1:]
out = ''; code = 0
for target in ([[f'{s}.qmd'] for s in only] if only else [[]]):   # one file per call: quarto merges several files given at once
    r = subprocess.run(['quarto', 'render'] + target, cwd=P, capture_output=True, text=True); out += r.stdout + r.stderr; code = code or r.returncode
class R: returncode = code
r = R
bad = [l for l in out.splitlines() if 'ERROR' in l or 'Error' in l or 'WARN' in l]
print('exit', r.returncode, '| rendered', len(list((P / '_site').glob('*.html'))), 'html files'); print('\n'.join(bad[:20]))
if r.returncode: print(out[-1500:])

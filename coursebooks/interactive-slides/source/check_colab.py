"""Check the Google Colab notebooks: valid files, every cell runs, the saved outputs are what the cells produce, and every link points to something that exists."""
import json, re, sys, zipfile, pathlib
import nbformat
from nbclient import NotebookClient
sys.path.insert(0, 'src')
import colab

S = pathlib.Path('site'); STARTER = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '../../interactive-slides-colab')
bad = []; nbs = sorted((S / 'colab').glob('*.ipynb'))


def local(url):
    """A link to the book's website, as a path in site/."""
    return S / url[len(colab.SITE):].split('#')[0].split('?')[0]


r_cells = []
for f in nbs:
    nb = nbformat.read(f, as_version=4)
    try: nbformat.validate(nb)
    except Exception as e: bad.append(f'{f.name}: not a valid notebook: {e}')
    ids = [c.id for c in nb.cells]
    if len(set(ids)) != len(ids): bad.append(f'{f.name}: repeated cell ids')
    text = json.dumps(nb)
    for url in set(re.findall(r'https?://[^\s"\')\]\\<>]+', text)):
        if url.startswith(colab.SITE) and not local(url).exists(): bad.append(f'{f.name}: {url} does not exist in the book')
        if url.startswith('https://colab.research.google.com/github/' + colab.REPO):
            if url != colab.colab_url(f.name): bad.append(f'{f.name}: links to another notebook {url}')
        if url.startswith('https://colab.research.google.com/github/' + colab.STARTER):
            if not (STARTER / 'notebooks' / url.rsplit('/', 1)[1]).exists(): bad.append(f'{f.name}: no starter notebook {url}')
    m = re.search(r"```r\n(.*?)\n```", ''.join(nb.cells[3].source), re.S)
    if not m: bad.append(f'{f.name}: no R line')
    else: r_cells.append(nbformat.v4.new_code_cell(m.group(1)))
    # run it and compare the outputs with the saved ones
    saved = [[(o.output_type, ''.join(o.data['text/html'])) for o in c.outputs] for c in nb.cells if c.cell_type == 'code']
    run = nbformat.read(f, as_version=4)
    for c in run.cells:
        if c.cell_type == 'code': c.outputs = []
    NotebookClient(run, kernel_name='python3', timeout=60).execute()
    got = [[(o.output_type, ''.join(o.data['text/html'])) for o in c.outputs] for c in run.cells if c.cell_type == 'code']
    errors = [o for c in run.cells if c.cell_type == 'code' for o in c.outputs if o.output_type == 'error']
    if errors: bad.append(f'{f.name}: {errors[0].ename}: {errors[0].evalue}')
    if got != saved: bad.append(f'{f.name}: saved outputs differ from what the cells produce')
print(f'{len(nbs)} notebooks run and compared')

# the R line in every notebook, run in the R kernel
rnb = nbformat.v4.new_notebook(cells=r_cells)
NotebookClient(rnb, kernel_name='ir', timeout=60).execute()
for f, c in zip(nbs, rnb.cells):
    outs = [o for o in c.outputs if o.output_type == 'error' or 'text/html' in o.get('data', {})]
    if not outs or outs[0].output_type == 'error' or '<iframe' not in outs[0].data['text/html']: bad.append(f'{f.name}: the R line does not show the slide')
    elif 'title="Live slide:' not in outs[0].data['text/html']: bad.append(f'{f.name}: the R line lost the title')
print(f'{len(rnb.cells)} R lines run')

# the zip holds the same files
z = zipfile.ZipFile(S / 'files/colab-notebooks.zip')
names = sorted(n for n in z.namelist() if n.endswith('.ipynb'))
if [n.split('/')[-1] for n in names] != [f.name for f in nbs]: bad.append('zip: different notebooks')
for n in names:
    if z.read(n).decode() != (S / 'colab' / n.split('/')[-1]).read_text(): bad.append(f'zip: {n} differs')
print('problems:', len(bad)); [print('  ', b) for b in bad[:20]]

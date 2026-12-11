"""Google Colab companions: one notebook for each ready-made slide, the card on each slide's page, and the page that explains them."""
import html, json, pathlib
from IPython.display import IFrame

SITE = 'https://www.yatawara.com/coursebooks/interactive-slides/'
REPO, FOLDER = 'anjana-yatawara/yatawara.github.io', 'coursebooks/interactive-slides/colab'
STARTER = 'anjana-yatawara/interactive-slides-colab'
BADGE = 'https://colab.research.google.com/assets/colab-badge.svg'
HEIGHT = 560
# Three slides also exist as plain HTML and JavaScript that run inside a Colab cell
PORTS = {'r-normal-calc': 'normal-probabilities', 'r-clt': 'sample-means', 'r-confidence-intervals': 'confidence-intervals'}
PORT_TEXT = {k: pathlib.Path(f'web/colab/{v}.html').read_text().strip() + '\n' for k, v in PORTS.items()}


def colab_url(name):
    return f'https://colab.research.google.com/github/{REPO}/blob/main/{FOLDER}/{name}'


def starter_url(nb):
    return f'https://colab.research.google.com/github/{STARTER}/blob/main/notebooks/{nb}'


def deck_url(d):
    return f"{SITE}decks/{d['slug']}.html#/{d['poster']}"


def frame_title(d):
    # a straight quote would end the Python or HTML string, so use the typographic one
    return html.escape('Live slide: ' + d['deck_title'].replace("'", '’'), quote=True)


def md_text(s):
    for ch in '\\`*_':
        s = s.replace(ch, '\\' + ch)
    return s


def py_cell(d):
    return (f'from IPython.display import IFrame\n\n'
            f'IFrame("{deck_url(d)}",\n'
            f'       width="100%", height={HEIGHT}, extras=[\'title="{frame_title(d)}"\'])')


def r_line(d):
    return (f"IRdisplay::display_html('<iframe\n"
            f"  src=\"{deck_url(d)}\"\n"
            f"  title=\"{frame_title(d)}\" width=\"100%\" height=\"{HEIGHT}\"\n"
            f"  style=\"border: 0\" allowfullscreen></iframe>')")


def _lines(text):
    out = text.split('\n')
    return [l + '\n' for l in out[:-1]] + ([out[-1]] if out[-1] else [])


def _md(cid, text):
    return {'cell_type': 'markdown', 'id': cid, 'metadata': {}, 'source': _lines(text)}


def _code(cid, text, outputs, n):
    return {'cell_type': 'code', 'execution_count': n, 'id': cid, 'metadata': {}, 'outputs': outputs, 'source': _lines(text)}


def notebook(d, num, title, qmd_name, ipynb_name, n_tools):
    s = d['slug']; cells = []; k = [0]
    def cid():
        k[0] += 1; return f'{s}-{k[0]}'
    cells.append(_md(cid(), f"""# {num}. {md_text(title)}

{md_text(d['say'])}

[![Open In Colab]({BADGE})]({colab_url(ipynb_name)})

This notebook goes with [ready-made slide {num}]({SITE}{s}.html) in *Interactive slides for statistics* by Anjana Yatawara."""))
    cells.append(_md(cid(), '## The slide\n\nClick the slide, then use the arrow keys. It runs in your browser, so it works before you connect a runtime.'))
    frame = IFrame(deck_url(d), width='100%', height=HEIGHT, extras=[f'title="{frame_title(d)}"'])
    cells.append(_code(cid(), py_cell(d), [{'output_type': 'execute_result', 'execution_count': 1, 'metadata': {},
                                           'data': {'text/html': _lines(frame._repr_html_()), 'text/plain': ['<IPython.lib.display.IFrame object>']}}], 1))
    cells.append(_md(cid(), f"""## Use it in your own notebook

- Copy the cell above into any Colab notebook, or keep this one: **File > Save a copy in Drive**.
- Add text cells around the slide for your own notes. They take LaTeX math between dollar signs: `$\\sqrt{{n}}$` shows as $\\sqrt{{n}}$.
- To present, choose **View > Start slideshow from beginning**. Each heading with its cell becomes one slide, and the slide stays live.

In Colab's R runtime (**Runtime > Change runtime type > R**), this line shows the same slide:

```r
{r_line(d)}
```"""))
    qmd = f'[{qmd_name}]({SITE}files/{qmd_name})'
    if s in PORTS:
        cells.append(_md(cid(), f"""## Change it here

The cell below is the same slide written as plain HTML and JavaScript, so it runs inside this notebook and you can edit every line. It loads Observable Plot and Inputs, the libraries the slide uses, from the web. Change a number, then run the cell.

The slide above is made from one Quarto file, {qmd}. [The book]({SITE}index.html) shows how to change it in RStudio."""))
        cells.append(_code(cid(), '%%html\n' + PORT_TEXT[s], [{'output_type': 'display_data', 'metadata': {},
                                                               'data': {'text/html': _lines(PORT_TEXT[s]), 'text/plain': ['<IPython.core.display.HTML object>']}}], 2))
    else:
        cells.append(_md(cid(), f"""## Change the slide

The slide is made from one Quarto file, {qmd}. Change its numbers in RStudio and render it. [The book]({SITE}index.html) shows how, one step at a time.

To change a slide inside Colab, see [three slides written as plain HTML and JavaScript]({starter_url('2-run-slide-code-in-a-cell.ipynb')}). They run in a cell, and you can edit every line."""))
    cells.append(_md(cid(), f"""## More

- [Use the slides in Google Colab]({SITE}colab.html): every way to use them, with starter notebooks
- [All {n_tools} ready-made slides]({SITE}recipes.html)"""))
    return {'cells': cells, 'metadata': {'colab': {'provenance': []}, 'kernelspec': {'display_name': 'Python 3', 'name': 'python3'},
                                         'language_info': {'name': 'python'}}, 'nbformat': 4, 'nbformat_minor': 5}


def dumps(nb):
    return json.dumps(nb, indent=1, ensure_ascii=False) + '\n'


def card(ipynb_name, esc):
    return f'''<div class="card colabcard" role="group" aria-label="Google Colab notebook">
<div class="cardhead"><span class="file">{esc(ipynb_name)}</span><a class="btn line small" href="{colab_url(ipynb_name)}" target="_blank" rel="noopener">Open in Colab<span class="sr"> (opens in a new tab)</span></a><a class="btn line small" href="colab/{esc(ipynb_name)}" download="{esc(ipynb_name)}">Download</a></div>
<p>The same slide in a Google Colab notebook. It works before you connect a runtime, and you can copy it into your own notebook. <a href="colab.html">How to use the slides in Colab</a></p>
</div>'''


ZIP_README = """Google Colab notebooks for "Interactive slides for statistics"
https://www.yatawara.com/coursebooks/interactive-slides/colab.html

One notebook for each ready-made slide, numbered {first} to {last} like the book.

To open one: go to colab.research.google.com, choose File, then Upload notebook,
and pick the file. Each slide's page in the book also has an Open in Colab button.

The slides load from the book's website, so keep an internet connection.
"""

STARTERS = [('1-show-ready-made-slides.ipynb', 'Show ready-made slides', 'Any of the slides in a cell, with the list of every slide name.'),
            ('2-run-slide-code-in-a-cell.ipynb', 'Run a slide’s code in a cell', 'Three slides written as plain HTML and JavaScript, ready to edit.'),
            ('3-python-sliders.ipynb', 'Python sliders', 'The same ideas with <code>ipywidgets</code> and Colab’s form fields.'),
            ('4-same-in-r.ipynb', 'The same in R', 'Notebooks 1 and 2 in Colab’s R runtime.')]


def PAGE(codecard, esc, example, n_tools, ported):
    rows = ''.join(f'<tr><td>{i + 1}. {t}</td><td>{w}</td><td><a href="{starter_url(nb)}" target="_blank" rel="noopener">Open in Colab<span class="sr">: {t} (opens in a new tab)</span></a></td></tr>'
                   for i, (nb, t, w) in enumerate(STARTERS))
    pills = ''.join(f'<a href="{slug}.html">{esc(label)}</a>' for slug, label in ported)
    return f'''<p class="where">Start</p>
<h1>Use the slides in Google Colab</h1>
<p class="lead">Every ready-made slide also comes as a Google Colab notebook. Open one, save a copy, and build your lesson around the slide. There is nothing to install.</p>
<h2>Open a slide’s notebook</h2>
<div class="prose"><p>Each <a href="recipes.html">ready-made slide</a> has an <b>Open in Colab</b> button below its code. The slide is in the notebook’s first code cell and already works: it runs in your browser, so it needs no runtime. Click the slide, then use the arrow keys.</p>
<p>To keep your own copy, choose <b>File</b>, then <b>Save a copy in Drive</b>. Add text cells around the slide for your notes. Text cells take LaTeX math between dollar signs.</p></div>
<p class="actions"><a class="btn line" href="files/colab-notebooks.zip" download>Download all {n_tools} notebooks (.zip)</a></p>
<h2>Put a slide in any notebook</h2>
<div class="prose"><p>These lines show a slide in any Colab notebook. For another slide, change <code>{example['slug']}</code> to the name in the address of that slide’s page.</p></div>
<div class="codes">{codecard(py_cell(example), 'py', 'A code cell in Colab')}</div>
<div class="prose"><p>In Colab’s R runtime (<b>Runtime</b>, <b>Change runtime type</b>, <b>R</b>), use this line instead.</p></div>
<div class="codes">{codecard(r_line(example), 'r', 'A code cell in the R runtime')}</div>
<h2>Change a slide in Colab</h2>
<div class="prose"><p>The slides load from this website, so you change them in RStudio, not in Colab. Three slides also come as plain HTML and JavaScript that run inside a cell: normal probabilities, sample means and confidence intervals. Their notebooks have the code below the slide. Start a cell with <code>%%html</code>, paste one in, and change what you like. They use Observable Plot and Inputs, the same libraries as the slides.</p></div>
<p class="built"><span>The three slides</span>{pills}</p>
<h2>Rebuild a slide in Python</h2>
<div class="prose"><p>When students should read and change the code, write the slide in Python. <code>ipywidgets</code> and Colab’s own form fields make sliders. Each move runs Python, so this needs a connected runtime. Starter notebook 3 below has two examples.</p></div>
<h2>Present from Colab</h2>
<div class="prose"><p>Choose <b>View</b>, then <b>Start slideshow from beginning</b>. Each heading with its cell becomes one slide, and the slides stay live. You can also add <code>#slideshowMode=true</code> to the end of a notebook’s address.</p></div>
<h2>Starter notebooks</h2>
<div class="prose"><p>Four short notebooks show each way side by side. They are in one <a href="https://github.com/{STARTER}">GitHub repository</a>.</p></div>
<div class="scroll"><table class="t"><thead><tr><th scope="col">Notebook</th><th scope="col">What it shows</th><th scope="col">Open</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>Good to know</h2>
<div class="prose"><ul>
<li><b>Internet.</b> The slides load from this website, so the notebooks need the internet, like the slides themselves.</li>
<li><b>Running is optional.</b> The saved slides work without running anything. Run a cell only after you change it.</li>
<li><b>A warning when you run a cell.</b> Colab says the notebook was not written by Google. Click <b>Run anyway</b>. The slide cell only shows a web page.</li>
</ul></div>
'''

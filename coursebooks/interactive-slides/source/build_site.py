"""Build the book: site/ is a plain folder of static files that can sit in any folder of a website."""
import sys, pathlib, shutil, html, re, zipfile
sys.path.insert(0, 'src')
from decks_all import D
from decks_a import KIT, FIX
from pages2 import SETUP, OTHER, ACCESS, SHARE, MAP
from meta import STEPS, EXTRA_FILES, GROUPS
import colab
from pygments import highlight
from pygments.lexers import YamlLexer, JavascriptLexer, SLexer, ScssLexer, HtmlLexer, BashLexer, PythonLexer
from pygments.formatters import HtmlFormatter

OUT = pathlib.Path('site'); BY = {d['slug']: d for d in D}
LESSONS = [d for d in D if d['kind'] == 'lesson']
TOOLS = [BY[s] for _, items in GROUPS for s, _, _ in items]
NUM, TITLE, GROUP, SHORT = {}, {}, {}, {}
for i, d in enumerate(LESSONS): NUM[d['slug']] = str(i + 1); TITLE[d['slug']] = STEPS[d['slug']][0]
for i, (g, items) in enumerate((g, items) for g, items in GROUPS):
    for s, t, short in items: TITLE[s] = t; GROUP[s] = g; SHORT[s] = short
for i, d in enumerate(TOOLS): NUM[d['slug']] = str(20 + i)
for s in ('20-access', 'starter', 'hero'): TITLE.setdefault(s, BY[s]['title'])
def NB(d): return F(d)[:-len('.qmd')] + '.ipynb'
def F(d):
    s = d['slug']
    if s in STEPS: return STEPS[s][1]
    if s in EXTRA_FILES: return EXTRA_FILES[s]
    return f"{NUM[s]}-{SHORT[s]}.qmd"
esc = html.escape
FMT = HtmlFormatter(nowrap=True)
def pyg(code, lexer):
    h = highlight(code, lexer, FMT)
    def simp(m):
        c = m.group(1); k = 'k' if c[0] == 'k' or c == 'nt' else 's' if c[0] == 's' else 'c' if c[0] == 'c' else 'n' if c[0] == 'm' else ''
        return f'<span class="tk-{k}">{m.group(2)}</span>' if k else m.group(2)
    return re.sub(r'<span class="([a-z0-9]+)">(.*?)</span>', simp, h, flags=re.S)
LEX = lambda cls: cls(stripnl=False, stripall=False, ensurenl=False)
def hl(code, lang):
    if lang == 'qmd': return hl_qmd(code)
    lx = {'r': SLexer, 'js': JavascriptLexer, 'scss': ScssLexer, 'html': HtmlLexer, 'yaml': YamlLexer, 'sh': BashLexer, 'py': PythonLexer}.get(lang)
    return pyg(code, LEX(lx)) if lx else esc(code)
def hl_qmd(text):
    out = []; m = re.match(r'---\n(.*?\n)---\n', text, re.S); body = text
    if m:
        y = m.group(1); blk = KIT if KIT in y else FIX; k = y.find(blk)
        yh = pyg(y, LEX(YamlLexer)) if k < 0 else pyg(y[:k], LEX(YamlLexer)) + '<span class="foldmark"></span><span class="fold">' + pyg(blk, LEX(YamlLexer)) + '</span>' + pyg(y[k + len(blk):], LEX(YamlLexer))
        out.append('<span class="tk-f">---</span>\n' + yh + '<span class="tk-f">---</span>\n'); body = text[m.end():]
    lines = body.split('\n'); i = 0
    while i < len(lines):
        l = lines[i]; fm = re.match(r'^```\{(=?\w+)\}\s*$', l)
        if fm:
            j = i + 1
            while j < len(lines) and lines[j].strip() != '```': j += 1
            code = '\n'.join(lines[i + 1:j]) + '\n'; lx = {'r': SLexer, 'ojs': JavascriptLexer}.get(fm.group(1))
            out.append(f'<span class="tk-f">{esc(l)}</span>\n' + (pyg(code, LEX(lx)) if lx else esc(code)) + '<span class="tk-f">```</span>\n'); i = j + 1; continue
        out.append((f'<span class="tk-h">{esc(l)}</span>' if l.startswith('#') else f'<span class="tk-k">{esc(l)}</span>' if l.startswith(':::') else esc(l)) + '\n'); i += 1
    return ''.join(out)[:-1] if text.endswith('\n') or True else ''.join(out)

_id = [0]; SEEN = {}
def codecard(code, lang, filename, download=None, label=None, open_=False):
    _id[0] += 1; cid = f'code-{_id[0]}'; code = code.rstrip('\n') + '\n'
    label = label or filename; SEEN[label] = SEEN.get(label, 0) + 1
    if SEEN[label] > 1: label = f'{label}, example {SEEN[label]}'
    fold = lang == 'qmd' and (KIT in code or FIX in code)
    tog = f'<button type="button" class="btn line small" data-fold aria-expanded="{"true" if open_ else "false"}">{"Hide setup lines" if open_ else "Show setup lines"}</button>' if fold else ''
    dl = f'<a class="btn line small" href="{download}" download="{esc(filename)}">Download</a>' if download else ''
    return f'''<div class="card codecard{" open" if open_ and fold else ""}" role="group" aria-label="{esc(label or filename)}">
<div class="cardhead"><span class="file">{esc(filename)}</span>{tog}<button type="button" class="btn line small" data-copy="{cid}">Copy</button>{dl}</div>
<pre class="code" tabindex="0" role="region" aria-label="Code: {esc(label or filename)}"><code id="{cid}">{hl(code, lang).rstrip(chr(10))}
</code></pre></div>'''

def preview(d):
    url = f"decks/{d['slug']}.html#/{d['poster']}"
    return f"""<div class="card preview" role="group" aria-label="Live slides">
<div class="stage"><img src="assets/posters/{d['slug']}.webp" width="1200" height="800" alt="Picture of the slide this code makes: {esc(d['deck_title'])}.">
<button type="button" class="btn fill run" data-run="{url}" data-title="Live slides: {esc(d['deck_title'])}">Run it live</button></div>
<div class="cardfoot"><span>Click the slide, then use the arrow keys.</span><span class="grow"></span>
<button type="button" class="btn line small" data-full="{url}" data-title="Live slides: {esc(d['deck_title'])}">Full screen</button>
<a class="btn line small" href="{url}" target="_blank" rel="noopener">Open in a new tab</a></div></div>"""

START = [('index.html', 'Overview'), ('setup.html', 'Set up your computer'), ('colab.html', 'Use the slides in Google Colab'), ('other-ways.html', 'Other ways to make slides')]
BEFORE = [('map.html', 'Which slide for which course'), ('accessibility.html', 'Accessibility'), ('share.html', 'Present and share')]
def li(h, t, n, current): return f'<li><a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{f"<span class=\"n\">{n}</span>" if n else ""}<span>{esc(t)}</span></a></li>'
def nav(current):
    s = '<h2>Start</h2><ol>' + ''.join(li(h, t, '', current) for h, t in START) + '</ol>'
    s += '<h2>Make slides</h2><ol>' + ''.join(li(d['slug'] + '.html', TITLE[d['slug']], NUM[d['slug']], current) for d in LESSONS[:7]) + '</ol>'
    s += '<h2>Make them interactive</h2><ol>' + ''.join(li(d['slug'] + '.html', TITLE[d['slug']], NUM[d['slug']], current) for d in LESSONS[7:]) + '</ol>'
    s += '<h2>Ready-made slides</h2><ol>' + li('recipes.html', 'All ready-made slides', '', current) + '</ol>'
    for g, items in GROUPS:
        here = any(sl + '.html' == current for sl, _, _ in items)
        a, b = NUM[items[0][0]], NUM[items[-1][0]]
        s += f'<details{" open" if here else ""}><summary>{esc(g)} <span class="range">{a}–{b}</span></summary><ol>' + ''.join(li(sl + '.html', TITLE[sl], NUM[sl], current) for sl, _, _ in items) + '</ol></details>'
    s += '<h2>Before class</h2><ol>' + ''.join(li(h, t, '', current) for h, t in BEFORE) + '</ol>'
    return s
ORDER = START + [(d['slug'] + '.html', TITLE[d['slug']]) for d in LESSONS] + [('recipes.html', 'Ready-made slides')] + BEFORE
TSEQ = [(d['slug'] + '.html', f"{NUM[d['slug']]}. {TITLE[d['slug']]}") for d in TOOLS]
def pager(current, seq=None):
    seq = seq or ORDER; i = [h for h, _ in seq].index(current); s = '<nav class="pager" aria-label="Previous and next page">'
    if i > 0: s += f'<a class="prev" href="{seq[i - 1][0]}"><small>Previous</small><b>{esc(seq[i - 1][1])}</b></a>'
    if i < len(seq) - 1: s += f'<a class="next" href="{seq[i + 1][0]}"><small>Next</small><b>{esc(seq[i + 1][1])}</b></a>'
    return s + '</nav>'

def page(path, title, desc, body, current=None):
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | Interactive slides for statistics</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#ffffff">
<meta property="og:title" content="{esc(title)} | Interactive slides for statistics">
<meta property="og:description" content="{esc(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css?family=Google+Sans+Text:400,500,700|Google+Sans:400,500,700&amp;display=swap" rel="stylesheet">
<link href="https://fonts.googleapis.com/css2?family=Google+Sans+Code:wght@400;500&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/book.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
<a class="who" href="https://www.yatawara.com/">Anjana Yatawara</a><span class="bar" aria-hidden="true"></span>
<a class="book" href="index.html">Interactive slides for statistics</a><span class="grow"></span>
<button type="button" class="menu" aria-expanded="false" aria-controls="contents">Contents</button>
</header>
<div class="shell">
<nav class="side" id="contents" aria-label="Contents">{nav(current or path)}</nav>
<main id="main">
{body}
</main>
</div>
<footer>
<p>Made by <a href="https://www.yatawara.com/">Anjana Yatawara</a>, California State University, Bakersfield.</p>
<p>{FOOT}</p>
</footer>
<div id="live" class="sr" aria-live="polite"></div>
<script src="assets/book.js"></script>
</body>
</html>
"""
    (OUT / path).write_text(doc); SEEN.clear()
FOOT = 'Every example was rendered with Quarto 1.11.9 and with Quarto 1.10.19, the version inside RStudio 2026.11, and tested in Chrome. The numbers the slides show were checked against R 4.6.2.'

def new_list(d):
    if not d.get('new'): return ''
    return '<h2>New in this step</h2><dl class="new">' + ''.join(f'<dt><code>{esc(c)}</code></dt><dd>{t}</dd>' for c, t in d['new']) + '</dl>'
def extras(d):
    s = ''
    if d.get('table'):
        s += '<h2>The R you know, in the browser</h2><div class="scroll"><table class="t"><thead><tr><th scope="col">In R</th><th scope="col">In an ojs chunk</th></tr></thead><tbody>' + ''.join(f'<tr><td><code>{esc(a)}</code></td><td><code>{esc(b)}</code></td></tr>' for a, b in d['table']) + '</tbody></table></div>'
    if d.get('note'): s += f'<p class="note">{d["note"]}</p>'
    return s
def cards(d):
    s = codecard(d['qmd'], 'qmd', F(d), f"files/{F(d)}", open_=d['slug'] == '08-slider')
    for name, text in d['files'].items(): s += codecard(text, 'scss', name, f'files/{name}')
    return s
PATTERNS = [('Inputs.range', '08-slider'), ('Plot.areaY', '10-area'), ('Inputs.radio', '11-choose'), ('Inputs.select', '11-choose'), ('Inputs.button("', '12-draw'),
            ('reduce: v => v + 1', '13-build'), ('randomLcg', '13-build'), ('{.columns}', '15-link'), ('Plot.text', '18-steps')]
README_STARTER = """My first interactive slides
===========================

1. Unzip this folder somewhere you keep your work, such as Documents.
2. Double-click my-slides.Rproj. RStudio opens the project.
   (No RStudio yet? See https://www.yatawara.com/coursebooks/interactive-slides/setup.html)
3. In the Files tab at bottom right, click my-first-slides.qmd.
4. Click Render, above the file. The slides appear in RStudio.
   Click the slides, then use the arrow keys.
5. To present, click Present in the Presentation tab. Press F for full screen.

Good to know
- Keep an internet connection: the slider loads small libraries from the web.
- Double-clicking the .html file does not run the slider. Use Render or Present,
  or put the slides on a website.
- clean.scss is the theme: colors and fonts. Leave it next to the .qmd file.
- More examples: https://www.yatawara.com/coursebooks/interactive-slides/
"""
README_ALL = """Every example from "Interactive slides for statistics"
https://www.yatawara.com/coursebooks/interactive-slides/

Files 01 to 19 are the steps. Files 20 to 85 are the ready-made slides.
Open one in RStudio and click Render. Keep clean.scss next to 07-colors-and-fonts.qmd.
Slides with sliders need an internet connection and must be opened with
Render or Present in RStudio, or from a website.
"""
RPROJ = """Version: 1.0

RestoreWorkspace: Default
SaveWorkspace: Default
AlwaysSaveHistory: Default

EnableCodeIndexing: Yes
UseSpacesForTab: Yes
NumSpacesForTab: 2
Encoding: UTF-8

RnwWeave: Sweave
LaTeX: pdfLaTeX
"""

def build():
    if OUT.exists(): shutil.rmtree(OUT)
    (OUT / 'assets/posters').mkdir(parents=True); (OUT / 'files').mkdir(); (OUT / 'decks').mkdir(); (OUT / 'colab').mkdir()
    shutil.copy('web/book.css', OUT / 'assets'); shutil.copy('web/book.js', OUT / 'assets')
    shutil.copytree('web/setup', OUT / 'assets/setup'); shutil.copy('web/files/one-file-slides.html', OUT / 'files')
    clean = BY['07-look']['files']['clean.scss']
    for d in D:
        shutil.copy(f"posters/{d['slug']}.webp", OUT / 'assets/posters')
        if d['slug'] != 'hero': (OUT / 'files' / F(d)).write_text(d['qmd'])
        for name, text in d['files'].items(): (OUT / 'files' / name).write_text(text)
    src = pathlib.Path('decks/_site')
    for f in src.iterdir():
        if f.name in ('index.html', 'search.json', 'sitemap.xml', 'robots.txt'): continue
        (shutil.copytree if f.is_dir() else shutil.copy)(f, OUT / 'decks' / f.name)
    for zname in ('starter-project.zip', 'starter.zip'):
        with zipfile.ZipFile(OUT / 'files' / zname, 'w', zipfile.ZIP_DEFLATED) as z:
            z.writestr('my-slides/my-slides.Rproj', RPROJ); z.writestr('my-slides/my-first-slides.qmd', BY['starter']['qmd'])
            z.writestr('my-slides/clean.scss', clean); z.writestr('my-slides/README.txt', README_STARTER)
    with zipfile.ZipFile(OUT / 'files/all-examples.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        for d in LESSONS + TOOLS: z.writestr('interactive-slides-examples/' + F(d), d['qmd'])
        z.writestr('interactive-slides-examples/clean.scss', clean); z.writestr('interactive-slides-examples/README.txt', README_ALL)
    # a Google Colab notebook for each ready-made slide
    with zipfile.ZipFile(OUT / 'files/colab-notebooks.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        for d in TOOLS:
            text = colab.dumps(colab.notebook(d, NUM[d['slug']], TITLE[d['slug']], F(d), NB(d), len(TOOLS)))
            (OUT / 'colab' / NB(d)).write_text(text); z.writestr('colab-notebooks/' + NB(d), text)
        z.writestr('colab-notebooks/README.txt', colab.ZIP_README.format(first=NUM[TOOLS[0]['slug']], last=NUM[TOOLS[-1]['slug']]))

    # the steps
    for i, d in enumerate(LESSONS):
        body = f"""<p class="where">Step {i + 1} of {len(LESSONS)}</p>
<h1>{esc(TITLE[d['slug']])}</h1>
<p class="lead">{d['say']}</p>
{preview(d)}
<div class="codes">{cards(d)}</div>
{new_list(d)}{extras(d)}
{pager(d['slug'] + '.html')}"""
        page(d['slug'] + '.html', TITLE[d['slug']], re.sub('<[^>]+>', '', d['say']), body)

    # ready-made slides
    def tile(d): return f"""<li class="tile" data-text="{esc((TITLE[d['slug']] + ' ' + d['say'] + ' ' + GROUP[d['slug']]).lower())}"><a href="{d['slug']}.html"><img src="assets/posters/{d['slug']}.webp" width="1200" height="800" alt="" loading="lazy"><div class="tx"><b><span class="num">{NUM[d['slug']]}</span> {esc(TITLE[d['slug']])}</b><span>{esc(d['say'])}</span></div></a></li>"""
    for d in TOOLS:
        used = []; [used.append(s) for key, s in PATTERNS if key in d['qmd'] and s not in used]
        built = '<p class="built"><span>Built with</span>' + ''.join(f'<a href="{s}.html">{NUM[s]}. {esc(TITLE[s])}</a>' for s in used) + '</p>' if used else ''
        body = f"""<p class="where"><a href="recipes.html">Ready-made slide {NUM[d['slug']]}</a> in {esc(GROUP[d['slug']])}</p>
<h1>{esc(TITLE[d['slug']])}</h1>
<p class="lead">{esc(d['say'])}</p>
{preview(d)}
<div class="codes">{cards(d)}{colab.card(NB(d), esc)}</div>
{built}
{pager(d['slug'] + '.html', TSEQ)}"""
        page(d['slug'] + '.html', TITLE[d['slug']], d['say'], body)
    def gid(g): return re.sub(r'[^a-z]+', '-', g.lower()).strip('-')
    sections = ''.join(f'<section class="group" id="{gid(g)}"><h2>{esc(g)}</h2><ul class="grid">' + ''.join(tile(BY[s]) for s, _, _ in items) + '</ul></section>' for g, items in GROUPS)
    body = f"""<p class="where">Ready-made slides</p>
<h1>Ready-made slides</h1>
<p class="lead">{len(TOOLS)} interactive slides for statistics courses, numbered {NUM[TOOLS[0]['slug']]} to {NUM[TOOLS[-1]['slug']]}. Each one is a single file: copy it, render it, change the numbers.</p>
<div class="finder"><label for="find">Find a slide</label><input id="find" type="search" placeholder="Try: t test, regression, Bayes" autocomplete="off"><a class="btn line" href="files/all-examples.zip" download>Download all examples (.zip)</a><a class="btn line" href="files/colab-notebooks.zip" download>Colab notebooks (.zip)</a></div>
<p class="jump">{' '.join(f'<a href="#{gid(g)}">{esc(g)}</a>' for g, _ in GROUPS)}</p>
{sections}
<p class="empty" hidden>No slide matches. Try a shorter word.</p>
{pager('recipes.html')}"""
    page('recipes.html', 'Ready-made slides', f'{len(TOOLS)} ready-to-copy interactive slides for statistics courses.', body)

    # home
    def toc(ds): return '<ol>' + ''.join(f'<li><a href="{d["slug"]}.html"><span class="n">{NUM[d["slug"]]}</span><span>{esc(TITLE[d["slug"]])}</span></a></li>' for d in ds) + '</ol>'
    picks = [BY[s] for s in ('r-normal-calc', 'r-confidence-intervals', 'r-one-sample-t', 'r-bands', 'r-permutation', 'r-coin-flips')]
    body = f"""<div class="hero">
<div><h1>Interactive slides for statistics</h1>
<p class="lead">Slides with sliders, simulations and live formulas, written in the R and Markdown you already use. Start with a title slide. Add one piece at a time.</p>
<div class="actions"><a class="btn fill" href="setup.html">Start here</a><a class="btn line" href="recipes.html">See the ready-made slides</a></div></div>
<section class="card" aria-label="A live slide"><div class="stage"><iframe src="decks/hero.html" title="A live slide. Move the slider to shade an area under the normal curve." loading="lazy"></iframe></div>
<div class="cardfoot"><span>This is a slide. Move the slider.</span><a href="10-area.html">See how it is made</a></div></section>
</div>
<ul class="facts">
<li><b>Tools you already know</b>Quarto, R and LaTeX math, all in RStudio. A slider is one more line.</li>
<li><b>Runs in a browser</b>No server and no Shiny. Put the slides on a website and students open them on a phone.</li>
<li><b>Built with accessibility in mind</b>Every example passes automated WCAG 2.1 AA checks and works with a keyboard. <a href="accessibility.html">How to check yours</a></li>
</ul>
<h2>The steps</h2>
<div class="toc"><div><h3>Make slides</h3><p>Plain Quarto. No interaction yet.</p>{toc(LESSONS[:7])}</div><div><h3>Make them interactive</h3><p>One idea at a time, from a slider to a simulation.</p>{toc(LESSONS[7:])}</div></div>
<h2>Ready-made slides</h2>
<p class="lead">{len(TOOLS)} finished slides, from describing data to Markov chains. Every number they show was checked against R. Each one also comes as a <a href="colab.html">Google Colab notebook</a>.</p>
<ul class="grid">{''.join(tile(d) for d in picks)}</ul>
<p style="margin-top:1.5rem"><a class="btn line" href="recipes.html">All {len(TOOLS)} ready-made slides</a></p>
<h2>Before class</h2>
<div class="toc"><div><ol><li><a href="map.html"><span>Which slide for which course</span></a></li><li><a href="accessibility.html"><span>Accessibility</span></a></li><li><a href="other-ways.html"><span>Other ways to make slides</span></a></li></ol></div><div><ol><li><a href="share.html"><span>Present and share</span></a></li><li><a href="colab.html"><span>Use the slides in Google Colab</span></a></li><li><a href="files/starter-project.zip" download><span>Download the starter project</span></a></li><li><a href="files/all-examples.zip" download><span>Download all examples</span></a></li></ol></div></div>
{pager('index.html')}"""
    page('index.html', 'Overview', 'A short, copyable guide to interactive HTML slides for statistics, made with Quarto and RStudio.', body)

    # prose pages
    for path, title, desc, maker in (('setup.html', 'Set up your computer', 'Install R and RStudio, make a project and render your first slides, step by step with pictures.', SETUP),
                                     ('other-ways.html', 'Other ways to make slides', 'More than twenty other ways to make interactive slides, from one HTML file to Python, Shiny and PowerPoint.', OTHER),
                                     ('accessibility.html', 'Accessibility', 'The ADA Title II rule, WCAG 2.1 AA, and the habits that make interactive slides accessible.', ACCESS),
                                     ('share.html', 'Present and share', 'Present from RStudio, keys, the web, Canvas and printing.', SHARE)):
        page(path, title, desc, maker(codecard, preview, BY, esc, F) + pager(path))
    ported = [(s, f"{NUM[s]}. {TITLE[s]}") for s in colab.PORTS]
    page('colab.html', 'Use the slides in Google Colab', 'Every ready-made slide as a Google Colab notebook: show a slide in a cell, edit three slides in plain JavaScript, rebuild one in Python, and present.',
         colab.PAGE(codecard, esc, BY['r-normal-calc'], len(TOOLS), ported) + pager('colab.html'))
    page('map.html', 'Which slide for which course', 'Find the interactive slides for each statistics course and topic.', MAP(codecard, preview, BY, esc, F, NUM, TITLE) + pager('map.html'))
    n = len(list(OUT.glob('*.html'))); size = sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file()) / 1e6
    print(f'{n} pages, {len(list((OUT / "decks").glob("*.html")))} decks, {len(list((OUT / "colab").glob("*.ipynb")))} notebooks, {size:.1f} MB')
build()

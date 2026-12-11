"""Build the book: site/ is a plain folder of static files that can sit in any folder of a website."""
import sys, pathlib, shutil, html, re, zipfile
sys.path.insert(0, 'src')
from decks_all import D
from decks_a import KIT
from pages import SETUP, ACCESS, SHARE, MAP
from pygments import highlight
from pygments.lexers import YamlLexer, JavascriptLexer, SLexer, ScssLexer, HtmlLexer, BashLexer
from pygments.formatters import HtmlFormatter

OUT = pathlib.Path('site'); BY = {d['slug']: d for d in D}
LESSONS = [d for d in D if d['kind'] == 'lesson']; RECIPES = [d for d in D if d['kind'] == 'recipe']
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
    lx = {'r': SLexer, 'js': JavascriptLexer, 'scss': ScssLexer, 'html': HtmlLexer, 'yaml': YamlLexer, 'sh': BashLexer}.get(lang)
    return pyg(code, LEX(lx)) if lx else esc(code)
def hl_qmd(text):
    out = []; m = re.match(r'---\n(.*?\n)---\n', text, re.S); body = text
    if m:
        y = m.group(1); k = y.find(KIT)
        yh = pyg(y, LEX(YamlLexer)) if k < 0 else pyg(y[:k], LEX(YamlLexer)) + '<span class="foldmark"></span><span class="fold">' + pyg(KIT, LEX(YamlLexer)) + '</span>' + pyg(y[k + len(KIT):], LEX(YamlLexer))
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

_id = [0]
def codecard(code, lang, filename, download=None, label=None, open_=False):
    _id[0] += 1; cid = f'code-{_id[0]}'; code = code.rstrip('\n') + '\n'
    fold = lang == 'qmd' and KIT in code
    tog = f'<button type="button" class="btn line small" data-fold aria-expanded="{"true" if open_ else "false"}">{"Hide setup lines" if open_ else "Show setup lines"}</button>' if fold else ''
    dl = f'<a class="btn line small" href="{download}" download="{esc(filename)}">Download</a>' if download else ''
    return f'''<section class="card codecard{" open" if open_ and fold else ""}" aria-label="{esc(label or filename)}">
<div class="cardhead"><span class="file">{esc(filename)}</span>{tog}<button type="button" class="btn line small" data-copy="{cid}">Copy</button>{dl}</div>
<pre class="code" tabindex="0" role="region" aria-label="Code: {esc(label or filename)}"><code id="{cid}">{hl(code, lang).rstrip(chr(10))}
</code></pre></section>'''

def preview(d):
    return f'''<section class="card" aria-label="Result">
<div class="stage"><img src="assets/posters/{d['slug']}.webp" width="1200" height="800" alt="Picture of the slides this code makes: {esc(d['deck_title'])}.">
<button type="button" class="btn fill run" data-run="decks/{d['slug']}.html#/{d['poster']}" data-title="Live slides: {esc(d['deck_title'])}">Run it live</button></div>
<div class="cardfoot"><span>Click a slide, then use the arrow keys.</span><a href="decks/{d['slug']}.html" target="_blank" rel="noopener">Open in a new tab</a></div></section>'''

NAV = [('Start', [('index.html', 'Overview', ''), ('setup.html', 'Set up', '')]),
       ('Slides', [(f"{d['slug']}.html", d['title'], str(i + 1)) for i, d in enumerate(LESSONS[:7])]),
       ('Interaction', [(f"{d['slug']}.html", d['title'], str(i + 8)) for i, d in enumerate(LESSONS[7:])]),
       ('For statistics', [('recipes.html', 'Recipes', ''), ('map.html', 'What each course needs', '')]),
       ('Before class', [('accessibility.html', 'Accessibility', ''), ('share.html', 'Present and share', '')])]
ORDER = [(h, t) for _, items in NAV for h, t, _ in items]

def nav(current):
    s = ''
    for head, items in NAV:
        s += f'<h2>{head}</h2><ol>' + ''.join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{f"<span class=\"n\">{n}</span>" if n else ""}<span>{esc(t)}</span></a></li>' for h, t, n in items) + '</ol>'
    return s
def pager(current, seq=None):
    seq = seq or ORDER; i = [h for h, _ in seq].index(current); s = '<nav class="pager" aria-label="Previous and next page">'
    if i > 0: s += f'<a class="prev" href="{seq[i - 1][0]}"><small>Previous</small><b>{esc(seq[i - 1][1])}</b></a>'
    if i < len(seq) - 1: s += f'<a class="next" href="{seq[i + 1][0]}"><small>Next</small><b>{esc(seq[i + 1][1])}</b></a>'
    return s + '</nav>'

def page(path, title, desc, body, current=None):
    doc = f'''<!doctype html>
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
<p>Every example on this site was rendered with Quarto 1.11 and R 4.3, opened in a browser, and tested.</p>
</footer>
<div id="live" class="sr" aria-live="polite"></div>
<script src="assets/book.js"></script>
</body>
</html>
'''
    (OUT / path).write_text(doc)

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
    s = codecard(d['qmd'], 'qmd', 'slides.qmd', f"files/{d['slug']}.qmd", open_=d['slug'] == '08-slider')
    for name, text in d['files'].items(): s += codecard(text, 'scss', name, f'files/{name}')
    return s
PATTERNS = [('Inputs.range', '08-slider', 'Slider'), ('Plot.areaY', '10-area', 'Shaded area'), ('Inputs.radio', '11-choose', 'Choices'), ('Inputs.select', '11-choose', 'Choices'), ('Inputs.button("', '12-draw', 'Button'),
            ('Inputs.button(\n', '13-build', 'Counter'), ('randomLcg', '13-build', 'Seeded simulation'), ('Inputs.toggle', '14-play', 'Switch'), ('{.columns}', '15-link', 'Two views'), ('Plot.text', '18-steps', 'Labels')]

def build():
    if OUT.exists(): shutil.rmtree(OUT)
    (OUT / 'assets/posters').mkdir(parents=True); (OUT / 'files').mkdir(); (OUT / 'decks').mkdir()
    shutil.copy('web/book.css', OUT / 'assets'); shutil.copy('web/book.js', OUT / 'assets')
    for d in D:
        shutil.copy(f"posters/{d['slug']}.webp", OUT / 'assets/posters'); (OUT / 'files' / f"{d['slug']}.qmd").write_text(d['qmd'])
        for name, text in d['files'].items(): (OUT / 'files' / name).write_text(text)
    src = pathlib.Path('decks/_site')
    for f in src.iterdir():
        if f.name in ('index.html', 'search.json', 'sitemap.xml', 'robots.txt'): continue
        (shutil.copytree if f.is_dir() else shutil.copy)(f, OUT / 'decks' / f.name)
    with zipfile.ZipFile(OUT / 'files/starter.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('starter/slides.qmd', BY['starter']['qmd']); z.writestr('starter/clean.scss', BY['07-look']['files']['clean.scss'])

    # lessons
    for i, d in enumerate(LESSONS):
        body = f'''<p class="where">Step {i + 1} of {len(LESSONS)}</p>
<h1>{esc(d['title'])}</h1>
<p class="lead">{d['say']}</p>
<div class="pair"><div class="codecol">{cards(d)}</div><div class="previewcol"><div class="sticky">{preview(d)}</div></div></div>
{new_list(d)}{extras(d)}
{pager(d['slug'] + '.html')}'''
        page(d['slug'] + '.html', d['title'], re.sub('<[^>]+>', '', d['say']), body)

    # recipes
    rseq = [(f"{d['slug']}.html", d['title']) for d in RECIPES]
    def tile(d): return f'''<li class="tile" data-level="{d['level']}"><a href="{d['slug']}.html"><img src="assets/posters/{d['slug']}.webp" width="1200" height="800" alt="" loading="lazy"><div class="tx"><b>{esc(d['title'])}</b><span>{esc(d['say'])}</span><span class="lv">{d['level']}</span></div></a></li>'''
    for d in RECIPES:
        used = []; [used.append((s, t)) for key, s, t in PATTERNS if key in d['qmd'] and (s, t) not in used]
        built = '<p class="built"><span>Built from</span>' + ''.join(f'<a href="{s}.html">{t}</a>' for s, t in used) + '</p>'
        body = f'''<p class="where"><a href="recipes.html">Recipes</a>, {d['level'].lower() if d['level'] != 'Intro' else 'introductory'} courses</p>
<h1>{esc(d['title'])}</h1>
<p class="lead">{esc(d['say'])}</p>
{built}
<div class="pair"><div class="codecol">{cards(d)}</div><div class="previewcol"><div class="sticky">{preview(d)}</div></div></div>
{pager(d['slug'] + '.html', rseq)}'''
        page(d['slug'] + '.html', d['title'], d['say'], body, current='recipes.html')
    levels = [('All', 'All'), ('Intro', 'Introductory'), ('Models', 'Models'), ('Theory', 'Probability and theory')]
    body = f'''<p class="where">For statistics</p>
<h1>Recipes</h1>
<p class="lead">{len(RECIPES)} finished slides. Copy one, render it, and change the numbers to fit your class.</p>
<div class="filters" role="group" aria-label="Show recipes for">{''.join(f'<button type="button" class="chip" data-filter="{k}" aria-pressed="{"true" if k == "All" else "false"}">{t}</button>' for k, t in levels)}</div>
<ul class="grid">{''.join(tile(d) for d in RECIPES)}</ul>
{pager('recipes.html')}'''
    page('recipes.html', 'Recipes', f'{len(RECIPES)} ready-to-copy interactive slides for statistics courses.', body)

    # home
    def toc(ds, start): return '<ol>' + ''.join(f'<li><a href="{d["slug"]}.html"><span class="n">{start + i}</span><span>{esc(d["title"])}</span></a></li>' for i, d in enumerate(ds)) + '</ol>'
    picks = [BY[s] for s in ('r-confidence-intervals', 'r-p-value', 'r-bayes', 'r-logistic', 'r-likelihood', 'r-metropolis')]
    body = f'''<div class="hero">
<div><h1>Interactive slides for statistics</h1>
<p class="lead">Slides with sliders, simulations and live formulas, written in the R and Markdown you already use. Start with a title slide. Add one piece at a time.</p>
<div class="actions"><a class="btn fill" href="setup.html">Start here</a><a class="btn line" href="recipes.html">See the recipes</a></div></div>
<section class="card" aria-label="A live slide"><div class="stage"><iframe src="decks/hero.html" title="A live slide. Move the slider to shade an area under the normal curve." loading="lazy"></iframe></div>
<div class="cardfoot"><span>This is a slide. Move the slider.</span><a href="10-area.html">See how it is made</a></div></section>
</div>
<ul class="facts">
<li><b>Tools you already know</b>Quarto, R chunks and LaTeX math. A slider is one more line.</li>
<li><b>One file, any browser</b>No server and no Shiny. Students open the same slides on a phone.</li>
<li><b>Accessible by design</b>Built to the WCAG 2.1 AA standard that the new ADA rule sets for public universities. <a href="accessibility.html">How</a></li>
</ul>
<h2>The steps</h2>
<div class="toc"><div><h3>Slides</h3><p>Plain Quarto. No interaction yet.</p>{toc(LESSONS[:7], 1)}</div><div><h3>Interaction</h3><p>One pattern at a time, from a slider to a simulation.</p>{toc(LESSONS[7:], 8)}</div></div>
<h2>Recipes for statistics</h2>
<p class="lead">{len(RECIPES)} finished slides, from histograms to a Metropolis sampler.</p>
<ul class="grid">{''.join(tile(d) for d in picks)}</ul>
<p style="margin-top:1.5rem"><a class="btn line" href="recipes.html">All {len(RECIPES)} recipes</a></p>
<h2>Before class</h2>
<div class="toc"><div><ol><li><a href="map.html"><span>What each course needs</span></a></li><li><a href="accessibility.html"><span>Accessibility</span></a></li></ol></div><div><ol><li><a href="share.html"><span>Present and share</span></a></li><li><a href="files/starter.zip" download><span>Download the starter deck</span></a></li></ol></div></div>
{pager('index.html')}'''
    page('index.html', 'Overview', 'A short, copyable guide to interactive HTML slides for statistics, made with Quarto.', body)

    # prose pages
    for path, title, desc, maker in (('setup.html', 'Set up', 'Install Quarto and render your first slides.', SETUP), ('accessibility.html', 'Accessibility', 'How to make HTML slides that meet WCAG 2.1 AA.', ACCESS), ('share.html', 'Present and share', 'Keys, speaker view, a single file, and putting slides on the web.', SHARE), ('map.html', 'What each course needs', 'Which interaction fits which statistics topic.', MAP)):
        page(path, title, desc, maker(codecard, preview, BY, esc) + pager(path))
    n = len(list(OUT.glob('*.html'))); size = sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file()) / 1e6
    print(f'{n} pages, {len(list((OUT / "decks").glob("*.html")))} decks, {size:.1f} MB')
build()

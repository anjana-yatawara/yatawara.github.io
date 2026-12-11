"""Pages that are not a single example: set up, other ways, accessibility, present and share, and the course map."""
import pathlib
from PIL import Image
from decks_a import FIX
OLDFIX = 'format:\n  revealjs:\n' + FIX.rstrip('\n')

def shot(name, alt, cap, esc):
    w, h = Image.open(f'web/setup/{name}.webp').size
    return f'<figure class="shot"><img src="assets/setup/{name}.webp" width="{w}" height="{h}" alt="{esc(alt)}" loading="lazy"><figcaption>{cap}</figcaption></figure>'

KEY = lambda win, mac: f'<kbd>{win}</kbd> on Windows, <kbd>{mac}</kbd> on a Mac'


def SETUP(codecard, preview, BY, esc, F):
    S = lambda n, a, c: shot(n, a, c, esc)
    return f'''<p class="where">Start</p>
<h1>Set up your computer</h1>
<p class="lead">About 20 minutes, once. You need two free programs, R and RStudio. RStudio already contains Quarto, the program that turns a text file into slides.</p>
<p class="note">Can't install programs on your computer? <a href="other-ways.html#posit-cloud">Posit Cloud</a> runs RStudio in a web browser, and <a href="other-ways.html#one-file">one HTML file</a> needs no install at all.</p>

<ol class="steps">
<li id="install-r"><h2>Install R</h2>
<div class="prose"><ul>
<li>Go to <a href="https://cran.r-project.org/">cran.r-project.org</a>.</li>
<li><b>Windows:</b> click <b>Download R for Windows</b>, then <b>base</b>, then the download link at the top. Open the file and accept every default.</li>
<li><b>Mac:</b> click <b>Download R for macOS</b>. Pick the file for your Mac's chip: <b>arm64</b> for Apple chips (M1 or newer) or <b>x86_64</b> for Intel. The Apple menu, <b>About This Mac</b>, tells you which you have. Open the file and accept every default.</li>
</ul></div></li>

<li id="install-rstudio"><h2>Install RStudio</h2>
<div class="prose"><ul>
<li>Go to <a href="https://posit.co/download/rstudio-desktop/">posit.co/download/rstudio-desktop</a> and download RStudio Desktop. It is free.</li>
<li><b>Windows:</b> open the file and accept every default. <b>Mac:</b> open the file and drag RStudio into Applications.</li>
<li>From now on, open <b>RStudio</b>, not R. RStudio uses R for you.</li>
</ul></div>
{S('s00-panes', 'RStudio with four panes: a file open at top left, the Console at bottom left, Environment at top right, and Files, Viewer and Presentation tabs at bottom right.', 'RStudio has four panes. Your file is at top left, the Console at bottom left, and the slides appear in the Presentation tab at bottom right.')}</li>

<li id="check-quarto"><h2>Check that Quarto is there</h2>
<div class="prose"><p>In RStudio, open the <b>Help</b> menu and choose <b>About RStudio</b>. The version list ends with Quarto. On a Mac, the menus sit in the bar at the top of the screen.</p></div>
{S('s01-about', 'The About RStudio window. The last part of the version line reads Quarto 1.10.19, outlined in orange.', 'RStudio 2026.11.1 comes with Quarto 1.10.19. Every example in this book was tested with it and with Quarto 1.11.9.')}
<div class="prose"><p>No Quarto in the list? Update RStudio, or install Quarto from <a href="https://quarto.org/docs/get-started/">quarto.org</a>.</p></div></li>

<li id="packages"><h2>Install two R packages</h2>
<div class="prose"><p>Only needed for slides that run R code. Click in the <b>Console</b>, paste this line, and press <kbd>Enter</kbd>. A few steps of this book use one more package; that step says which.</p></div>
<div class="one">{codecard('install.packages(c("knitr", "rmarkdown"))', 'r', 'R console')}</div>
{S('s02-console', 'The RStudio Console with the line install.packages(c("knitr", "rmarkdown")) typed at the prompt, outlined in orange.', 'Type or paste the line after the <code>&gt;</code> sign and press Enter.')}</li>

<li id="project"><h2>Make a folder for your slides</h2>
<div class="prose"><p>An RStudio project is a folder that RStudio remembers. Make it once and keep every deck in it.</p><ol>
<li><b>File</b>, then <b>New Project…</b></li>
<li><b>New Directory</b>, then <b>Quarto Project</b>.</li>
<li>Type a folder name, such as <code>my-slides</code>. <b>Browse…</b> chooses where it goes, such as Documents.</li>
<li>Leave <b>Use visual markdown editor</b> unticked. Click <b>Create Project</b>.</li>
</ol></div>
<div class="shots">
{S('s03-file-menu', 'The File menu open, with New Project outlined in orange.', 'File, New Project…')}
{S('s04-new-directory', 'The New Project Wizard with New Directory outlined.', 'New Directory')}
{S('s05-quarto-project', 'The list of project types with Quarto Project outlined.', 'Quarto Project')}
{S('s06-project-form', 'The Create Quarto Project form: 1, the directory name my-slides; 2, Use visual markdown editor, unticked; 3, the Create Project button.', '1 folder name, 2 visual editor unticked, 3 Create Project')}
</div></li>

<li id="new-file"><h2>Make a slide file</h2>
<div class="prose"><ol>
<li><b>File</b>, then <b>New File</b>, then <b>Quarto Presentation…</b></li>
<li>Type a title. Keep <b>Reveal JS</b>.</li>
<li>Untick <b>Use visual markdown editor</b>. It starts ticked, and the visual editor can change code you paste.</li>
<li>Click <b>Create Empty Document</b>. You get a file with only a header.</li>
</ol></div>
<div class="shots">
{S('s07-new-file', 'The File menu with 1, New File, and 2, Quarto Presentation, outlined.', 'File, New File, Quarto Presentation…')}
{S('s08-new-presentation', 'The New Quarto Document window: 1, the title box; 2, Reveal JS selected; 3, Use visual markdown editor unticked; 4, the Create Empty Document button.', '1 title, 2 Reveal JS, 3 visual editor unticked, 4 Create Empty Document')}
</div>
{S('s09-empty-document', 'A new file in RStudio with three header lines: title, format revealjs, and the dashes around them. The Source button is selected above the file.', 'The new file. <b>Source</b>, above the file, is selected. If you see <b>Visual</b> selected instead, click <b>Source</b>.')}</li>

<li id="paste"><h2>Paste code from this book</h2>
<div class="prose"><ol>
<li>On any page of this book, press <b>Copy</b> on the code.</li>
<li>Click in the RStudio file. Select everything ({KEY('Ctrl+A', 'Cmd+A')}) and paste ({KEY('Ctrl+V', 'Cmd+V')}).</li>
<li>Save ({KEY('Ctrl+S', 'Cmd+S')}). Give the file a name ending in <code>.qmd</code>, such as <code>my-first-slides.qmd</code>.</li>
</ol><p>Or press <b>Download</b> instead of Copy, move the file into your project folder, and open it from the <b>Files</b> tab.</p></div>
<div class="shots">
{S('s10-pasted', 'The file after pasting: the header with title, format and setup lines, followed by the slides.', 'After pasting. The long header lines are the setup lines; leave them in.')}
{S('s11-save', 'The Save File window: 1, the file name my-first-slides.qmd; 2, the Save button.', '1 file name, 2 Save')}
</div></li>

<li id="render"><h2>Render</h2>
<div class="prose"><ol>
<li>Once: click the small gear next to <b>Render</b> and choose <b>Preview in Viewer Pane</b>. This keeps the slides inside RStudio.</li>
<li>Click <b>Render</b> ({KEY('Ctrl+Shift+K', 'Cmd+Shift+K')}). The slides appear in the <b>Presentation</b> tab.</li>
<li>Click the slide, then use the arrow keys. Sliders work here.</li>
</ol></div>
<div class="shots">
{S('s12-gear', 'The gear menu next to Render, with Preview in Viewer Pane outlined.', 'The gear menu: Preview in Viewer Pane')}
{S('s13-render', 'The toolbar above the file with the Render button outlined.', 'Render')}
</div>
{S('s14-viewer', 'RStudio after Render. The Presentation tab at bottom right shows the title slide, and the Present button above it is outlined.', 'The slides appear in the Presentation tab. <b>Present</b> is outlined.')}
{S('s15-slider', 'The Presentation tab showing a slide titled One slider. A slider for the sample size is set to 25, and the sentence below reads: with sigma 10 and n 25, the standard error is 2.00.', 'A working slider inside RStudio.')}</li>

<li id="present"><h2>Present</h2>
<div class="prose"><p>Click <b>Present</b> in the Presentation tab. The slides open in your web browser. Press <kbd>F</kbd> for full screen, <kbd>S</kbd> for speaker notes, and <kbd>Esc</kbd> to leave full screen. <a href="share.html">More on presenting</a>.</p></div></li>

<li id="next-time"><h2>Next time</h2>
<div class="prose"><p>Open RStudio and choose <b>File</b>, then <b>Recent Projects</b> (or <b>Open Project…</b>). Or double-click the <code>.Rproj</code> file in your folder. Then open your <code>.qmd</code> file from the <b>Files</b> tab, edit, save and Render.</p></div>
{S('s16-open-project', 'The File menu with 1, Open Project, and 2, Recent Projects, outlined.', '1 Open Project…, 2 Recent Projects')}</li>
</ol>

<h2 id="starter">Or start from a ready folder</h2>
<div class="prose"><p>The starter project has a project file, a first deck with a slider, and a theme. Unzip it, double-click <code>my-slides.Rproj</code>, open <code>my-first-slides.qmd</code>, and click Render. A README inside lists the same steps.</p></div>
<p><a class="btn fill" href="files/starter-project.zip" download>Download the starter project (.zip)</a></p>

<h2 id="trouble">If something goes wrong</h2>
<div class="scroll"><table class="t"><thead><tr><th scope="col" style="width:38%">What you see</th><th scope="col">What to do</th></tr></thead><tbody>
<tr><td>You double-clicked the <code>.html</code> file and a slide with a slider is blank or shows “This document uses OJS, which requires JavaScript features disabled when running in file://”.</td><td>Browsers block slider code in a file opened straight from your disk. Open the slides with Render or Present in RStudio, or put them on a website (<a href="share.html#web">how</a>). Slides without sliders open either way.</td></tr>
<tr><td>The slides open, but the sliders never appear.</td><td>Connect to the internet. Sliders load small libraries from the web each time the deck opens.</td></tr>
<tr><td>Pasted code looks different, or the file looks like a word processor.</td><td>You are in the Visual editor. Click <b>Source</b> above the file, select everything, and paste again.</td></tr>
<tr><td>“there is no package called ‘knitr’” or ‘rmarkdown’.</td><td>Run the install line from <a href="#packages">step 4</a>.</td></tr>
<tr><td>The slides open in a separate window.</td><td>That is <b>Preview in Window</b>. It works too. To keep slides inside RStudio, choose <b>Preview in Viewer Pane</b> in the gear menu.</td></tr>
<tr><td>Render does nothing, or “quarto not found”.</td><td>Update RStudio, or install Quarto from <a href="https://quarto.org/docs/get-started/">quarto.org</a>, then restart RStudio.</td></tr>
<tr><td>An error names a line of your file.</td><td>Compare that line with the code on this site. A missing comma, bracket or backtick is the usual cause. Copy the whole example again if in doubt.</td></tr>
</tbody></table></div>
<p class="note">Screenshots: RStudio 2026.11.1 with R 4.6.2, taken in the browser edition (RStudio Server). The desktop app has the same menus and buttons.</p>
<h2>Coming from R Markdown?</h2>
<div class="scroll"><table class="t"><thead><tr><th scope="col">R Markdown</th><th scope="col">Quarto</th></tr></thead><tbody>
<tr><td><code>slides.Rmd</code></td><td><code>slides.qmd</code></td></tr>
<tr><td><code>output: revealjs::revealjs_presentation</code></td><td><code>format: revealjs</code></td></tr>
<tr><td><code>```{{r, echo=FALSE}}</code></td><td><code>#| echo: false</code> on the first line of the chunk. The old form still works.</td></tr>
<tr><td>Knit</td><td>Render</td></tr>
</tbody></table></div>
'''


PROMPT = '''Make a Quarto revealjs slide deck (one .qmd file) for my statistics class.
Topic: [for example, the sampling distribution of the mean]
Slides: a title slide, then [list the slides you want].
Interaction: [for example, a slider for n from 4 to 100 that redraws the sampling distribution].

Follow these rules:
- Use ojs chunks with Observable Inputs (Inputs.range, Inputs.radio, Inputs.button) and Observable Plot.
- For distributions use jStat: jstat = require("jstat@1.9.6").
- Give every control a label. Give every plot an ariaLabel that states what it shows.
- Put the key result in a sentence inside ::: {aria-live="polite"} using md`...`.
- Use solid and dashed lines or different symbols, not color alone.
- Keep every slide within 1050 by 700 pixels.
- Use no data files and no packages other than the ones above.
- Under each slide, list the R code that checks the numbers it shows.'''

ONE_FILE = pathlib.Path('web/files/one-file-slides.html').read_text()


def OTHER(codecard, preview, BY, esc, F):
    def opt(id_, name, what, good=None, links=(), extra=''):
        ls = ' '.join(f'<a href="{u}">{t}</a>' for t, u in links)
        return f'''<section class="opt" id="{id_}"><h3>{name}</h3><div class="prose"><p>{what}</p>{f'<p><b>Good for:</b> {good}</p>' if good else ''}{f'<p class="links">{ls}</p>' if ls else ''}</div>{extra}</section>'''
    live = '''---
title: "R in the slides"
format: live-revealjs
engine: knitr
---

{{< include ./_extensions/r-wasm/live/_knitr.qmd >}}

## Try it

```{webr}
x <- rnorm(25, mean = 50, sd = 10)
mean(x)
```'''
    shiny = '''---
title: "A Shiny app on a slide"
format: revealjs
filters:
  - shinylive
---

## Change n

```{shinylive-r}
#| standalone: true
#| viewerHeight: 420
library(shiny)
ui <- fluidPage(sliderInput("n", "Sample size", 5, 200, 30), plotOutput("p"))
server <- function(input, output) {
  output$p <- renderPlot(hist(rnorm(input$n), main = NULL, xlab = "Value"))
}
shinyApp(ui, server)
```'''
    return f'''<p class="where">Start</p>
<h1>Other ways to make interactive slides</h1>
<p class="lead">This book uses Quarto and RStudio. Here are other routes, from no install at all to Python, Shiny and PowerPoint.</p>
<div class="scroll"><table class="t"><thead><tr><th scope="col">If you want…</th><th scope="col">Try</th></tr></thead><tbody>
<tr><td>No installing at all</td><td><a href="#one-file">One HTML file</a>, <a href="#colab">Google Colab</a>, <a href="#posit-cloud">Posit Cloud</a>, <a href="#applets">a ready-made applet</a></td></tr>
<tr><td>Another editor</td><td><a href="#positron">Positron</a>, <a href="#vscode">VS Code</a>, <a href="#jupyter">Jupyter</a></td></tr>
<tr><td>Python or Julia</td><td><a href="#python">Quarto with Python</a>, <a href="#marimo">marimo</a>, <a href="#rise">RISE</a></td></tr>
<tr><td>Students run real R code</td><td><a href="#quarto-live">Quarto Live</a>, <a href="#shinylive">Shinylive</a>, <a href="#shiny">Shiny</a></td></tr>
<tr><td>Only R, no JavaScript</td><td><a href="19-ronly.html">plotly sliders</a>, <a href="#widgets">htmlwidgets</a>, <a href="#xaringan">xaringan</a></td></tr>
<tr><td>Keep PowerPoint or Google Slides</td><td><a href="#powerpoint">Show or link a live slide</a></td></tr>
<tr><td>Help writing the code</td><td><a href="#ai">An AI assistant</a></td></tr>
</tbody></table></div>

<h2>No installing</h2>
{opt('one-file', 'One HTML file', 'Write the slides as one web page that loads reveal.js and Observable Plot from the web. Double-click the file to present. No R and no Quarto. It needs the internet when it opens. We tested this file by opening it straight from disk in Chrome: the slider works with the mouse and with the arrow keys.', 'a single slide or two; sending a file to a colleague', [('reveal.js', 'https://revealjs.com/'), ('Observable Plot', 'https://observablehq.com/plot/')],
 '<div class="one">' + codecard(ONE_FILE, 'html', 'one-file-slides.html', 'files/one-file-slides.html') + '</div>')}
{opt('colab', 'Google Colab', 'Every ready-made slide in this book also comes as a Colab notebook, with the slide already in it. Two lines of Python put any slide in your own notebook, and three slides come as plain JavaScript that you can edit in a cell. Colab can show the notebook as slides.', 'courses taught from notebooks', [('Use the slides in Google Colab', 'colab.html')])}
{opt('posit-cloud', 'Posit Cloud', 'RStudio in a web browser, with Quarto included. Make a free account, start a project, and follow the <a href="setup.html#project">set-up steps</a> from step 5. The free plan limits how many hours you can use each month. Download your files from the <b>Files</b> tab: tick them, then <b>More</b>, <b>Export…</b>', 'campus computers where you cannot install software', [('posit.cloud', 'https://posit.cloud/')])}
{opt('ai', 'Ask an AI assistant', 'Describe the slide you want and let an assistant such as Claude write the first draft. Then render it in RStudio, move every control to its ends, and check each number against R before class. The prompt below asks for the same habits this book uses.', 'a first draft of a new topic', (),
 '<div class="one">' + codecard(PROMPT, 'text', 'Prompt for an AI assistant') + '</div>')}
{opt('applets', 'Use a ready-made applet', 'Link to an existing applet, or place it on a slide with an iframe. GeoGebra and Desmos give you the embed code: <b>Share</b>, then <b>Embed</b>. Check that a third-party tool works with a keyboard and a screen reader before you rely on it.', 'topics an applet already covers well', [('Rossman/Chance applets', 'https://www.rossmanchance.com/applets/'), ('StatKey', 'https://www.lock5stat.com/StatKey/'), ('Art of Stat', 'https://www.artofstat.com/webapps.html'), ('Seeing Theory (archived)', 'https://seeing-theory.brown.edu/'), ('GeoGebra', 'https://www.geogebra.org/'), ('Desmos', 'https://www.desmos.com/calculator')])}

<h2>Same files, other editors</h2>
{opt('positron', 'Positron', 'A newer free editor from Posit, the makers of RStudio. Quarto comes with it. Open a <code>.qmd</code> file and click <b>Preview</b>.', 'people who also write Python', [('positron.posit.co', 'https://positron.posit.co/')])}
{opt('vscode', 'VS Code', 'Install Quarto from quarto.org and the Quarto extension in VS Code. Open a <code>.qmd</code> file and click <b>Preview</b>.', 'people who already use VS Code', [('Quarto in VS Code', 'https://quarto.org/docs/tools/vscode/index.html')])}
{opt('terminal', 'A terminal', 'With Quarto installed, this command opens the slides in a browser and refreshes them each time you save.', None, (),
 '<div class="one">' + codecard('quarto preview slides.qmd', 'sh', 'Terminal') + '</div>')}
{opt('jupyter', 'Jupyter notebooks', 'Quarto renders notebooks too. Each heading becomes a slide.', 'courses taught in Jupyter', [('Quarto with Jupyter', 'https://quarto.org/docs/tools/jupyter-lab.html')],
 '<div class="one">' + codecard('quarto render notebook.ipynb --to revealjs', 'sh', 'Terminal') + '</div>')}

<h2>Other languages</h2>
{opt('python', 'Quarto with Python', 'Every <code>ojs</code> chunk in this book works unchanged in a Python document. To send a data frame from Python to the slides, call <code>ojs_define(data = df)</code> in a Python chunk.', 'Python courses', [('Quarto with Python', 'https://quarto.org/docs/computations/python.html'), ('Data from Python or R', 'https://quarto.org/docs/interactive/ojs/data-sources.html')])}
{opt('julia', 'Quarto with Julia', 'The same, with Julia chunks.', None, [('Quarto with Julia', 'https://quarto.org/docs/computations/julia.html')])}
{opt('marimo', 'marimo', 'Reactive Python notebooks with sliders and buttons. A notebook can be shown as slides.', 'Python courses that want live code', [('marimo slides', 'https://marimo.io/blog/slides')])}
{opt('rise', 'RISE for JupyterLab', 'Turns a running Jupyter notebook into slides, so you can edit and run code mid-talk. Install with <code>pip install jupyterlab_rise</code>.', 'live coding in class', [('jupyterlab-rise', 'https://github.com/jupyterlab-contrib/rise')])}

<h2>Students run real R code</h2>
{opt('quarto-live', 'Quarto Live (webR)', 'Editable R code cells on a slide. The code runs in the student’s browser, so no server is needed. Run <code>quarto add r-wasm/quarto-live</code> in the Terminal of your project, then use this header.', 'practice with real R code during class', [('Quarto Live documentation', 'https://r-wasm.github.io/quarto-live/')],
 '<div class="one">' + codecard(live, 'qmd', 'live-slides.qmd') + '</div>')}
{opt('shinylive', 'Shinylive', 'A Shiny app that runs in the browser, with no server. Run <code>quarto add quarto-ext/shinylive</code> in the Terminal and <code>install.packages("shinylive")</code> in the Console. It works inside a Quarto project, like the one from the set-up steps.', 'reusing a Shiny app you already have', [('Shinylive extension', 'https://github.com/quarto-ext/shinylive'), ('shinylive R package', 'https://posit-dev.github.io/r-shinylive/')],
 '<div class="one">' + codecard(shiny, 'qmd', 'shiny-slides.qmd') + '</div>')}
{opt('shiny', 'Shiny on a server', 'A classic Shiny app runs on a server, such as shinyapps.io, which has a free plan. Put it on a slide with an iframe.', 'apps that need packages or data too large for the browser', [('shinyapps.io', 'https://www.shinyapps.io/')])}

<h2>R only, no JavaScript</h2>
{opt('widgets', 'htmlwidgets', 'Interactive R plots and tables work inside Quarto slides: plotly, leaflet maps, DT tables. <a href="19-ronly.html">Step 19</a> makes a slider this way.', 'R users who want no JavaScript at all', [('htmlwidgets gallery', 'https://www.htmlwidgets.org/')])}
{opt('xaringan', 'xaringan', 'An R Markdown slide format built on remark.js. htmlwidgets work in it; <code>ojs</code> chunks do not.', 'people with existing xaringan decks', [('xaringan on CRAN', 'https://CRAN.R-project.org/package=xaringan')])}

<h2>Other slide tools</h2>
{opt('slidev', 'Slidev', 'Markdown slides with Vue components. Needs Node.js.', 'people who know web development', [('sli.dev', 'https://sli.dev/')])}
{opt('marp', 'Marp', 'Markdown slides that export to HTML, PDF and PowerPoint. Best for slides without sliders.', None, [('marp.app', 'https://marp.app/')])}
{opt('observable', 'Observable', 'The home of Observable Plot and Inputs, the same tools as the <code>ojs</code> chunks here. Build and share notebooks online.', None, [('observablehq.com', 'https://observablehq.com/')])}

<h2>Keep PowerPoint, Keynote or Google Slides</h2>
{opt('powerpoint', 'Show or link a live slide', 'Put your interactive slides on the web (<a href="share.html#web">how</a>). Then add a link or a QR code to your usual slide and switch to the browser when you reach it. PowerPoint can also show a live web page on a slide through an add-in: <b>Insert</b>, <b>Add-ins</b>, then search for a web viewer. Add-ins come from other companies, so check with your campus IT first.', 'keeping the slides you already have')}
'''


def ACCESS(codecard, preview, BY, esc, F):
    d = BY['20-access']
    habits = [
      ('Describe every plot', 'In an R chunk: <code>#| fig-alt: "..."</code>. In an ojs plot: <code>ariaLabel: `...`</code>, with the numbers that matter.', '1.1.1'),
      ('Say the result in words', 'Put the key number in a sentence inside <code>::: {aria-live="polite"}</code>. Screen readers read it out when it changes.', '4.1.3'),
      ('Name every control', 'Give every slider, button and menu a <code>label: "..."</code>. The name on screen is the name a screen reader says.', '1.3.1, 2.5.3, 4.1.2'),
      ('Do not rely on color alone', 'Solid and dashed lines, different symbols, a word next to each line.', '1.4.1'),
      ('Use strong contrast', 'Dark text on white. Text needs 4.5 to 1; lines and shapes need 3 to 1. Blue <code>#1a73e8</code> on white is 4.5 to 1; orange <code>#e8710a</code> is 3.1 to 1, fine for lines, not for small text.', '1.4.3, 1.4.11'),
      ('Work with a keyboard', '<kbd>Tab</kbd> reaches every control, arrow keys move sliders, <kbd>Space</kbd> presses buttons. Nothing needs dragging: every slider here also has a number box.', '2.1.1, 2.5.7'),
      ('Let people stop motion', 'Nothing moves until someone presses Play, and Pause stops it.', '2.2.2'),
      ('Make controls big enough', 'At least 24 by 24 pixels. The setup lines in each interactive example enlarge the controls.', '2.5.8'),
      ('Give each slide a heading', 'One <code>##</code> heading per slide, in plain words. Screen reader users jump between headings.', '1.3.1, 2.4.6'),
      ('Write math as math', 'Type equations in LaTeX between dollar signs, not as pictures of equations.', '1.1.1'),
      ('Caption any video', 'Captions for every video you show.', '1.2.2'),
      ('Set the language and title', '<code>lang: en</code> and <code>title:</code> in the header.', '2.4.2, 3.1.1'),
      ('Show code without the copy button', 'When a slide shows code, add <code>code-copy: false</code> under <code>revealjs:</code>. On slides, Quarto’s copy button is a sliver a few pixels high that keyboard users land on without seeing it.', '2.4.7')]
    return f'''<p class="where">Before class</p>
<h1>Accessibility</h1>
<p class="lead">Slides that work for students who use a screen reader, a keyboard, zoom, or who see color differently. HTML slides can do all of this.</p>
<p class="note">This page is a teaching guide, not legal advice. Your campus accessibility office decides what applies to your courses.</p>

<h2>The rules, in plain English</h2>
<div class="prose"><ul>
<li><b>The ADA Title II rule.</b> In April 2024 the U.S. Department of Justice set a technical standard for the web content and mobile apps of state and local governments: <a href="https://www.w3.org/TR/WCAG21/">WCAG 2.1</a>, Level AA. Public colleges and universities are covered.</li>
<li><b>Course content counts.</b> The final rule has no exception for password-protected course content, so pages, files and slides in Canvas are included.</li>
<li><b>Dates.</b> April 26, 2027 for public entities serving 50,000 people or more, which includes state governments and the public universities that belong to them. April 26, 2028 for smaller entities and special districts. An interim rule of April 20, 2026 set these dates, one year later than the originals. Check <a href="https://www.ada.gov/resources/2024-03-08-web-rule/">ADA.gov</a> for the current dates.</li>
<li><b>Other laws still apply.</b> Sections 504 and 508 of the Rehabilitation Act and California Government Code 11135 also require accessible technology.</li>
<li><b>In the CSU.</b> The CSU follows WCAG 2.1 Level AA. Executive Order 1111, the CSU policy on disability support and accommodations, and the Accessible Technology Initiative cover web pages, instructional materials and purchases.</li>
<li><b>A higher bar.</b> WCAG 2.2 (2023) adds a few checks that suit interactive slides: controls at least 24 by 24 pixels, and no action that only works by dragging. The examples in this book meet both.</li>
</ul></div>

<h2>Habits that cover most of it</h2>
<div class="scroll"><table class="t"><thead><tr><th scope="col" style="width:24%">Habit</th><th scope="col">How</th><th scope="col" style="width:14%">WCAG</th></tr></thead><tbody>{''.join(f'<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>' for a, b, c in habits)}</tbody></table></div>

<h2>One deck with the habits</h2>
{preview(d)}
<div class="one">{codecard(d['qmd'], 'qmd', F(d), 'files/' + F(d))}</div>

<h2>Check your slides</h2>
<ol class="checks">
<li><b>Run the automatic checker.</b> Add these lines to the header, render, and read the report on the last slide. It needs Quarto 1.8 or newer; RStudio 2026.11 has 1.10. Remove the lines when the report is clean.<div class="one">{codecard('format:\n  revealjs:\n    axe:\n      output: document', 'yaml', 'In the header of your .qmd file')}</div></li>
<li><b>Put the mouse away.</b> Press <kbd>Tab</kbd> through every slide. You should always see where you are, reach every control, and move every slider with the arrow keys.</li>
<li><b>Listen.</b> Turn on a screen reader: NVDA (free, Windows) or VoiceOver (built into Macs, <kbd>Cmd+F5</kbd>). Move a slider and listen for the sentence.</li>
<li><b>Zoom.</b> Zoom the browser to 200%. For students who zoom or use a screen reader, share the link with <code>?view=scroll</code> at the end: the slides become one scrolling page.</li>
<li><b>Know what Canvas does not check.</b> The Canvas Accessibility Checker looks at what you type in the Canvas editor. It does not check slides embedded in an iframe or interactive content made elsewhere, so run the checks above on your slides yourself.</li>
</ol>
<p class="note">What we checked on this site: every slide of every example, made with Quarto 1.11.9 and with Quarto 1.10.19, passes the axe-core rules for WCAG 2.0 and 2.1, Levels A and AA. Every control can be reached with the <kbd>Tab</kbd> key, every control changes what the slide shows, and no hidden element takes the keyboard focus. Automatic checks find many problems but not all of them, so the keyboard and screen reader checks above still matter.</p>

<h2 id="older-quarto">If RStudio shows Quarto 1.10 or older</h2>
<div class="prose"><p>Slides made with Quarto 1.10 and older stop phone users from zooming, and the menu button in the corner has no name for screen readers. Quarto 1.11 fixed both. RStudio 2026.11 still comes with Quarto 1.10.19 (<a href="setup.html#check-quarto">how to check</a>).</p>
<p>Every example on this site already includes the lines that fix both; they are among the setup lines. For a deck of your own without them, add these lines to its header:</p></div>
<div class="one">{codecard(OLDFIX, 'yaml', 'In the header of your .qmd file')}</div>

<h2>Sources</h2>
<div class="prose"><ul class="sources">
<li><a href="https://www.ada.gov/resources/2024-03-08-web-rule/">ADA.gov fact sheet on the web and mobile app rule</a></li>
<li><a href="https://www.federalregister.gov/documents/2024/04/24/2024-07758/nondiscrimination-on-the-basis-of-disability-accessibility-of-web-information-and-services-of-state">Final rule, 89 FR 31320 (April 24, 2024)</a></li>
<li><a href="https://www.federalregister.gov/documents/2026/04/20/2026-07663/extension-of-compliance-dates-for-nondiscrimination-on-the-basis-of-disability-accessibility-of-web">Interim final rule extending the dates, 91 FR 20902 (April 20, 2026)</a></li>
<li><a href="https://www.w3.org/TR/WCAG21/">WCAG 2.1</a> and <a href="https://www.w3.org/TR/WCAG22/">WCAG 2.2</a></li>
<li><a href="https://www.calstate.edu/Pages/accessibility.aspx">CSU accessibility statement</a>, <a href="https://calstate.policystat.com/policy/6590867/latest/">Executive Order 1111</a> and the <a href="https://ati.calstate.edu/">Accessible Technology Initiative</a></li>
<li><a href="https://community.instructure.com/en/kb/articles/664351-how-do-i-use-the-accessibility-checker-in-canvas">How the Canvas Accessibility Checker works</a></li>
<li><a href="https://quarto.org/docs/output-formats/html-accessibility.html">Quarto accessibility checks</a></li>
</ul></div>
'''


def SHARE(codecard, preview, BY, esc, F):
    keys = [('→ or Space', 'Next'), ('←', 'Back'), ('F', 'Full screen'), ('Esc', 'Leave full screen'), ('O', 'Overview of all slides'), ('S', 'Speaker view, with your notes and a timer'), ('G', 'Go to a slide by number'), ('B', 'Blank the screen'), ('M', 'Menu'), ('?', 'All the keys')]
    return f'''<p class="where">Before class</p>
<h1>Present and share</h1>
<p class="lead">Your slides are a web page. Present them in a browser. Share them with a link.</p>
<h2>Present from RStudio</h2>
<div class="prose"><p>Render, then click <b>Present</b> in the Presentation tab. The slides open in your browser. That browser page keeps working while RStudio is open.</p></div>
<h2>Keys while you present</h2>
<div class="scroll"><table class="t" style="max-width:36rem"><thead><tr><th scope="col">Key</th><th scope="col">What it does</th></tr></thead><tbody>{''.join(f'<tr><td><kbd>{k}</kbd></td><td>{v}</td></tr>' for k, v in keys)}</tbody></table></div>
<p class="note">When a slider has the focus, the arrow keys move the slider, not the slides. Click an empty part of the slide first.</p>
<h2>Before class: two checks</h2>
<div class="prose"><ul>
<li><b>Internet.</b> Sliders load small libraries from the web when the deck opens, even from a single file. The <a href="19-ronly.html">R-only slider</a> works offline.</li>
<li><b>Open it the right way.</b> A deck with sliders does not run if you double-click the <code>.html</code> file. Present from RStudio, or use a web link.</li>
</ul></div>
<h2 id="web">Put it on the web</h2>
<div class="prose"><p>A web link works on any device, including students' phones. Quarto Pub is free. GitHub Pages works from a repository. Run one of these in the RStudio <b>Terminal</b> tab.</p></div>
<div class="one">{codecard('quarto publish quarto-pub my-first-slides.qmd', 'sh', 'Terminal')}{codecard('quarto publish gh-pages my-first-slides.qmd', 'sh', 'Terminal, inside a GitHub repository')}</div>
<h2>In Canvas or another course site</h2>
<div class="prose"><p>Link to the slides, or place them on a page with this HTML. Canvas: edit a page, open the HTML editor, and paste. The <code>title</code> tells screen readers what the frame holds.</p></div>
<div class="one">{codecard('<iframe src="https://your-site.edu/my-first-slides.html" title="Slides: sampling distributions"\n        width="100%" height="520" allow="fullscreen"></iframe>', 'html', 'HTML for a course page')}</div>
<h2>In a Google Colab notebook</h2>
<div class="prose"><p>Every ready-made slide also comes as a Colab notebook with the slide already in it. Colab can present the notebook as slides. See <a href="colab.html">Use the slides in Google Colab</a>.</p></div>
<h2>One file to carry</h2>
<div class="prose"><p>This line puts fonts, pictures and styles inside the <code>.html</code> file, so you can email it. Sliders still need it to be opened from RStudio or a website, and still need the internet.</p></div>
<div class="one">{codecard('format:\n  revealjs:\n    embed-resources: true', 'yaml', 'In the header of your .qmd file')}</div>
<h2>A copy to print</h2>
<div class="prose"><ul><li>Press <kbd>E</kbd> in the browser, then print and choose Save as PDF.</li><li>Sliders print as they are set at that moment.</li></ul></div>
'''


def MAP(codecard, preview, BY, esc, F, NUM, TITLE):
    L = lambda slug: f'<a href="{slug}.html">{NUM.get(slug, "")}{" " if NUM.get(slug) else ""}{esc(TITLE[slug])}</a>'
    groups = [
      ('Introductory statistics', [
        ('Describing data', ['r-histogram', 'r-mean-median', 'r-boxplot', 'r-sd']),
        ('Probability and counting', ['r-expected-value', 'r-bayes', 'r-dice']),
        ('Binomial and Poisson', ['r-binomial-calc', 'r-binomial', 'r-poisson-calc', 'r-poisson-approx']),
        ('Normal and z', ['10-area', 'r-normal-calc', 'r-normal-inverse']),
        ('Sampling distributions', ['12-draw', '13-build', 'r-clt', 'r-sample-proportions', '14-play']),
        ('Confidence intervals', ['r-confidence-intervals', 'r-margin-of-error', 'r-z-vs-t', 'r-t-calc']),
        ('Tests', ['r-p-value', 'r-power', 'r-one-sample-t', 'r-two-sample-t', 'r-chisq-2x2', 'r-chisq-f']),
        ('Correlation and regression', ['r-correlation', 'r-residuals', 'r-r-squared', '16-rdata'])]),
      ('Regression and modeling', [
        ('Diagnostics', ['r-residuals', 'r-influence', 'r-log-transform', 'r-collinearity']),
        ('Inference for regression', ['r-bands', 'r-interaction', 'r-simpson']),
        ('Model choice', ['r-overfitting', 'r-kernel-density']),
        ('Classification', ['r-logistic', 'r-threshold', 'r-roc', 'r-knn'])]),
      ('Design and analysis of experiments', [
        ('Design', ['r-random-assignment', 'r-pairing', 'r-factorial', 'r-sample-size']),
        ('Analysis', ['r-anova', 'r-many-tests', 'r-two-sample-t'])]),
      ('Nonparametric methods', [
        ('Rank and sign methods', ['r-sign-test', 'r-rank-sum', 'r-spearman']),
        ('Resampling and distribution-free', ['r-permutation', 'r-bootstrap', 'r-ks'])]),
      ('Probability and mathematical statistics', [
        ('Distributions', ['r-distributions', 'r-chisq-f', '15-link', 'r-bivariate-normal']),
        ('Estimation', ['r-likelihood', 'r-bias', 'r-max-uniform', '18-steps']),
        ('Bayesian inference', ['r-bayes-update', 'r-coin-flips', 'r-bayes'])]),
      ('Computing, time series and multivariate', [
        ('Simulation', ['r-monte-carlo', 'r-random-walk', 'r-markov-chain', 'r-metropolis']),
        ('Time series', ['r-ar1']),
        ('Multivariate and machine learning', ['r-pca', 'r-kmeans', 'r-knn'])])]
    body = '''<p class="where">Before class</p>
<h1>Which slide for which course</h1>
<p class="lead">Find your course and topic. Every link opens a slide you can copy and change.</p>'''
    for head, rows in groups:
        body += f'<h2>{head}</h2><div class="scroll"><table class="t"><thead><tr><th scope="col" style="width:30%">Topic</th><th scope="col">Slides</th></tr></thead><tbody>' + ''.join(f'<tr><td>{esc(a)}</td><td>{", ".join(L(s) for s in b)}</td></tr>' for a, b in rows) + '</tbody></table></div>'
    return body

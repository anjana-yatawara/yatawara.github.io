"""The four pages that are not a single example: set up, accessibility, present and share, and the course map."""

def SETUP(codecard, preview, BY, esc):
    return f'''<p class="where">Start</p>
<h1>Set up</h1>
<p class="lead">Ten minutes, once. If you use RStudio or Positron, most of it is already done.</p>
<ol class="steps">
<li><h2>Check that Quarto is installed</h2><p>RStudio and Positron come with it. Type this in a terminal.</p><div class="one">{codecard('quarto --version', 'sh', 'Terminal', label='Terminal: check the version')}</div><p style="margin-top:.75rem">No version number? Install Quarto from <a href="https://quarto.org/docs/get-started/">quarto.org</a>.</p></li>
<li><h2>Install three R packages</h2><p>Only for slides that run R code.</p><div class="one">{codecard('install.packages(c("knitr", "rmarkdown", "ggplot2"))', 'r', 'R console')}</div></li>
<li><h2>Make a file</h2><p>Create a text file called <code>slides.qmd</code>. Paste this in.</p><div class="one">{codecard(BY['01-title']['qmd'], 'qmd', 'slides.qmd')}</div></li>
<li><h2>Render</h2><p>Click <b>Render</b> in RStudio, or <b>Preview</b> in Positron. Or type this in a terminal.</p><div class="one">{codecard('quarto preview slides.qmd', 'sh', 'Terminal', label='Terminal: preview the slides')}</div><p style="margin-top:.75rem">A browser opens with your slides. It refreshes every time you save the file.</p></li>
</ol>
<h2>Coming from R Markdown?</h2>
<div class="scroll"><table class="t"><thead><tr><th scope="col">R Markdown</th><th scope="col">Quarto</th></tr></thead><tbody>
<tr><td><code>slides.Rmd</code></td><td><code>slides.qmd</code></td></tr>
<tr><td><code>output: revealjs::revealjs_presentation</code></td><td><code>format: revealjs</code></td></tr>
<tr><td><code>```{{r, echo=FALSE}}</code></td><td><code>#| echo: false</code> on the first line of the chunk. The old form still works.</td></tr>
<tr><td>Knit</td><td>Render</td></tr>
</tbody></table></div>
<p class="note">Prefer to start from a finished file? <a href="files/starter.zip" download>Download the starter deck</a>. It has a theme, a slide with math, and a slide with a slider.</p>
'''

def ACCESS(codecard, preview, BY, esc):
    d = BY['20-access']
    rows = [
      ('Describe every plot', 'In an R chunk: <code>#| fig-alt: "..."</code>. In an ojs plot: <code>ariaLabel: `...`</code>.'),
      ('Do not rely on color alone', 'Solid and dashed lines. Different symbols. A label on the plot.'),
      ('Use strong contrast', 'Dark text on white. Lines 3 pixels wide. The blue <code>#1a73e8</code> and orange <code>#e8710a</code> used here pass 3 to 1 against white.'),
      ('Name every control', 'Always give <code>label: "..."</code> to a slider, a button or a switch.'),
      ('Say the result in words', 'Put the key number in a sentence, inside <code>::: {aria-live="polite"}</code>. Screen readers announce it when it changes.'),
      ('Move only on request', 'Nothing moves until someone presses Play, and Play can be switched off.'),
      ('Set the language and the title', '<code>lang: en</code> and <code>title:</code> in the header.')]
    return f'''<p class="where">Before class</p>
<h1>Accessibility</h1>
<p class="lead">HTML is the format that accessibility standards were written for. Seven habits make your slides work for every student.</p>
<h2>The rule, briefly</h2>
<div class="prose"><ul>
<li>In April 2024 the U.S. Department of Justice set a technical standard under Title II of the Americans with Disabilities Act. Web content of state and local governments has to meet <a href="https://www.w3.org/TR/WCAG21/">WCAG 2.1</a>, Level AA.</li>
<li>Public colleges and universities are covered, and so is the course material they put online.</li>
<li>The dates are April 26, 2027 for governments that serve 50,000 people or more, and April 26, 2028 for smaller ones. A rule published in April 2026 moved both dates back by one year and changed nothing else.</li>
<li>Start with the <a href="https://www.ada.gov/resources/2024-03-08-web-rule/">fact sheet on ADA.gov</a>. Your campus accessibility office decides what applies to you. This page is a teaching guide, not legal advice.</li>
</ul></div>
<h2>Seven habits</h2>
<div class="scroll"><table class="t"><thead><tr><th scope="col">Habit</th><th scope="col">How</th></tr></thead><tbody>{''.join(f'<tr><td><b>{a}</b></td><td>{b}</td></tr>' for a, b in rows)}</tbody></table></div>
<h2>One deck with all seven</h2>
<div class="pair"><div class="codecol">{codecard(d['qmd'], 'qmd', 'slides.qmd', 'files/20-access.qmd')}</div><div class="previewcol"><div class="sticky">{preview(d)}</div></div></div>
<h2>Check your slides</h2>
<div class="prose"><p>These two lines make Quarto test the deck with axe-core, a standard accessibility checker. It adds a report as the last slide. Remove the lines when the report is clean.</p></div>
<div class="one">{codecard('format:\n  revealjs:\n    axe:\n      output: document', 'yaml', 'In the header of slides.qmd')}</div>
<div class="prose" style="margin-top:1.25rem"><ul>
<li>A checker finds only some problems. Also try your slides with the keyboard alone: <kbd>Tab</kbd> to reach a slider, arrow keys to move it.</li>
<li>For students who zoom or use a screen reader, share the same link with <code>?view=scroll</code> at the end. The slides become one page that scrolls.</li>
<li>When you show R code on a slide, add <code>#| code-line-numbers: false</code> to the chunk. The line numbers fail the checker.</li>
</ul></div>
<p class="note">Every example deck on this site passed axe-core for WCAG 2.1 Level A and AA on every slide when the site was built. Two things needed a fix: sliders had no name for screen readers, and plots carried labels that screen readers cannot use. The <code>&lt;script&gt;</code> lines in the header of each interactive example repair both.</p>
'''

def SHARE(codecard, preview, BY, esc):
    keys = [('→ or Space', 'Next'), ('←', 'Back'), ('F', 'Full screen'), ('S', 'Speaker view, with your notes and a timer'), ('O', 'Overview of all slides'), ('G', 'Go to a slide by number'), ('B', 'Blank the screen'), ('M', 'Menu'), ('?', 'All the keys')]
    return f'''<p class="where">Before class</p>
<h1>Present and share</h1>
<p class="lead">Your slides are a web page. Present them in a browser. Share them with a link.</p>
<h2>Keys while you present</h2>
<div class="scroll"><table class="t" style="max-width:36rem"><thead><tr><th scope="col">Key</th><th scope="col">What it does</th></tr></thead><tbody>{''.join(f'<tr><td><kbd>{k}</kbd></td><td>{v}</td></tr>' for k, v in keys)}</tbody></table></div>
<h2>One file to carry</h2>
<div class="prose"><p>Add one line. Fonts, pictures and styles go inside <code>slides.html</code>, so you can email it or put it on a USB drive.</p></div>
<div class="one">{codecard('format:\n  revealjs:\n    embed-resources: true', 'yaml', 'In the header of slides.qmd')}</div>
<p class="note">Sliders made with <code>ojs</code> chunks load small libraries from the web when the deck opens, even from a single file. Have an internet connection when you present. The <a href="19-ronly.html">R-only slider</a> works without one.</p>
<h2>Put it on the web</h2>
<div class="prose"><p>One command publishes the deck and gives you a link. Quarto Pub is free. GitHub Pages works from a repository.</p></div>
<div class="one">{codecard('quarto publish quarto-pub slides.qmd', 'sh', 'Terminal')}{codecard('quarto publish gh-pages slides.qmd', 'sh', 'Terminal, inside a GitHub repository')}</div>
<h2>Inside your course site</h2>
<div class="prose"><p>Link to the deck, or place it in a page. The <code>title</code> tells screen readers what the frame is.</p></div>
<div class="one">{codecard('<iframe src="https://your-site.edu/slides.html" title="Slides: sampling distributions"\n        width="100%" height="520" allow="fullscreen"></iframe>', 'html', 'HTML for a course page')}</div>
<h2>A copy to print</h2>
<div class="prose"><ul><li>Press <kbd>E</kbd> in the browser, then print and choose Save as PDF.</li><li>Sliders become pictures of their current state.</li></ul></div>
'''

def MAP(codecard, preview, BY, esc):
    L = lambda slug, text=None: f'<a href="{slug}.html">{esc(text or BY[slug]["title"])}</a>'
    groups = [
      ('Introductory courses', [
        ('The shape of a histogram depends on the bins', 'Slider', L('r-histogram')),
        ('Mean and median, and outliers', 'Slider', L('r-mean-median')),
        ('Normal probabilities and z-scores', 'Slider and a shaded area', L('10-area')),
        ('The binomial distribution and its normal approximation', 'Sliders and a switch', L('r-binomial')),
        ('The law of large numbers', 'Play and pause', L('14-play')),
        ('Sampling variability', 'Button', L('12-draw')),
        ('Sampling distributions and the central limit theorem', 'Counter', L('13-build')),
        ('What a confidence level means', 'Button and slider', L('r-confidence-intervals')),
        ('The p-value', 'Slider and choices', L('r-p-value')),
        ('Errors and power', 'Sliders', L('r-power')),
        ('Correlation', 'Slider', L('r-correlation')),
        ('The least-squares line', 'Your R data and sliders', L('16-rdata')),
        ('Conditional probability and screening tests', 'Sliders and an icon array', L('r-bayes')),
        ('The bootstrap and randomization tests', 'Counter', L('r-bootstrap')),
        ('A question for the class', 'Guess, then check', L('17-check'))]),
      ('Regression and modeling', [
        ('Outliers, leverage and influence', 'Sliders that move a point', L('r-influence')),
        ('Residual plots and transformations', 'Two views of the same fit', L('15-link') + ' with ' + L('16-rdata', 'your R data')),
        ('Polynomial terms and overfitting', 'Slider', L('r-overfitting')),
        ('Logistic regression', 'Two dials', L('r-logistic')),
        ('Classification and the confusion matrix', 'Slider and a table', L('r-threshold')),
        ('Smoothing and bandwidth', 'Slider', L('r-kernel-density')),
        ('Analysis of variance: between and within', 'Sliders for the group means and the spread', 'Pattern: ' + L('09-curve')),
        ('Time series: an autoregressive coefficient, a moving average window', 'Slider on a seeded series', 'Pattern: ' + L('13-build'))]),
      ('Probability and theory', [
        ('Families of distributions and their parameters', 'A menu and sliders', L('r-distributions')),
        ('The t distribution approaches the normal', 'Slider', L('accessibility', 'The deck on the accessibility page')),
        ('Density and cumulative distribution', 'Two views', L('15-link')),
        ('The likelihood function and maximum likelihood', 'Sliders', L('r-likelihood')),
        ('Newton’s method and Fisher scoring', 'Step button', L('18-steps')),
        ('Prior, data and posterior', 'Sliders', L('r-bayes-update')),
        ('Bias, variance and mean squared error', 'Counter', L('r-bias')),
        ('Convergence and consistency', 'Play, or a counter', L('14-play') + ' and ' + L('13-build')),
        ('Random walks and Markov chains', 'Button and slider', L('r-random-walk'))]),
      ('Statistical computing', [
        ('Monte Carlo integration', 'Counter', L('r-monte-carlo')),
        ('Markov chain Monte Carlo', 'Counter and slider', L('r-metropolis')),
        ('Resampling', 'Counter', L('r-bootstrap')),
        ('Gradient descent, EM, k-means', 'Step button', 'Pattern: ' + L('18-steps'))])]
    body = '''<p class="where">For statistics</p>
<h1>What each course needs</h1>
<p class="lead">Every topic below uses one of a few patterns. Find your topic, copy the slide, change the numbers.</p>'''
    for head, rows in groups:
        body += f'<h2>{head}</h2><div class="scroll"><table class="t"><thead><tr><th scope="col" style="width:44%">Topic</th><th scope="col" style="width:28%">Interaction</th><th scope="col">Start from</th></tr></thead><tbody>' + ''.join(f'<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{c}</td></tr>' for a, b, c in rows) + '</tbody></table></div>'
    return body

"""Deck sources for the book, part A: headers and the plain-Quarto lessons."""
PLAIN = '''---
title: "{title}"
format: revealjs
---
'''
KIT = """    controls-layout: bottom-right
    code-copy: false
    include-in-header:
      text: |
        <style>
        .reveal form[class*="oi-"] { --label-width: 9em; --input-width: 20em; font-size: .7em; margin: .25em 0; }
        .reveal form[class*="oi-"] :is(input, select, button) { font: inherit; accent-color: #1a73e8; }
        .reveal form[class*="oi-"] :is([type=checkbox], [type=radio]) { width: 1em; height: 1em; }
        .reveal form[class*="oi-"] button { padding: .1em .8em; border: 2px solid #1a73e8; border-radius: 2em; background: #fff; color: #174ea6; white-space: nowrap; cursor: pointer; }
        .reveal .column form[class*="oi-"] { --label-width: 6.5em; --input-width: 10em; }
        </style>
        <script>
        new MutationObserver(() => {
          document.querySelectorAll('form[class*="oi-"] [type=range]').forEach(r => r.setAttribute("aria-label", r.form.textContent.trim()));
          document.querySelectorAll('svg[class*="plot"]').forEach(s => { s.setAttribute("role", "img"); s.querySelectorAll("[aria-label]").forEach(g => g.removeAttribute("aria-label")); });
          document.querySelectorAll(".slide-menu-button a:not([aria-label])").forEach(a => a.setAttribute("aria-label", "Slide menu"));
        }).observe(document.documentElement, {childList: true, subtree: true});
        document.querySelector('meta[name="viewport"]')?.setAttribute("content", "width=device-width, initial-scale=1");
        addEventListener("visibilitychange", () => window.Reveal?.layout?.());
        </script>
"""
FIX = """    include-in-header:
      text: |
        <script>
        document.querySelector('meta[name="viewport"]')?.setAttribute("content", "width=device-width, initial-scale=1");
        new MutationObserver(() => document.querySelectorAll(".slide-menu-button a:not([aria-label])").forEach(a => a.setAttribute("aria-label", "Slide menu"))).observe(document.documentElement, {childList: true, subtree: true});
        </script>
"""
PREV_KIT = """    include-in-header:
      text: |
        <style>
        .reveal form[class*="oi-"] { --label-width: 9em; --input-width: 22em; font-size: 0.7em; }
        .reveal form[class*="oi-"] button { white-space: nowrap; }
        </style>
        <script>
        new MutationObserver(() => {
          document.querySelectorAll('form[class*="oi-"] input[type=range]').forEach(r => r.setAttribute("aria-label", r.form.textContent.trim()));
          document.querySelectorAll('svg[class*="plot"]').forEach(s => s.setAttribute("role", "img"));
          document.querySelectorAll('svg[class*="plot"] [aria-label]').forEach(g => g.removeAttribute("aria-label"));
        }).observe(document.documentElement, {childList: true, subtree: true});
        </script>
"""
OLD_KIT = """    include-in-header:
      text: |
        <style>
        .reveal form[class*="oi-"] { --label-width: 9em; --input-width: 18em; font-size: 0.7em; }
        .reveal form[class*="oi-"] button { white-space: nowrap; }
        </style>
"""
class _Live:
    def format(self, title): return f'---\ntitle: "{title}"\nformat:\n  revealjs:\n' + KIT + 'execute:\n  echo: false\n---\n'
LIVE = _Live()
D = []
def deck(slug, title, body, head=None, kind='lesson', level='', poster=1, files=None, **meta):
    D.append(dict(slug=slug, title=title, qmd=(head if head is not None else PLAIN.format(title=title)) + body, kind=kind, level=level, poster=poster, files=files or {}, **meta))

deck('01-title', 'A title slide', '', head='''---
title: "Sampling distributions"
subtitle: "STAT 101, week 6"
author: "Your Name"
format: revealjs
---
''', poster=0, deck_title='Sampling distributions',
  say='Save these lines in a file whose name ends in <code>.qmd</code>. Click Render. That is a slide deck.',
  new=[('title, subtitle, author', 'The title slide.'), ('format:\n  revealjs:', 'Makes HTML slides instead of a document.'), ('Setup lines', 'Two lines that let phone users zoom in and give the menu button a name for screen readers. Quarto 1.11 does this by itself; the Quarto inside RStudio 2026.11 does not. Copy and Download include them.')])

deck('02-text', 'Slides and text', r'''
## Today

- What a sampling distribution is
- Why a mean varies less than one observation
- The standard error

## One idea per slide

A statistic changes from sample to sample.

Its distribution is the **sampling distribution**.

::: {.notes}
Speaker notes go here. Press S to open the speaker view.
:::
''', deck_title='Sampling distributions',
  say='Every <code>##</code> heading starts a new slide.',
  new=[('## Heading', 'A new slide with that title.'), ('- item', 'A bullet.'), ('**bold**', 'Bold text.'), ('::: {.notes}', 'Notes only you see. Press S while presenting.')])

deck('03-math', 'Equations', r'''
## In a sentence, or on its own line

The sample mean is $\bar{x} = \frac{1}{n}\sum_{i=1}^{n} x_i$.

$$
\operatorname{SE}(\bar{x}) = \frac{\sigma}{\sqrt{n}}
$$

## Aligned steps

$$
\begin{aligned}
\operatorname{Var}(\bar{X}) &= \operatorname{Var}\!\left(\frac{1}{n}\sum_{i=1}^{n} X_i\right) \\
&= \frac{1}{n^2}\sum_{i=1}^{n}\operatorname{Var}(X_i) \\
&= \frac{\sigma^2}{n}
\end{aligned}
$$
''', deck_title='Sampling distributions',
  say='The LaTeX you already write works as it is.',
  new=[('$ ... $', 'Math inside a sentence.'), ('$$ ... $$', 'Math on its own line.'), (r'\begin{aligned}', 'Line up the equals signs with <code>&amp;=</code>.')])

deck('04-r', 'R output', r'''
## A plot

```{r}
#| fig-alt: "Scatterplot. Heavier cars get fewer miles per gallon."
library(ggplot2)
ggplot(mtcars, aes(wt, mpg)) +
  geom_point(size = 3, colour = "#1a73e8") +
  labs(x = "Weight (1000 lb)", y = "Miles per gallon") +
  theme_minimal(base_size = 20)
```

## Code and its result

```{r}
#| echo: true
#| code-line-numbers: false
fit <- lm(mpg ~ wt, data = mtcars)
round(coef(fit), 2)
```

## A table

```{r}
knitr::kable(head(mtcars[, c("mpg", "wt", "hp")], 5))
```
''', head='''---
title: "Regression"
format:
  revealjs:
    code-copy: false
---
''', deck_title='Regression',
  say='R chunks run when you render. Slides show the result, and the code only if you ask.',
  new=[('```{r}', 'An R chunk, the same as in R Markdown.'), ('#| echo: true', 'Show the code on the slide.'), ('#| fig-alt: "..."', 'A description of the plot for screen readers.'), ('base_size = 20', 'Text large enough to read from the back row.'), ('code-copy: false', 'Removes the copy button Quarto adds to code on slides. On slides it is a tiny button that keyboard users land on without seeing it.')])

deck('05-layout', 'Layout', r'''
## Two columns

:::: {.columns}
::: {.column width="45%"}
**Population**

- Mean $\mu$
- Standard deviation $\sigma$
:::
::: {.column width="55%"}
**Sample of size $n$**

- Mean $\bar{x}$
- Standard error $\sigma / \sqrt{n}$
:::
::::

## One big line {.center}

::: {style="font-size: 1.6em; text-align: center;"}
Bigger samples give steadier means.
:::

## A callout

::: {.callout-tip}
## Check
Quadruple the sample size to halve the standard error.
:::

## More room {.smaller}

Add `{.smaller}` after a slide title when a slide needs more room.

Add `{.scrollable}` when it needs even more.
''', deck_title='Sampling distributions',
  say='Blocks that start with <code>:::</code> arrange and style what is inside them.',
  new=[(':::: {.columns}', 'A row of columns. Each <code>::: {.column}</code> is one column.'), ('{.center}', 'Center the slide vertically.'), ('::: {.callout-tip}', 'A highlighted box. Also <code>note</code>, <code>warning</code>, <code>important</code>.'), ('{.smaller}', 'Smaller text on one slide.')])

deck('06-reveal', 'Reveal step by step', r'''
## One line at a time

::: {.incremental}
- Take a sample
- Compute its mean
- Repeat
:::

## Pause

Does a bigger sample change the center?

. . .

No. It changes the spread.

## Question, then answer

With σ = 10 and n = 25, what is the standard error?

::: {.fragment}
$10 / \sqrt{25} = 2$
:::

## Point at a part

The standard error has [a spread]{.fragment .highlight-blue} on top and [a sample size]{.fragment .highlight-red} below.
''', deck_title='Sampling distributions',
  say='Show one thing, then the next. Press the right arrow in the preview.',
  new=[('::: {.incremental}', 'Bullets appear one at a time.'), ('. . .', 'A pause: the rest of the slide waits for a key press.'), ('::: {.fragment}', 'Anything inside appears on the next key press.'), ('[text]{.fragment .highlight-blue}', 'Color a phrase on the next key press.')])

deck('07-look', 'Make it yours', r'''
## A clean look

- One typeface
- One accent color
- Plenty of space

::: {.key}
One idea per slide.
:::

## Numbers stand out

The standard error is [2.0]{.num} when n = 25.
''', head='''---
title: "Sampling distributions"
subtitle: "STAT 101"
format:
  revealjs:
    theme: [default, clean.scss]
    slide-number: true
    footer: "STAT 101"
---
''', deck_title='Sampling distributions',
  files={'clean.scss': r'''/*-- scss:defaults --*/
$font-family-sans-serif: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
$body-color: #202124;
$link-color: #1558b0;
$presentation-heading-font-weight: 600;
$presentation-font-size-root: 36px;

/*-- scss:rules --*/
.reveal h1, .reveal h2 { letter-spacing: -0.02em; }
.reveal .key {
  margin-top: 1.2em;
  padding-top: 0.5em;
  border-top: 2px solid #dadce0;
  color: #1558b0;
  font-weight: 600;
}
.reveal .num { color: #1558b0; font-weight: 700; }
'''},
  say='A theme is one small file. Put <code>clean.scss</code> next to <code>slides.qmd</code>.',
  new=[('theme: [default, clean.scss]', 'Start from the default theme, then apply your file.'), ('scss:defaults', 'Fonts, sizes and colors.'), ('scss:rules', 'Your own classes, such as <code>.key</code> for a key line.'), ('slide-number, footer', 'Small things on every slide.')])

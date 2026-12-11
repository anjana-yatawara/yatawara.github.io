"""Part B: interaction lessons, one pattern at a time."""
from decks_a import deck, LIVE, D
L = lambda t: LIVE.format(title=t)

deck('08-slider', 'Your first slider', r'''
## One slider

```{ojs}
viewof n = Inputs.range([1, 100], {value: 25, step: 1, label: "Sample size n"})
```

::: {aria-live="polite"}
With σ = 10 and n = ${n}, the standard error is **${(10 / Math.sqrt(n)).toFixed(2)}**.
:::

```{ojs}
tex.block`\text{SE} = \frac{10}{\sqrt{${n}}} = ${(10 / Math.sqrt(n)).toFixed(2)}`
```
''', head=L('The standard error'), deck_title='The standard error',
  say='Move the slider. The sentence and the formula follow it. No server, no Shiny.',
  new=[('```{ojs}', 'A chunk that runs in the browser, while you present.'), ('viewof n = Inputs.range(...)', 'A slider. Its value is called <code>n</code>.'), ('md`... ${n} ...`', 'A sentence made by code. <code>${ }</code> puts a live value into it.'), ('tex.block`...`', 'A formula that updates, written the same way.'), ('aria-live="polite"', 'Screen readers announce the sentence when it changes.')],
  note='Keep the <code>&lt;style&gt;</code> and <code>&lt;script&gt;</code> lines of the header in every deck that has controls. The first sizes the controls for a slide. The second names every slider and every plot for screen readers.')

deck('09-curve', 'A slider moves a curve', r'''
## The normal curve

```{ojs}
jstat = require("jstat@1.9.6")
viewof mu = Inputs.range([-3, 3], {value: 0, step: 0.1, label: "Mean μ"})
viewof sigma = Inputs.range([0.5, 3], {value: 1, step: 0.1, label: "SD σ"})
```

```{ojs}
Plot.plot({
  width: 950, height: 400, style: {fontSize: "18px"},
  x: {label: "x"}, y: {label: "Density", domain: [0, 0.85]},
  ariaLabel: `Normal density curve with mean ${mu} and standard deviation ${sigma}`,
  marks: [
    Plot.line(d3.range(-8, 8.05, 0.05), {
      x: d => d,
      y: d => jstat.normal.pdf(d, mu, sigma),
      stroke: "#1a73e8", strokeWidth: 3
    }),
    Plot.ruleY([0])
  ]
})
```
''', head=L('The normal curve'), deck_title='The normal curve',
  say='A plot that reads a slider is redrawn every time the slider moves.',
  new=[('jstat = require("jstat@1.9.6")', 'The d, p, q functions you know from R, in the browser.'), ('Plot.plot({ marks: [...] })', 'A plot is a list of layers, like ggplot.'), ('Plot.line(xs, {x, y})', 'A curve: x values, and a function for y.'), ('...big', 'Sizes that make a plot easy to read on a slide. Defined once, used in every plot.'), ('ariaLabel', 'What a screen reader says about the plot.')],
  table=[('dnorm(x, m, s)', 'jstat.normal.pdf(x, m, s)'), ('pnorm(x, m, s)', 'jstat.normal.cdf(x, m, s)'), ('qnorm(p, m, s)', 'jstat.normal.inv(p, m, s)'), ('dt(x, df)', 'jstat.studentt.pdf(x, df)'), ('dbinom(k, n, p)', 'jstat.binomial.pdf(k, n, p)'), ('seq(a, b, by)', 'd3.range(a, b, by)')])

deck('10-area', 'Shade an area', r'''
## Area under the curve

```{ojs}
jstat = require("jstat@1.9.6")
viewof z = Inputs.range([-3.5, 3.5], {value: 1.96, step: 0.01, label: "z"})
```

```{ojs}
grid = d3.range(-4, 4.01, 0.02)
Plot.plot({
  width: 950, height: 370, style: {fontSize: "18px"},
  x: {label: "z"}, y: {label: "Density"},
  ariaLabel: `Standard normal curve. The area to the left of ${z} is shaded.`,
  marks: [
    Plot.areaY(grid.filter(d => d <= z), {x: d => d, y: d => jstat.normal.pdf(d, 0, 1), fill: "#1a73e8", fillOpacity: 0.35}),
    Plot.line(grid, {x: d => d, y: d => jstat.normal.pdf(d, 0, 1), stroke: "#1a73e8", strokeWidth: 3}),
    Plot.ruleX([z], {stroke: "#202124", strokeWidth: 2}),
    Plot.ruleY([0])
  ]
})
```

::: {aria-live="polite"}
P(Z ≤ ${z.toFixed(2)}) = **${jstat.normal.cdf(z, 0, 1).toFixed(4)}**
:::
''', head=L('Normal probabilities'), deck_title='Normal probabilities',
  say='Layers stack. An area under part of the curve, the curve, and a line at z.',
  new=[('Plot.areaY(...)', 'A filled area. Here only where x is at most z.'), ('grid.filter(d => d <= z)', 'Keep part of a vector, like <code>x[x &lt;= z]</code> in R.'), ('Plot.ruleX([z])', 'A vertical line at z.')])

deck('11-choose', 'Choose with buttons', r'''
## Pick a distribution

```{ojs}
jstat = require("jstat@1.9.6")
viewof family = Inputs.radio(["Normal", "t with 3 df", "Uniform", "Exponential"], {value: "Normal", label: "Distribution"})
```

```{ojs}
pdf = ({
  "Normal": x => jstat.normal.pdf(x, 0, 1),
  "t with 3 df": x => jstat.studentt.pdf(x, 3),
  "Uniform": x => jstat.uniform.pdf(x, -2, 2),
  "Exponential": x => jstat.exponential.pdf(x, 1)
})[family]
```

```{ojs}
Plot.plot({
  width: 950, height: 400, style: {fontSize: "18px"},
  x: {label: "x"}, y: {label: "Density", domain: [0, 1.05]},
  ariaLabel: `Density curve of the ${family} distribution`,
  marks: [
    Plot.line(d3.range(-5, 5.01, 0.01), {x: d => d, y: pdf, stroke: "#1a73e8", strokeWidth: 3}),
    Plot.ruleY([0])
  ]
})
```
''', head=L('Shapes of distributions'), deck_title='Shapes of distributions',
  say='Radio buttons pick one option. The option picks a function.',
  new=[('Inputs.radio([...])', 'One choice from a short list. <code>Inputs.select</code> gives a drop-down.'), ('({ "Normal": ..., })[family]', 'A named list. Take the entry that matches the choice.'), ('x => ...', 'A function, like <code>function(x) ...</code> in R.')])

deck('12-draw', 'A button draws a sample', r'''
## One random sample

```{ojs}
viewof n = Inputs.range([5, 60], {value: 20, step: 5, label: "Sample size n"})
viewof draw = Inputs.button("Draw a new sample")
```

```{ojs}
sample = {
  draw;   // naming the button here makes this chunk run again on every click
  return d3.range(n).map(d3.randomNormal(50, 10));
}
```

```{ojs}
Plot.plot({
  width: 950, height: 300, style: {fontSize: "18px"},
  x: {domain: [10, 90], label: "Score"},
  ariaLabel: `Dot plot of a random sample of ${n} scores, with a line at the sample mean`,
  marks: [
    Plot.dot(sample, Plot.dodgeY({x: d => d, r: 7, fill: "#1a73e8"})),
    Plot.ruleX([d3.mean(sample)], {stroke: "#e8710a", strokeWidth: 5})
  ]
})
```

::: {aria-live="polite"}
Sample mean: **${d3.mean(sample).toFixed(1)}**. The population mean is 50.
:::
''', head=L('Sampling variability'), deck_title='Sampling variability',
  say='Click, and the slide draws new data. This is a simulation.',
  new=[('Inputs.button("...")', 'A button.'), ('sample = { draw; return ...; }', 'A chunk with several lines. It runs again whenever <code>draw</code> changes.'), ('d3.randomNormal(50, 10)', 'Like <code>rnorm</code> with mean 50 and SD 10.'), ('d3.mean(sample)', 'Also <code>d3.median</code>, <code>d3.deviation</code>, <code>d3.quantile</code>.')])

deck('13-build', 'Build a sampling distribution', r'''
## Sample means pile up

```{ojs}
viewof n = Inputs.range([1, 50], {value: 5, step: 1, label: "Sample size n"})
viewof reps = Inputs.button(
  [["Add 1", v => v + 1], ["Add 100", v => v + 100], ["Start again", () => 0]],
  {value: 0, label: "Samples"}
)
```

```{ojs}
means = {
  // a seeded generator: the class sees the same result every time
  const draw = d3.randomExponential.source(d3.randomLcg(1))(1);
  return d3.range(reps).map(() => d3.mean(d3.range(n), draw));
}
```

```{ojs}
Plot.plot({
  width: 950, height: 330, style: {fontSize: "18px"},
  x: {domain: [0, 4], label: "Sample mean"}, y: {label: "Count"},
  ariaLabel: `Histogram of ${reps} sample means for samples of size ${n}`,
  marks: [
    Plot.rectY(means, Plot.binX({y: "count"}, {x: d => d, thresholds: d3.range(0, 4.01, 0.05), fill: "#1a73e8"})),
    Plot.ruleY([0])
  ]
})
```

::: {aria-live="polite"}
${reps} samples from a skewed population. SD of the means: **${reps > 1 ? d3.deviation(means).toFixed(2) : "none yet"}**. Theory says ${(1 / Math.sqrt(n)).toFixed(2)}.
:::
''', head=L('The central limit theorem'), deck_title='The central limit theorem',
  say='The button counts clicks. The data are a function of the count. That is all the state you need.',
  new=[('Inputs.button([[label, v => ...], ...])', 'Several buttons that change one number.'), ('d3.randomLcg(1)', 'A seed, like <code>set.seed(1)</code>. The same samples every time.'), ('d3.range(reps).map(() => ...)', 'Repeat <code>reps</code> times, like <code>replicate</code>.'), ('Plot.binX({y: "count"}, ...)', 'A histogram.')])

deck('14-play', 'Play and pause', r'''
## The law of large numbers

```{ojs}
viewof play = Inputs.button([["Play", () => true], ["Pause", () => false]], {value: false, label: "Coin flips"})
viewof again = Inputs.button("Start again")
mutable flips = []
```

```{ojs}
reset = { again; mutable flips = []; }
ticker = {
  while (play && mutable flips.length < 1000) {
    await Promises.delay(40);
    mutable flips = [...mutable flips, Math.random() < 0.5 ? 1 : 0];
    yield;
  }
}
```

```{ojs}
running = {
  let heads = 0;
  return flips.map((f, i) => ({flip: i + 1, prop: (heads += f) / (i + 1)}));
}
Plot.plot({
  width: 950, height: 360, style: {fontSize: "18px"},
  x: {domain: [0, Math.max(100, flips.length)], label: "Number of flips"},
  y: {domain: [0, 1], label: "Proportion of heads"},
  ariaLabel: `Running proportion of heads after ${flips.length} coin flips`,
  marks: [
    Plot.ruleY([0.5], {stroke: "#5f6368", strokeDasharray: "6 6"}),
    Plot.line(running, {x: "flip", y: "prop", stroke: "#1a73e8", strokeWidth: 3})
  ]
})
```

::: {aria-live="polite"}
Flips: ${flips.length}. Proportion of heads: **${flips.length ? d3.mean(flips).toFixed(3) : "none yet"}**
:::
''', head=L('The law of large numbers'), deck_title='The law of large numbers',
  say='Press Play to start a loop. The loop adds one flip, waits, and repeats until you press Pause.',
  new=[('Inputs.button([["Play", () => true], ["Pause", () => false]])', 'Two buttons that set one value: <code>true</code> or <code>false</code>.'), ('mutable flips = []', 'A value that other chunks are allowed to change.'), ('while (play) { ... yield; }', 'A loop that runs while <code>play</code> is <code>true</code>.'), ('await Promises.delay(40)', 'Wait 40 milliseconds between steps.')],
  note='Nothing moves until someone presses Play, and Pause stops it. Accessibility rules require a way to pause anything that moves.')

deck('15-link', 'Two views, one control', r'''
## Density and cumulative probability

```{ojs}
jstat = require("jstat@1.9.6")
viewof x = Inputs.range([-3.5, 3.5], {value: 1, step: 0.05, label: "x"})
grid = d3.range(-4, 4.01, 0.02)
```

:::: {.columns}
::: {.column width="50%"}
```{ojs}
Plot.plot({
  width: 470, height: 330, style: {fontSize: "16px"},
  x: {label: "x"}, y: {label: "Density f(x)"},
  ariaLabel: `Normal density with the area to the left of ${x} shaded`,
  marks: [
    Plot.areaY(grid.filter(d => d <= x), {x: d => d, y: d => jstat.normal.pdf(d, 0, 1), fill: "#1a73e8", fillOpacity: 0.35}),
    Plot.line(grid, {x: d => d, y: d => jstat.normal.pdf(d, 0, 1), stroke: "#1a73e8", strokeWidth: 3}),
    Plot.ruleY([0])
  ]
})
```
:::
::: {.column width="50%"}
```{ojs}
Plot.plot({
  width: 470, height: 330, style: {fontSize: "16px"},
  x: {label: "x"}, y: {label: "Probability F(x)", domain: [0, 1]},
  ariaLabel: `Normal cumulative distribution function with a point at ${x}`,
  marks: [
    Plot.line(grid, {x: d => d, y: d => jstat.normal.cdf(d, 0, 1), stroke: "#1a73e8", strokeWidth: 3}),
    Plot.ruleX([x], {y2: jstat.normal.cdf(x, 0, 1), stroke: "#5f6368"}),
    Plot.dot([x], {x: d => d, y: d => jstat.normal.cdf(d, 0, 1), r: 8, fill: "#e8710a"}),
    Plot.ruleY([0])
  ]
})
```
:::
::::

::: {aria-live="polite"}
The shaded area on the left is the height on the right: **${jstat.normal.cdf(x, 0, 1).toFixed(3)}**
:::
''', head=L('Two views of one distribution'), deck_title='Two views of one distribution',
  say='Two plots read the same slider, so they always agree.',
  new=[(':::: {.columns}', 'The layout from before. Each column holds a plot.'), ('width: 470', 'Half-width plots.'), ('Plot.dot([x], ...)', 'One point that moves.')])

deck('16-rdata', 'Use your R data', r'''
## Fit a line by eye

```{r}
ojs_define(cars = mtcars[, c("wt", "mpg")])
```

```{ojs}
data = transpose(cars)
viewof b0 = Inputs.range([20, 50], {value: 30, step: 0.5, label: "Intercept"})
viewof b1 = Inputs.range([-10, 0], {value: -3, step: 0.1, label: "Slope"})
```

```{ojs}
Plot.plot({
  width: 950, height: 340, style: {fontSize: "18px"},
  x: {label: "Weight (1000 lb)"}, y: {label: "Miles per gallon", domain: [5, 40]},
  ariaLabel: `Scatterplot of weight and miles per gallon with the line ${b0} + ${b1} x and its residuals`,
  marks: [
    Plot.link(data, {x1: "wt", x2: "wt", y1: "mpg", y2: d => b0 + b1 * d.wt, stroke: "#5f6368"}),
    Plot.dot(data, {x: "wt", y: "mpg", r: 6, fill: "#1a73e8"}),
    Plot.line([1.4, 5.6], {x: d => d, y: d => b0 + b1 * d, stroke: "#e8710a", strokeWidth: 4})
  ]
})
```

::: {aria-live="polite"}
Sum of squared errors: **${d3.sum(data, d => (d.mpg - b0 - b1 * d.wt) ** 2).toFixed(1)}**. Least squares reaches 278.3.
:::
''', head=L('Least squares'), deck_title='Least squares',
  say='Prepare data in R. Hand it to the browser in one line.',
  new=[('ojs_define(cars = ...)', 'In an R chunk: send a data frame to the browser.'), ('transpose(cars)', 'In an ojs chunk: turn it into rows.'), ('x: "wt"', 'Name a column, as in <code>aes(x = wt)</code>.'), ('d => b0 + b1 * d.wt', 'Compute from a row: <code>d.wt</code> is that row’s weight.')])

deck('17-check', 'Guess, then check', r'''
## Your turn

A sample of n = 64 comes from a population with σ = 16.

What is the standard error of the mean?

```{ojs}
viewof guess = Inputs.text({label: "Your answer", placeholder: "Type a number"})
viewof show = Inputs.button([["Show the answer", () => true], ["Hide it", () => false]], {value: false})
```

```{ojs}
feedback = Number(guess) === 2 ? "Correct." : "Divide σ by the square root of n: 16 / 8 = 2."
md`${show ? "**The answer is 2.** " + feedback : "Type an answer first. Then press Show the answer."}`
```
''', head=L('Check your understanding'), deck_title='Check your understanding',
  say='Ask before you tell. The answer stays hidden until someone presses Show the answer.',
  new=[('Inputs.text(...)', 'A box to type in.'), ('Inputs.button([["Show the answer", () => true], ["Hide it", () => false]], ...)', 'Two buttons that set one value: <code>true</code> or <code>false</code>.'), ('Number(guess)', 'Turn what was typed into a number, like <code>as.numeric</code>.'), ('test ? a : b', 'Like <code>ifelse(test, a, b)</code>.')])

deck('18-steps', 'Step through an algorithm', r'''
## Newton's method finds the maximum

```{ojs}
viewof k = Inputs.button(
  [["Next step", v => v + 1], ["Start again", () => 0]],
  {value: 0, label: "Newton's method"}
)
```

```{ojs}
S = 30    // 10 Poisson counts that add up to 30
m = 10    // number of counts
loglik = lam => S * Math.log(lam) - m * lam
path = {
  const p = [0.8];   // starting value
  for (let i = 0; i < k; i++) {
    const l = p[i];
    p.push(l + (S / l - m) / (S / l ** 2));   // l minus first derivative over second derivative
  }
  return p;
}
```

```{ojs}
Plot.plot({
  width: 950, height: 340, style: {fontSize: "18px"},
  x: {label: "λ", domain: [0.5, 5]}, y: {label: "Log-likelihood (up to a constant)"},
  ariaLabel: `Poisson log-likelihood curve with ${k} Newton steps marked`,
  marks: [
    Plot.line(d3.range(0.5, 5.01, 0.02), {x: d => d, y: loglik, stroke: "#1a73e8", strokeWidth: 3}),
    Plot.dot(path, {x: d => d, y: loglik, r: 9, fill: "#e8710a"}),
    Plot.text(path, {x: d => d, y: loglik, text: (d, i) => String(i), dy: -20, fontSize: 18})
  ]
})
```

::: {aria-live="polite"}
Step ${k}: λ = **${path[k].toFixed(4)}**. The maximum is at 3.
:::
''', head=L("Newton's method"), deck_title="Newton's method",
  say='The same counter idea. Each click runs the algorithm one step further.',
  new=[('for (let i = 0; i < k; i++) { ... }', 'A loop, like <code>for (i in 1:k)</code>.'), ('p.push(value)', 'Add to the end of a vector, like <code>c(p, value)</code>.'), ('Plot.text(...)', 'Labels on a plot.')])

deck('19-ronly', 'A slider with R only', r'''
## A slider made in R

```{r}
library(plotly)

d <- expand.grid(x = seq(-6, 6, 0.1), sd = seq(0.5, 3, 0.25))
d$y <- dnorm(d$x, 0, d$sd)

plot_ly(d, x = ~x, y = ~y, frame = ~sd, type = "scatter", mode = "lines",
        line = list(color = "#1a73e8", width = 4)) |>
  layout(yaxis = list(title = "Density", range = c(0, 0.85)), font = list(size = 18)) |>
  animation_opts(frame = 0, transition = 0) |>
  animation_slider(currentvalue = list(prefix = "SD = "))
```
''', deck_title='The normal curve',
  say='No JavaScript. R draws one curve for every slider position, and the slide flips between them.',
  new=[('frame = ~sd', 'One frame for each value of <code>sd</code>.'), ('animation_slider(...)', 'The slider that moves between frames.'), ('animation_opts(frame = 0, transition = 0)', 'Switch at once, with no animation.')],
  note='This works without the internet. It only shows what R computed in advance, so it cannot draw new random samples.')

deck('20-access', 'Slides everyone can use', r'''
## Say what the plot shows

```{ojs}
jstat = require("jstat@1.9.6")
viewof df = Inputs.range([1, 30], {value: 3, step: 1, label: "Degrees of freedom"})
```

```{ojs}
grid = d3.range(-5, 5.01, 0.05)
Plot.plot({
  width: 950, height: 340, style: {fontSize: "18px"},
  x: {label: "x"}, y: {label: "Density"},
  ariaLabel: `t density with ${df} degrees of freedom, drawn over the standard normal density`,
  ariaDescription: "The t curve is solid. The normal curve is dashed. With more degrees of freedom the two curves come together.",
  marks: [
    Plot.line(grid, {x: d => d, y: d => jstat.normal.pdf(d, 0, 1), stroke: "#5f6368", strokeWidth: 3, strokeDasharray: "8 6"}),
    Plot.line(grid, {x: d => d, y: d => jstat.studentt.pdf(d, df), stroke: "#1a73e8", strokeWidth: 4}),
    Plot.text([[2.6, 0.34]], {text: ["solid: t"], fontSize: 18, textAnchor: "start"}),
    Plot.text([[2.6, 0.30]], {text: ["dashed: normal"], fontSize: 18, textAnchor: "start"}),
    Plot.ruleY([0])
  ]
})
```

::: {aria-live="polite"}
With ${df} degrees of freedom, P(T > 2) = **${(1 - jstat.studentt.cdf(2, df)).toFixed(3)}**. For the normal curve it is 0.023.
:::
''', head='''---
title: "The t distribution"
lang: en
format:
  revealjs:
    axe:
      output: document
    include-in-header:
      text: |
        <style>
        .reveal form[class*="oi-"] { --label-width: 9em; --input-width: 18em; font-size: 0.7em; }
        .reveal form[class*="oi-"] button { white-space: nowrap; }
        </style>
execute:
  echo: false
---
''', deck_title='The t distribution', kind='extra',
  say='', new=[])

deck('starter', 'Starter deck', r'''
## A slide with text

- One idea
- Then the next

::: {.key}
The line they should remember.
:::

## A slide with math

$$
\bar{x} \pm z^{*} \, \frac{\sigma}{\sqrt{n}}
$$

## A slide with a slider

```{ojs}
jstat = require("jstat@1.9.6")
viewof sigma = Inputs.range([0.5, 3], {value: 1, step: 0.1, label: "SD σ"})
```

```{ojs}
Plot.plot({
  width: 950, height: 360, style: {fontSize: "18px"},
  x: {label: "x"}, y: {label: "Density", domain: [0, 0.85]},
  ariaLabel: `Normal density curve with standard deviation ${sigma}`,
  marks: [
    Plot.line(d3.range(-8, 8.05, 0.05), {x: d => d, y: d => jstat.normal.pdf(d, 0, sigma), stroke: "#1a73e8", strokeWidth: 3}),
    Plot.ruleY([0])
  ]
})
```

::: {aria-live="polite"}
About 95% of values fall between ${(-1.96 * sigma).toFixed(1)} and ${(1.96 * sigma).toFixed(1)}.
:::
''', head='''---
title: "Your title"
subtitle: "Course, week"
author: "Your Name"
lang: en
format:
  revealjs:
    theme: [default, clean.scss]
    slide-number: true
    include-in-header:
      text: |
        <style>
        .reveal form[class*="oi-"] { --label-width: 9em; --input-width: 18em; font-size: 0.7em; }
        .reveal form[class*="oi-"] button { white-space: nowrap; }
        </style>
execute:
  echo: false
---
''', deck_title='Your title', kind='extra', poster=3, say='', new=[])


deck('hero', 'Hero', r'''
## Area under the curve

```{ojs}
jstat = require("jstat@1.9.6")
viewof z = Inputs.range([-3.5, 3.5], {value: 1.96, step: 0.01, label: "z"})
```

```{ojs}
grid = d3.range(-4, 4.01, 0.02)
Plot.plot({
  width: 950, height: 370, style: {fontSize: "18px"},
  x: {label: "z"}, y: {label: "Density"},
  ariaLabel: `Standard normal curve. The area to the left of ${z} is shaded.`,
  marks: [
    Plot.areaY(grid.filter(d => d <= z), {x: d => d, y: d => jstat.normal.pdf(d, 0, 1), fill: "#1a73e8", fillOpacity: 0.35}),
    Plot.line(grid, {x: d => d, y: d => jstat.normal.pdf(d, 0, 1), stroke: "#1a73e8", strokeWidth: 3}),
    Plot.ruleX([z], {stroke: "#202124", strokeWidth: 2}),
    Plot.ruleY([0])
  ]
})
```

::: {aria-live="polite"}
P(Z ≤ ${z.toFixed(2)}) = **${jstat.normal.cdf(z, 0, 1).toFixed(4)}**
:::
''', head=L('Normal probabilities').replace('title: "Normal probabilities"', 'pagetitle: "Normal probabilities"'), deck_title='Normal probabilities', kind='extra', poster=0, say='', new=[])

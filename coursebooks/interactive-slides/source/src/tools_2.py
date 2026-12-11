"""New tools, batch 2: sampling, confidence intervals, and tests."""
from tools_1 import tool, cols, FMTP, LOGFACT, DBINOM

# ---------------------------------------------------------------- sampling
tool('clt', 'sampling', 'Sample means from any population', 'The central limit theorem', 'Pick a population and a sample size. The means pile up in a bell.', r'''
## Sample means from any population

```{ojs}
jstat = require("jstat@1.9.6")
viewof shape = Inputs.radio(["Bell-shaped", "Flat", "Skewed right", "Two humps"], {value: "Skewed right", label: "Population"})
viewof n = Inputs.range([1, 100], {value: 5, step: 1, label: "Sample size n"})
viewof seed = Inputs.button("New samples", {value: 1, reduce: v => v + 1})
```

```{ojs}
pop = ({
  "Bell-shaped": {mu: 50, sigma: 10, hi: 100, draw: r => d3.randomNormal.source(r)(50, 10), pdf: x => jstat.normal.pdf(x, 50, 10)},
  "Flat": {mu: 50, sigma: 100 / Math.sqrt(12), hi: 100, draw: r => d3.randomUniform.source(r)(0, 100), pdf: x => x >= 0 && x <= 100 ? 0.01 : 0},
  "Skewed right": {mu: 50, sigma: 50, hi: 250, draw: r => d3.randomExponential.source(r)(1 / 50), pdf: x => x < 0 ? 0 : Math.exp(-x / 50) / 50},
  "Two humps": {mu: 50, sigma: Math.sqrt(425), hi: 100, draw: r => { const a = d3.randomNormal.source(r)(30, 5), b = d3.randomNormal.source(r)(70, 5); return () => r() < 0.5 ? a() : b(); }, pdf: x => 0.5 * jstat.normal.pdf(x, 30, 5) + 0.5 * jstat.normal.pdf(x, 70, 5)}
})[shape]
means = {
  const r = d3.randomLcg(seed), draw = pop.draw(r);
  return Array.from({length: 2000}, () => d3.mean(Array.from({length: n}, draw)));
}
se = pop.sigma / Math.sqrt(n)
dom = [Math.max(0, pop.mu - 4.5 * se), Math.min(pop.hi, pop.mu + 4.5 * se)]
bins = d3.bin().domain(dom).thresholds(d3.range(41).map(i => dom[0] + (dom[1] - dom[0]) * i / 40))(means)
```

:::: {.columns}
::: {.column width="45%"}
```{ojs}
Plot.plot({
  width: 470, height: 220, style: {fontSize: "18px"},
  x: {label: "One value", domain: [0, pop.hi]}, y: {label: "Population", ticks: []},
  ariaLabel: `${shape} population with mean 50`,
  marks: [
    Plot.areaY(d3.range(0, pop.hi + 0.01, pop.hi / 400), {x: d => d, y: pop.pdf, fill: "#e8f0fe", stroke: "#5f6368", strokeWidth: 2, curve: "step"}),
    Plot.ruleY([0])
  ]
})
```
:::
::: {.column width="55%"}
```{ojs}
Plot.plot({
  width: 560, height: 220, style: {fontSize: "18px"},
  x: {label: `Mean of ${n}`, domain: dom}, y: {label: "Sample means", ticks: []},
  ariaLabel: `Histogram of 2000 simulated sample means for samples of ${n}, with a normal curve`,
  marks: [
    Plot.rectY(bins, {x1: "x0", x2: "x1", y: d => d.length / 2000 / (d.x1 - d.x0), fill: "#1a73e8", inset: 0.5}),
    Plot.line(d3.range(dom[0], dom[1], (dom[1] - dom[0]) / 300), {x: d => d, y: d => jstat.normal.pdf(d, pop.mu, se), stroke: "#e8710a", strokeWidth: 3}),
    Plot.ruleY([0])
  ]
})
```
:::
::::

::: {aria-live="polite"}
2,000 simulated samples. Mean of the sample means: **${d3.mean(means).toFixed(2)}** (population: 50). Their SD: **${d3.deviation(means).toFixed(2)}** (σ/√n = ${se.toFixed(2)}).
:::
''')

tool('sample-proportions', 'sampling', 'How sample proportions vary', 'Sample proportions', 'Set the true proportion and the sample size. See every possible sample proportion and its chance.', r'''
## How sample proportions vary

```{ojs}
jstat = require("jstat@1.9.6")
viewof p = Inputs.range([0.01, 0.99], {value: 0.3, step: 0.01, label: "True proportion p"})
viewof n = Inputs.range([5, 200], {value: 20, step: 1, label: "Sample size n"})
```

```{ojs}
''' + DBINOM + r'''
se = Math.sqrt(p * (1 - p) / n)
bars = d3.range(n + 1).map(k => ({x: k / n, prob: dbinom(k, n, p)}))
Plot.plot({
  width: 950, height: 230, style: {fontSize: "18px"},
  x: {label: "Sample proportion p̂", domain: [0, 1]}, y: {label: "Probability"},
  ariaLabel: `Exact distribution of the sample proportion for p = ${p.toFixed(2)} and n = ${n}, with a normal curve`,
  marks: [
    Plot.rectY(bars, {x1: d => d.x - 0.4 / n, x2: d => d.x + 0.4 / n, y: "prob", fill: "#1a73e8"}),
    Plot.line(d3.range(0, 1.0001, 0.002), {x: d => d, y: d => jstat.normal.pdf(d, p, se) / n, stroke: "#e8710a", strokeWidth: 3}),
    Plot.ruleY([0])
  ]
})
```

::: {aria-live="polite"}
SD of p̂ = √(p(1 − p)/n) = **${se.toFixed(4)}**. np = ${(n * p).toFixed(1)} and n(1 − p) = ${(n * (1 - p)).toFixed(1)}. The orange normal curve fits well when both are at least 10, a common rule of thumb.

<small>Bars are exact binomial chances, not a simulation.</small>
:::
''')

# ---------------------------------------------------------------- confidence intervals
tool('margin-of-error', 'intervals', 'Margin of error and sample size', 'Margin of error', 'Change the sample size and confidence. Quadruple the sample to halve the margin.', r'''
## Margin of error and sample size

''' + cols(r'''
```{ojs}
jstat = require("jstat@1.9.6")
viewof n = Inputs.range([10, 3000], {value: 1000, step: 10, label: "Sample size n"})
viewof phat = Inputs.range([0.05, 0.95], {value: 0.5, step: 0.01, label: "Sample p̂"})
viewof conf = Inputs.range([80, 99.9], {value: 95, step: 0.1, label: "Confidence %"})
```
''', r'''
```{ojs}
zstar = jstat.normal.inv(1 - (1 - conf / 100) / 2, 0, 1)
me = n => 100 * zstar * Math.sqrt(phat * (1 - phat) / n)
Plot.plot({
  width: 560, height: 330, style: {fontSize: "18px"},
  x: {label: "Sample size n", type: "log", domain: [10, 3000]}, y: {label: "Margin of error (points)", domain: [0, 40]},
  ariaLabel: `Margin of error against sample size. At n = ${n} it is ${me(n).toFixed(1)} percentage points.`,
  marks: [
    Plot.line(d3.range(1, 3.4772, 0.005).map(e => 10 ** e), {x: d => d, y: me, stroke: "#1a73e8", strokeWidth: 3}),
    Plot.dot([n], {x: d => d, y: me, r: 9, fill: "#e8710a"}),
    Plot.ruleY([0])
  ]
})
```
''') + r'''

::: {aria-live="polite"}
Margin of error: ± **${me(n).toFixed(1)}** percentage points (critical value ${zstar.toFixed(3)}). With 4 times the sample, n = ${4 * n}: ± ${me(4 * n).toFixed(1)}.

<small>Margin = critical value × √(p̂(1 − p̂)/n), shown in percentage points.</small>
:::
''')

tool('z-vs-t', 'intervals', 'Why small samples need t, not z', 'z or t?', 'Slide the sample size down. The z interval stops covering 95% of the time.', r'''
## Why small samples need t, not z

''' + cols(r'''
```{ojs}
jstat = require("jstat@1.9.6")
viewof n = Inputs.range([2, 50], {value: 5, step: 1, label: "Sample size n"})
viewof conf = Inputs.range([80, 99], {value: 95, step: 1, label: "Confidence %"})
```
''', r'''
```{ojs}
zstar = jstat.normal.inv(1 - (1 - conf / 100) / 2, 0, 1)
cover = n => 100 * (2 * jstat.studentt.cdf(zstar, n - 1) - 1)
Plot.plot({
  width: 560, height: 360, style: {fontSize: "18px"},
  x: {label: "Sample size n", domain: [2, 50]}, y: {label: "Actual coverage (%)", domain: [conf - 30, 100]},
  ariaLabel: `Coverage of the z interval against sample size. At n = ${n} it is ${cover(n).toFixed(1)} percent. The t interval stays at ${conf} percent.`,
  marks: [
    Plot.ruleY([conf], {stroke: "#e8710a", strokeWidth: 3, strokeDasharray: "8 6"}),
    Plot.line(d3.range(2, 51), {x: d => d, y: cover, stroke: "#1a73e8", strokeWidth: 3, clip: true}),
    Plot.dot([n], {x: d => d, y: cover, r: 9, fill: "#1a73e8"})
  ]
})
```
''') + r'''

::: {aria-live="polite"}
With n = ${n}, the z interval (normal critical value, sample SD) catches the true mean **${cover(n).toFixed(1)}%** of the time. The t interval (dashed line) catches it **${conf}%** of the time.

<small>Exact values for normal data, not a simulation.</small>
:::
''')

# ---------------------------------------------------------------- tests
SLEEP = '[6.2, 7.1, 5.8, 6.9, 7.4, 6.5, 8.0, 5.9, 6.8, 7.2, 6.1, 7.7, 6.6, 7.0, 6.4]'
tool('one-sample-t', 'tests', 'One-sample t test', 'One-sample t test', 'Move the null mean. Watch t, the p-value and the shaded tail change together.', r'''
## One-sample t test

''' + cols(r'''
```{ojs}
jstat = require("jstat@1.9.6")
viewof mu0 = Inputs.range([5, 9], {value: 7, step: 0.05, label: "Null mean μ₀"})
viewof alt = Inputs.radio(["μ ≠ μ₀", "μ < μ₀", "μ > μ₀"], {value: "μ ≠ μ₀", label: "Alternative"})
```

```{ojs}
x = ''' + SLEEP + r'''
n = x.length
xbar = d3.mean(x)
s = d3.deviation(x)
Plot.plot({
  width: 440, height: 150, style: {fontSize: "18px"},
  x: {label: "Hours of sleep", domain: [5, 9]}, y: {axis: null},
  ariaLabel: `Dot plot of ${n} values. Mean ${xbar.toFixed(2)}. Null mean ${mu0}.`,
  marks: [
    Plot.dot(x, Plot.dodgeY({x: d => d, r: 7, fill: "#1a73e8"})),
    Plot.ruleX([xbar], {stroke: "#174ea6", strokeWidth: 3}),
    Plot.ruleX([mu0], {stroke: "#e8710a", strokeWidth: 3, strokeDasharray: "6 4"})
  ]
})
```
''', r'''
```{ojs}
''' + FMTP + r'''
df = n - 1
tstat = (xbar - mu0) / (s / Math.sqrt(n))
F = v => jstat.studentt.cdf(v, df)
pval = alt === "μ ≠ μ₀" ? (tstat === 0 ? 1 : 2 * F(-Math.abs(tstat))) : alt === "μ < μ₀" ? F(tstat) : 1 - F(tstat)
shade = alt === "μ ≠ μ₀" ? v => Math.abs(v) >= Math.abs(tstat) : alt === "μ < μ₀" ? v => v <= tstat : v => v >= tstat
tcrit = jstat.studentt.inv(0.975, df)
ci = [xbar - tcrit * s / Math.sqrt(n), xbar + tcrit * s / Math.sqrt(n)]
grid = d3.range(-6, 6.001, 0.02)
Plot.plot({
  width: 560, height: 330, style: {fontSize: "18px"},
  x: {label: "t", domain: [-6, 6]}, y: {label: "Density"},
  ariaLabel: `t curve with ${df} degrees of freedom. The observed t is ${tstat.toFixed(2)}; the p-value area is shaded.`,
  marks: [
    Plot.areaY(grid, {x: d => d, y: d => shade(d) ? jstat.studentt.pdf(d, df) : 0, fill: "#1a73e8", fillOpacity: 0.4}),
    Plot.line(grid, {x: d => d, y: d => jstat.studentt.pdf(d, df), stroke: "#1a73e8", strokeWidth: 3}),
    Plot.ruleX([Math.max(-6, Math.min(6, tstat))], {stroke: "#202124", strokeWidth: 2}),
    Plot.ruleY([0])
  ]
})
```
''') + r'''

::: {aria-live="polite"}
x̄ = ${xbar.toFixed(3)}, s = ${s.toFixed(3)}, n = ${n}. t = **${tstat.toFixed(3)}** on ${df} df. p-value ${ptext(pval)}. 95% CI for μ: (${ci[0].toFixed(3)}, ${ci[1].toFixed(3)}).

<small>In R: <code>t.test(x, mu = ${mu0}, alternative = "${({"μ ≠ μ₀": "two.sided", "μ < μ₀": "less", "μ > μ₀": "greater"})[alt]}")</code>. Made-up data: hours of sleep for 15 students.</small>
:::
''')

GA = '[512, 480, 455, 530, 498, 470, 541, 465, 503, 489, 520, 476]'
GB = '[468, 452, 497, 431, 475, 444, 488, 459, 421, 480]'
tool('two-sample-t', 'tests', 'Two-sample t test (Welch)', 'Two-sample t test', 'Shift one group. The gap, the t statistic and the p-value move together.', r'''
## Two-sample t test (Welch)

```{ojs}
jstat = require("jstat@1.9.6")
viewof shift = Inputs.range([-60, 60], {value: 0, step: 1, label: "Shift group B by"})
a = ''' + GA + r'''
b = ''' + GB + r'''.map(v => v + shift)
''' + FMTP + r'''
va = d3.variance(a) / a.length
vb = d3.variance(b) / b.length
tstat = (d3.mean(a) - d3.mean(b)) / Math.sqrt(va + vb)
df = (va + vb) ** 2 / (va ** 2 / (a.length - 1) + vb ** 2 / (b.length - 1))
pval = tstat === 0 ? 1 : 2 * jstat.studentt.cdf(-Math.abs(tstat), df)
pts = [...a.map(v => ({group: "A", v})), ...b.map(v => ({group: "B", v}))]
```

```{ojs}
Plot.plot({
  width: 950, height: 260, style: {fontSize: "18px"}, marginLeft: 60,
  x: {label: "Reaction time (ms)", domain: [360, 600]}, y: {label: null, domain: ["A", "B"]},
  ariaLabel: `Dot plots of group A, mean ${d3.mean(a).toFixed(1)}, and group B, mean ${d3.mean(b).toFixed(1)}`,
  marks: [
    Plot.dot(pts, {x: "v", y: "group", r: 8, fill: d => d.group === "A" ? "#1a73e8" : "#e8710a", fillOpacity: 0.8}),
    Plot.tickX([{group: "A", v: d3.mean(a)}, {group: "B", v: d3.mean(b)}], {x: "v", y: "group", stroke: "#202124", strokeWidth: 4})
  ]
})
```

::: {aria-live="polite"}
Means: A ${d3.mean(a).toFixed(1)}, B ${d3.mean(b).toFixed(1)}. Welch t = **${tstat.toFixed(3)}** on ${df.toFixed(2)} df. p-value ${ptext(pval)}.

<small>In R: `t.test(a, b)` (R uses Welch by default). Made-up data. The black tick marks each mean.</small>
:::
''')

tool('many-tests', 'tests', 'Many tests and false alarms', 'Many tests', 'Run more tests. False alarms pile up unless you adjust.', r'''
## Many tests and false alarms

''' + cols(r'''
```{ojs}
viewof m = Inputs.range([1, 100], {value: 20, step: 1, label: "Number of tests"})
viewof alpha = Inputs.range([0.01, 0.1], {value: 0.05, step: 0.01, label: "α per test"})
```
''', r'''
```{ojs}
raw = m => 1 - (1 - alpha) ** m
bonf = m => 1 - (1 - alpha / m) ** m
Plot.plot({
  width: 560, height: 360, style: {fontSize: "18px"},
  x: {label: "Number of tests", domain: [1, 100]}, y: {label: "Chance of a false alarm (%)", domain: [0, 100], percent: true},
  ariaLabel: `Chance of at least one false positive. Unadjusted at ${m} tests: ${(100 * raw(m)).toFixed(1)} percent. Bonferroni: ${(100 * bonf(m)).toFixed(1)} percent.`,
  marks: [
    Plot.line(d3.range(1, 101), {x: d => d, y: raw, stroke: "#1a73e8", strokeWidth: 3}),
    Plot.line(d3.range(1, 101), {x: d => d, y: bonf, stroke: "#e8710a", strokeWidth: 3, strokeDasharray: "8 6"}),
    Plot.dot([m], {x: d => d, y: raw, r: 9, fill: "#1a73e8"}),
    Plot.dot([m], {x: d => d, y: bonf, r: 9, fill: "#e8710a", symbol: "square"})
  ]
})
```
''') + r'''

::: {aria-live="polite"}
${m} tests where nothing is going on. Chance of at least one false alarm: **${(100 * raw(m)).toFixed(1)}%** (solid). With Bonferroni, testing each at α/${m} = ${+(alpha / m).toPrecision(3)}: **${(100 * bonf(m)).toFixed(1)}%** (dashed).

<small>Assumes the tests are independent. `p.adjust(p, "bonferroni")` does this in R.</small>
:::
''')

tool('chisq-2x2', 'tests', 'Chi-square test for a 2 × 2 table', 'Chi-square test', 'Type the four counts. See expected counts, X² and the p-value.', r'''
## Chi-square test for a 2 × 2 table

''' + cols(r'''
```{ojs}
jstat = require("jstat@1.9.6")
viewof a = Inputs.range([0, 100], {value: 30, step: 1, label: "New, improved"})
viewof b = Inputs.range([0, 100], {value: 20, step: 1, label: "New, not"})
viewof c = Inputs.range([0, 100], {value: 18, step: 1, label: "Old, improved"})
viewof d = Inputs.range([0, 100], {value: 32, step: 1, label: "Old, not"})
```
''', r'''
```{ojs}
''' + FMTP + r'''
obs = [[a, b], [c, d]]
rows = obs.map(r => r[0] + r[1])
colsum = [a + c, b + d]
N = a + b + c + d
ok = rows.every(v => v > 0) && colsum.every(v => v > 0)
expd = rows.map(r => colsum.map(k => r * k / N))
x2 = ok ? d3.sum([0, 1], i => d3.sum([0, 1], j => (obs[i][j] - expd[i][j]) ** 2 / expd[i][j])) : NaN
pval = ok ? 1 - jstat.chisquare.cdf(x2, 1) : NaN
bars = [{g: "New", p: rows[0] ? a / rows[0] : 0}, {g: "Old", p: rows[1] ? c / rows[1] : 0}]
Plot.plot({
  width: 560, height: 260, style: {fontSize: "18px"}, marginLeft: 60,
  x: {label: "Improved (%)", domain: [0, 100], percent: true}, y: {label: null, domain: ["New", "Old"]},
  ariaLabel: `Percent improved: new ${(100 * bars[0].p).toFixed(0)} percent, old ${(100 * bars[1].p).toFixed(0)} percent`,
  marks: [
    Plot.barX(bars, {y: "g", x: 1, fill: "#e8f0fe", stroke: "#5f6368"}),
    Plot.barX(bars, {y: "g", x: "p", fill: "#1a73e8"}),
    Plot.text(bars, {y: "g", x: "p", text: d => `${(100 * d.p).toFixed(0)}%`, dx: 8, textAnchor: "start", fontSize: 20, fill: "#202124"})
  ]
})
```
''') + r'''

::: {aria-live="polite"}
${ok ? `Expected counts: ${expd.flat().map(v => v.toFixed(1)).join(", ")}. X² = **${x2.toFixed(3)}** on 1 df. p-value ${ptext(pval)}.${d3.min(expd.flat()) < 5 ? " Some expected counts are below 5, so this p-value is rough." : ""}` : "Each row and each column needs at least one count."}

<small>In R: <code>chisq.test(matrix(c(${a}, ${b}, ${c}, ${d}), nrow = 2, byrow = TRUE), correct = FALSE)</code></small>
:::
''')

RAW = '[[-1.2, 0.4, 1.5, -0.3, 0.8, -1.9, 0.2, 0.5], [0.9, -0.6, -1.4, 1.1, 0.3, -0.2, 1.7, -1.8], [-0.5, 1.3, -1.1, 0.6, -0.9, 1.6, -0.4, 0.2]]'
tool('anova', 'tests', 'One-way ANOVA: between versus within', 'One-way ANOVA', 'Pull the group means apart, or add noise inside the groups. F compares the two.', r'''
## One-way ANOVA

''' + cols(r'''
```{ojs}
jstat = require("jstat@1.9.6")
viewof gap = Inputs.range([0, 5], {value: 1, step: 0.1, label: "Gap between means"})
viewof noise = Inputs.range([0.5, 5], {value: 2, step: 0.1, label: "Noise inside groups"})
```

```{ojs}
''' + FMTP + r'''
raw = ''' + RAW + r'''
std = r => r.map(v => (v - d3.mean(r)) / d3.deviation(r))
groups = ["A", "B", "C"]
pts = raw.flatMap((r, g) => std(r).map(e => ({g: groups[g], y: 10 + (g - 1) * gap + noise * e})))
k = 3
N = pts.length
grand = d3.mean(pts, d => d.y)
gm = d3.rollup(pts, v => d3.mean(v, d => d.y), d => d.g)
ssb = d3.sum(pts, d => (gm.get(d.g) - grand) ** 2)
ssw = d3.sum(pts, d => (d.y - gm.get(d.g)) ** 2)
fstat = (ssb / (k - 1)) / (ssw / (N - k))
pval = 1 - jstat.centralF.cdf(fstat, k - 1, N - k)
```
''', r'''
```{ojs}
Plot.plot({
  width: 560, height: 320, style: {fontSize: "18px"},
  x: {label: null, domain: [-0.6, 2.6], ticks: [0, 1, 2], tickFormat: i => groups[i]}, y: {label: "Value", domain: [-6, 26]},
  ariaLabel: `Three groups of 8 values with means ${groups.map(g => gm.get(g).toFixed(1)).join(", ")}`,
  marks: [
    Plot.dot(pts, {x: (d, i) => groups.indexOf(d.g) + ((i % 8) - 3.5) * 0.06, y: "y", r: 7, fill: "#1a73e8", fillOpacity: 0.75}),
    Plot.ruleY(groups, {x1: (g, i) => i - 0.35, x2: (g, i) => i + 0.35, y: g => gm.get(g), stroke: "#e8710a", strokeWidth: 4}),
    Plot.ruleY([grand], {stroke: "#5f6368", strokeDasharray: "6 4"})
  ]
})
```
''') + r'''

::: {aria-live="polite"}
F = (between-group variation) / (within-group variation) = **${fstat.toFixed(3)}** on ${k - 1} and ${N - k} df. p-value ${ptext(pval)}.

<small>In R: `summary(aov(y ~ group))`. Orange ticks: group means. Dashed: overall mean.</small>
:::
''')

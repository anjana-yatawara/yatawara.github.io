"""New tools, batch 1: describe data, probability, and the normal, t, chi-square and F distributions."""
from decks_a import deck, LIVE, D

def tool(slug, group, title, deck_title, say, body, poster=1, files=None):
    deck('r-' + slug, title, body.strip() + '\n', head=LIVE.format(deck_title), kind='recipe', level=group, deck_title=deck_title, say=say, new=[], poster=poster, files=files or {})

def cols(left, right, third=None, w=44):
    """Controls on the left, the plot on the right. A third argument goes in the right column too (for bivariate-normal it is the right plot)."""
    if third is not None: left, right = left + '\n' + right, third
    return (':::: {.columns}\n::: {.column width="%d%%"}\n' % w) + left.strip() + ('\n:::\n::: {.column width="%d%%"}\n' % (100 - w)) + right.strip() + '\n:::\n::::'

# Shared one-liners. Each tool carries its own copy, so every deck stands alone.
FMTP = 'ptext = v => v < 0.0001 ? "< **0.0001**" : v > 1 - 1e-12 ? "= **1**" : v > 0.9999 ? "> **0.9999**" : `= **${v.toFixed(4)}**`'
LOGFACT = 'logfact = { const t = [0]; for (let i = 1; i <= 1000; i++) t.push(t[i - 1] + Math.log(i)); return t; }'
DBINOM = LOGFACT + '\ndbinom = (k, n, p) => k < 0 || k > n ? 0 : Math.exp(logfact[n] - logfact[k] - logfact[n - k] + k * Math.log(p) + (n - k) * Math.log1p(-p))'
DPOIS = 'dpois = (k, lambda) => k < 0 ? 0 : Math.exp(k * Math.log(lambda) - lambda - logfact[k])'

# ---------------------------------------------------------------- describe data
tool('boxplot', 'describe', 'Boxplot and the five-number summary', 'Boxplots', 'Drag the largest value. Watch it become an outlier.', r'''
## Boxplots and outliers

```{ojs}
viewof top = Inputs.range([21, 60], {value: 25, step: 0.5, label: "Largest value"})
data = [11, 12.5, 13, 14, 15, 15.5, 16, 17, 18, 19, 20.5, top]
fivenum = x => {
  const s = [...x].sort((a, b) => a - b), n = s.length, n4 = Math.floor((n + 3) / 2) / 2;
  return [1, n4, (n + 1) / 2, n + 1 - n4, n].map(d => (s[Math.floor(d) - 1] + s[Math.ceil(d) - 1]) / 2);
}
```

```{ojs}
f = fivenum(data)
iqr = f[3] - f[1]
fence = [f[1] - 1.5 * iqr, f[3] + 1.5 * iqr]
inside = data.filter(d => d >= fence[0] && d <= fence[1])
outliers = data.filter(d => d < fence[0] || d > fence[1])
ends = [d3.min(inside), d3.max(inside)]
Plot.plot({
  width: 950, height: 220, style: {fontSize: "18px"},
  x: {domain: [8, 62], label: "Value"}, y: {axis: null, domain: [-1.1, 0.6]},
  ariaLabel: `Box plot of 12 values. Median ${f[2]}, box from ${f[1]} to ${f[3]}, ${outliers.length} outliers.`,
  marks: [
    Plot.ruleY([0], {x1: ends[0], x2: f[1], stroke: "#202124", strokeWidth: 2}),
    Plot.ruleY([0], {x1: f[3], x2: ends[1], stroke: "#202124", strokeWidth: 2}),
    Plot.rect([0], {x1: f[1], x2: f[3], y1: -0.35, y2: 0.35, fill: "#d2e3fc", stroke: "#174ea6", strokeWidth: 2}),
    Plot.ruleX([f[2]], {y1: -0.35, y2: 0.35, stroke: "#174ea6", strokeWidth: 5}),
    Plot.ruleX(ends, {y1: -0.18, y2: 0.18, stroke: "#202124", strokeWidth: 2}),
    Plot.dot(outliers, {x: d => d, y: 0, r: 10, symbol: "times", stroke: "#e8710a", strokeWidth: 3}),
    Plot.dot(data, {x: d => d, y: -0.8, r: 6, fill: "#1a73e8"})
  ]
})
```

::: {aria-live="polite"}
Five-number summary: ${f.join(", ")}. Outliers (✕): **${outliers.length ? outliers.join(", ") : "none"}**.
:::

Same numbers as `fivenum()` and `boxplot()` in R. An outlier sits more than 1.5 box lengths beyond the box.
''')

tool('sd', 'describe', 'Standard deviation: a typical distance', 'Standard deviation', 'Spread the points out. The standard deviation grows with them.', r'''
## Standard deviation

```{ojs}
viewof spread = Inputs.range([0, 2], {value: 1, step: 0.05, label: "Spread"})
base = [-1.6, -1.1, -0.7, -0.4, -0.1, 0.2, 0.5, 0.9, 1.1, 1.2]
data = base.map((b, i) => ({i, value: 50 + 10 * spread * b}))
m = d3.mean(data, d => d.value)
s = d3.deviation(data, d => d.value)
```

```{ojs}
Plot.plot({
  width: 950, height: 280, style: {fontSize: "18px"},
  x: {domain: [10, 90], label: "Value"}, y: {axis: null, domain: [-1, 10]},
  ariaLabel: `Ten values with mean ${m.toFixed(1)} and standard deviation ${s.toFixed(2)}. A band shows the mean plus or minus one standard deviation.`,
  marks: [
    Plot.rect([0], {x1: m - s, x2: m + s, y1: -0.6, y2: 9.6, fill: "#e8f0fe", stroke: "#5f6368", strokeDasharray: "6 5"}),
    Plot.link(data, {x1: m, x2: "value", y1: "i", y2: "i", stroke: "#5f6368", strokeWidth: 2}),
    Plot.ruleX([m], {stroke: "#e8710a", strokeWidth: 4}),
    Plot.dot(data, {x: "value", y: "i", r: 8, fill: "#1a73e8"})
  ]
})
```

::: {aria-live="polite"}
Mean ${m.toFixed(1)}. Standard deviation **${s.toFixed(2)}**. The shaded band is the mean ± 1 SD.
:::

Like `sd()` in R, this divides by n − 1.
''')

# ---------------------------------------------------------------- probability
tool('expected-value', 'probability', 'Expected value: the balance point', 'Expected value', 'Move the weights. The mean is where the bars would balance.', r'''
## Expected value: the balance point

''' + cols(r'''
```{ojs}
viewof w0 = Inputs.range([0, 10], {value: 1, step: 1, label: "Weight on 0"})
viewof w1 = Inputs.range([0, 10], {value: 3, step: 1, label: "Weight on 1"})
viewof w2 = Inputs.range([0, 10], {value: 4, step: 1, label: "Weight on 2"})
viewof w3 = Inputs.range([0, 10], {value: 1, step: 1, label: "Weight on 3"})
viewof w4 = Inputs.range([0, 10], {value: 1, step: 1, label: "Weight on 4"})
```
''', r'''
```{ojs}
total = w0 + w1 + w2 + w3 + w4
dist = [w0, w1, w2, w3, w4].map((w, x) => ({x, p: total ? w / total : 0}))
mu = d3.sum(dist, d => d.x * d.p)
sd = Math.sqrt(d3.sum(dist, d => (d.x - mu) ** 2 * d.p))
Plot.plot({
  width: 560, height: 360, style: {fontSize: "18px"},
  x: {domain: [-0.6, 4.6], label: "x"}, y: {label: "P(X = x)", domain: [0, 1]},
  ariaLabel: `Probability bars for x from 0 to 4. The expected value is ${mu.toFixed(2)}.`,
  marks: [
    Plot.rectY(dist, {x1: d => d.x - 0.35, x2: d => d.x + 0.35, y: "p", fill: "#1a73e8"}),
    Plot.ruleY([0]),
    total ? Plot.dot([mu], {x: d => d, y: 0, symbol: "triangle", r: 14, fill: "#e8710a", dy: 16}) : null
  ]
})
```
''') + r'''

::: {aria-live="polite"}
${total ? `E(X) = **${mu.toFixed(2)}**, the balance point (triangle). SD = **${sd.toFixed(2)}**.` : "Give at least one value a weight above 0."}
:::
''')

tool('binomial-calc', 'probability', 'Binomial probabilities', 'Binomial probabilities', 'Pick n, p and a question. The bars that count are filled in.', r'''
## Binomial probabilities

''' + cols(r'''
```{ojs}
viewof n = Inputs.range([1, 60], {value: 20, step: 1, label: "Trials n"})
viewof p = Inputs.range([0.01, 0.99], {value: 0.3, step: 0.01, label: "Chance p"})
viewof ask = Inputs.radio(["P(X = a)", "P(X ≤ a)", "P(X ≥ a)", "P(a ≤ X ≤ b)"], {value: "P(X ≤ a)", label: "Find"})
```

```{ojs}
viewof a = Inputs.range([0, n], {value: Math.min(5, n), step: 1, label: "a"})
viewof b = Inputs.range([0, n], {value: Math.min(8, n), step: 1, label: "b", disabled: ask !== "P(a ≤ X ≤ b)"})
```
''', r'''
```{ojs}
''' + DBINOM + '\n' + FMTP + r'''
lo = Math.min(a, b)
hi = Math.max(a, b)
pr = +p.toFixed(2)
hit = ({"P(X = a)": k => k === a, "P(X ≤ a)": k => k <= a, "P(X ≥ a)": k => k >= a, "P(a ≤ X ≤ b)": k => k >= lo && k <= hi})[ask]
bars = d3.range(n + 1).map(k => ({k, prob: dbinom(k, n, p), hit: hit(k)}))
prob = d3.sum(bars.filter(d => d.hit), d => d.prob)
label = ({"P(X = a)": `P(X = ${a})`, "P(X ≤ a)": `P(X ≤ ${a})`, "P(X ≥ a)": `P(X ≥ ${a})`, "P(a ≤ X ≤ b)": `P(${lo} ≤ X ≤ ${hi})`})[ask]
rcode = ({"P(X = a)": `dbinom(${a}, ${n}, ${pr})`, "P(X ≤ a)": `pbinom(${a}, ${n}, ${pr})`, "P(X ≥ a)": `pbinom(${a - 1}, ${n}, ${pr}, lower.tail = FALSE)`, "P(a ≤ X ≤ b)": `pbinom(${hi}, ${n}, ${pr}) - pbinom(${lo - 1}, ${n}, ${pr})`})[ask]
Plot.plot({
  width: 560, height: 340, style: {fontSize: "18px"},
  x: {label: "Number of successes"}, y: {label: "Probability"},
  ariaLabel: `Binomial distribution with n = ${n} and p = ${pr}. The bars counted in ${label} are filled.`,
  marks: [
    Plot.rectY(bars, {x1: d => d.k - 0.4, x2: d => d.k + 0.4, y: "prob", fill: d => d.hit ? "#1a73e8" : "white", stroke: d => d.hit ? "#1a73e8" : "#80868b"}),
    Plot.ruleY([0])
  ]
})
```
''') + r'''

::: {aria-live="polite"}
${label} ${ptext(prob)}. Mean np = ${(n * p).toFixed(2)}, SD = ${Math.sqrt(n * p * (1 - p)).toFixed(3)}.

<small>In R: <code>${rcode}</code></small>
:::
''')

tool('poisson-calc', 'probability', 'Poisson probabilities', 'Poisson probabilities', 'Set the average count λ. Ask for one count, a tail, or a range.', r'''
## Poisson probabilities

''' + cols(r'''
```{ojs}
viewof lambda = Inputs.range([0.1, 20], {value: 4, step: 0.1, label: "Mean λ"})
viewof ask = Inputs.radio(["P(X = a)", "P(X ≤ a)", "P(X ≥ a)", "P(a ≤ X ≤ b)"], {value: "P(X ≥ a)", label: "Find"})
viewof a = Inputs.range([0, 40], {value: 7, step: 1, label: "a"})
```

```{ojs}
viewof b = Inputs.range([0, 40], {value: 10, step: 1, label: "b", disabled: ask !== "P(a ≤ X ≤ b)"})
```
''', r'''
```{ojs}
''' + LOGFACT + '\n' + DPOIS + '\n' + FMTP + r'''
lo = Math.min(a, b)
hi = Math.max(a, b)
lam = +lambda.toFixed(1)
sumP = (from, to) => d3.sum(d3.range(Math.max(0, from), to + 1), k => dpois(k, lambda))
far = Math.ceil(lambda + 40 * Math.sqrt(lambda) + 60)
prob = ({"P(X = a)": dpois(a, lambda), "P(X ≤ a)": sumP(0, a), "P(X ≥ a)": sumP(a, Math.max(a, far)), "P(a ≤ X ≤ b)": sumP(lo, hi)})[ask]
hit = ({"P(X = a)": k => k === a, "P(X ≤ a)": k => k <= a, "P(X ≥ a)": k => k >= a, "P(a ≤ X ≤ b)": k => k >= lo && k <= hi})[ask]
kmax = Math.max(12, Math.ceil(lambda + 5 * Math.sqrt(lambda) + 2))
bars = d3.range(kmax + 1).map(k => ({k, prob: dpois(k, lambda), hit: hit(k)}))
label = ({"P(X = a)": `P(X = ${a})`, "P(X ≤ a)": `P(X ≤ ${a})`, "P(X ≥ a)": `P(X ≥ ${a})`, "P(a ≤ X ≤ b)": `P(${lo} ≤ X ≤ ${hi})`})[ask]
rcode = ({"P(X = a)": `dpois(${a}, ${lam})`, "P(X ≤ a)": `ppois(${a}, ${lam})`, "P(X ≥ a)": `ppois(${a - 1}, ${lam}, lower.tail = FALSE)`, "P(a ≤ X ≤ b)": `ppois(${hi}, ${lam}) - ppois(${lo - 1}, ${lam})`})[ask]
Plot.plot({
  width: 560, height: 340, style: {fontSize: "18px"},
  x: {label: "Count"}, y: {label: "Probability"},
  ariaLabel: `Poisson distribution with mean ${lam}. The bars counted in ${label} are filled.`,
  marks: [
    Plot.rectY(bars, {x1: d => d.k - 0.4, x2: d => d.k + 0.4, y: "prob", fill: d => d.hit ? "#1a73e8" : "white", stroke: d => d.hit ? "#1a73e8" : "#80868b"}),
    Plot.ruleY([0])
  ]
})
```
''') + r'''

::: {aria-live="polite"}
${label} ${ptext(prob)}. Mean and variance are both λ = ${lam}.

<small>In R: <code>${rcode}</code></small>
:::
''')

tool('poisson-approx', 'probability', 'When a Poisson approximates a binomial', 'Poisson approximation', 'Many trials, small chance: the binomial and the Poisson agree.', r'''
## Poisson approximation

```{ojs}
viewof n = Inputs.range([5, 500], {value: 50, step: 5, label: "Trials n"})
viewof p = Inputs.range([0.002, 0.3], {value: 0.04, step: 0.002, label: "Chance p"})
```

```{ojs}
''' + DBINOM + '\n' + DPOIS + r'''
lambda = n * p
kmin = Math.max(0, Math.floor(lambda - 5 * Math.sqrt(lambda) - 2))
kmax = Math.min(n, Math.max(8, Math.ceil(lambda + 5 * Math.sqrt(lambda) + 2)))
rows = d3.range(kmin, kmax + 1).map(k => ({k, binom: dbinom(k, n, p), pois: dpois(k, lambda)}))
gap = d3.max(d3.range(n + 60), k => Math.abs(dbinom(k, n, p) - dpois(k, lambda)))
Plot.plot({
  width: 950, height: 280, style: {fontSize: "18px"},
  x: {label: "Number of successes"}, y: {label: "Probability"},
  ariaLabel: `Binomial with n = ${n} and p = ${+p.toFixed(3)} beside a Poisson with mean ${lambda.toFixed(2)}`,
  marks: [
    Plot.rectY(rows, {x1: d => d.k - 0.42, x2: d => d.k, y: "binom", fill: "#1a73e8"}),
    Plot.rectY(rows, {x1: d => d.k, x2: d => d.k + 0.42, y: "pois", fill: "white", stroke: "#e8710a", strokeWidth: 2}),
    Plot.ruleY([0])
  ]
})
```

::: {aria-live="polite"}
Filled bars: binomial. Outlined bars: Poisson with λ = np = ${lambda.toFixed(2)}. Largest difference between them: **${gap.toFixed(4)}**.
:::
''')

tool('dice', 'probability', 'Sums of dice and the bell curve', 'Sums of dice', 'Add dice. The exact distribution of the sum turns into a bell.', r'''
## Sums of dice and the bell curve

```{ojs}
jstat = require("jstat@1.9.6")
viewof dice = Inputs.range([1, 10], {value: 2, step: 1, label: "Number of dice"})
```

```{ojs}
dist = {
  let d = [1];
  for (let i = 0; i < dice; i++) {
    const next = Array(d.length + 6).fill(0);
    d.forEach((p, s) => { for (let face = 1; face <= 6; face++) next[s + face] += p / 6; });
    d = next;
  }
  return d.map((p, s) => ({s, p})).filter(d => d.s >= dice && d.s <= 6 * dice);
}
mu = 3.5 * dice
sigma = Math.sqrt(dice * 35 / 12)
maxp = d3.max(dist, d => d.p)
tops = dist.filter(d => d.p > maxp - 1e-12).map(d => d.s)
Plot.plot({
  width: 950, height: 320, style: {fontSize: "18px"},
  x: {label: "Sum of the dice"}, y: {label: "Probability"},
  ariaLabel: `Exact distribution of the sum of ${dice} dice with a normal curve on top`,
  marks: [
    Plot.rectY(dist, {x1: d => d.s - 0.4, x2: d => d.s + 0.4, y: "p", fill: "#1a73e8"}),
    Plot.line(d3.range(dice - 0.5, 6 * dice + 0.51, 0.05), {x: d => d, y: d => jstat.normal.pdf(d, mu, sigma), stroke: "#e8710a", strokeWidth: 3}),
    Plot.ruleY([0])
  ]
})
```

::: {aria-live="polite"}
Mean ${mu.toFixed(1)}, SD ${sigma.toFixed(2)}. Most likely ${tops.length > 1 ? "sums" : "sum"}: ${tops.join(", ")} (probability ${maxp.toFixed(4)}${tops.length > 1 ? " each" : ""}). The orange curve is a normal curve with the same mean and SD.
:::
''')

# ---------------------------------------------------------------- normal, t, chi-square, F
tool('normal-calc', 'distributions', 'Normal probabilities: below, above, between, outside', 'Normal probabilities', 'Every normal probability question in one slide. Set μ = 0 and σ = 1 for z.', r'''
## Normal probabilities

''' + cols(r'''
```{ojs}
jstat = require("jstat@1.9.6")
viewof mu = Inputs.range([-50, 150], {value: 0, step: 0.5, label: "Mean μ"})
viewof sigma = Inputs.range([0.5, 30], {value: 1, step: 0.5, label: "SD σ"})
viewof ask = Inputs.radio(["Below a", "Above a", "Between", "Outside"], {value: "Below a", label: "Find"})
```

```{ojs}
viewof a = Inputs.range([mu - 4 * sigma, mu + 4 * sigma], {value: mu - sigma, step: 0.01, label: "a"})
viewof b = Inputs.range([mu - 4 * sigma, mu + 4 * sigma], {value: mu + sigma, step: 0.01, label: "b", disabled: ask === "Below a" || ask === "Above a"})
```
''', r'''
```{ojs}
''' + FMTP + r'''
lo = Math.min(a, b)
hi = Math.max(a, b)
F = x => jstat.normal.cdf(x, mu, sigma)
prob = ({"Below a": F(a), "Above a": 1 - F(a), "Between": F(hi) - F(lo), "Outside": F(lo) + 1 - F(hi)})[ask]
shade = ({"Below a": x => x <= a, "Above a": x => x >= a, "Between": x => x >= lo && x <= hi, "Outside": x => x <= lo || x >= hi})[ask]
r2 = v => +v.toFixed(2)
label = ({"Below a": `P(X < ${r2(a)})`, "Above a": `P(X > ${r2(a)})`, "Between": `P(${r2(lo)} < X < ${r2(hi)})`, "Outside": `P(X < ${r2(lo)} or X > ${r2(hi)})`})[ask]
rcode = ({"Below a": `pnorm(${r2(a)}, ${mu}, ${sigma})`, "Above a": `pnorm(${r2(a)}, ${mu}, ${sigma}, lower.tail = FALSE)`, "Between": `pnorm(${r2(hi)}, ${mu}, ${sigma}) - pnorm(${r2(lo)}, ${mu}, ${sigma})`, "Outside": `1 - (pnorm(${r2(hi)}, ${mu}, ${sigma}) - pnorm(${r2(lo)}, ${mu}, ${sigma}))`})[ask]
z = v => ((v - mu) / sigma).toFixed(2)
two = ask === "Between" || ask === "Outside"
grid = d3.range(801).map(i => mu - 4.5 * sigma + 9 * sigma * i / 800)
Plot.plot({
  width: 560, height: 330, style: {fontSize: "18px"},
  x: {label: "x"}, y: {label: "Density"},
  ariaLabel: `Normal curve with mean ${mu} and SD ${sigma}. The area for ${label} is shaded.`,
  marks: [
    Plot.areaY(grid, {x: d => d, y: d => shade(d) ? jstat.normal.pdf(d, mu, sigma) : 0, fill: "#1a73e8", fillOpacity: 0.4}),
    Plot.line(grid, {x: d => d, y: d => jstat.normal.pdf(d, mu, sigma), stroke: "#1a73e8", strokeWidth: 3}),
    Plot.ruleX(two ? [lo, hi] : [a], {stroke: "#202124", strokeWidth: 2}),
    Plot.ruleY([0])
  ]
})
```
''') + r'''

::: {aria-live="polite"}
${label} ${ptext(prob)}. In z-scores: ${two ? `z = ${z(lo)} and ${z(hi)}` : `z = ${z(a)}`}.

<small>In R: <code>${rcode}</code></small>
:::
''')

tool('normal-inverse', 'distributions', 'Find a cutoff from a probability', 'Normal cutoffs', 'Start from an area. Find the value that cuts it off.', r'''
## Find a cutoff from a probability

''' + cols(r'''
```{ojs}
jstat = require("jstat@1.9.6")
viewof mu = Inputs.range([-50, 150], {value: 0, step: 0.5, label: "Mean μ"})
viewof sigma = Inputs.range([0.5, 30], {value: 1, step: 0.5, label: "SD σ"})
viewof where = Inputs.radio(["Lower tail", "Upper tail", "Middle"], {value: "Middle", label: "Area in the"})
viewof p = Inputs.range([0.001, 0.999], {value: 0.95, step: 0.001, label: "Area"})
```
''', r'''
```{ojs}
q = x => jstat.normal.inv(x, mu, sigma)
pr = +p.toFixed(3)
cuts = where === "Lower tail" ? [q(p)] : where === "Upper tail" ? [q(1 - p)] : [q((1 - p) / 2), q((1 + p) / 2)]
shade = where === "Lower tail" ? x => x <= cuts[0] : where === "Upper tail" ? x => x >= cuts[0] : x => x >= cuts[0] && x <= cuts[1]
f3 = v => v.toFixed(3)
pct = `${+(100 * p).toFixed(1)}%`
said = where === "Lower tail" ? `The lowest ${pct} lies below **${f3(cuts[0])}**`
  : where === "Upper tail" ? `The highest ${pct} lies above **${f3(cuts[0])}**`
  : `The middle ${pct} lies between **${f3(cuts[0])}** and **${f3(cuts[1])}**`
rcode = where === "Lower tail" ? `qnorm(${pr}, ${mu}, ${sigma})`
  : where === "Upper tail" ? `qnorm(${pr}, ${mu}, ${sigma}, lower.tail = FALSE)`
  : `qnorm(c(${+((1 - pr) / 2).toFixed(4)}, ${+((1 + pr) / 2).toFixed(4)}), ${mu}, ${sigma})`
zs = cuts.map(c => ((c - mu) / sigma).toFixed(3))
grid = d3.range(801).map(i => mu - 4.5 * sigma + 9 * sigma * i / 800)
Plot.plot({
  width: 560, height: 330, style: {fontSize: "18px"},
  x: {label: "x"}, y: {label: "Density"},
  ariaLabel: `Normal curve with mean ${mu} and SD ${sigma}. ${said.replaceAll("*", "")}.`,
  marks: [
    Plot.areaY(grid, {x: d => d, y: d => shade(d) ? jstat.normal.pdf(d, mu, sigma) : 0, fill: "#1a73e8", fillOpacity: 0.4}),
    Plot.line(grid, {x: d => d, y: d => jstat.normal.pdf(d, mu, sigma), stroke: "#1a73e8", strokeWidth: 3}),
    Plot.ruleX(cuts, {stroke: "#202124", strokeWidth: 2}),
    Plot.ruleY([0])
  ]
})
```
''') + r'''

::: {aria-live="polite"}
${said}. In z-scores: ${zs.join(" and ")}.

<small>In R: <code>${rcode}</code></small>
:::
''')

tool('t-calc', 'distributions', 't probabilities and critical values', 't probabilities', 'Tail areas and t* for any degrees of freedom, next to the normal curve.', r'''
## t probabilities and critical values

''' + cols(r'''
```{ojs}
jstat = require("jstat@1.9.6")
viewof df = Inputs.range([1, 100], {value: 10, step: 1, label: "df"})
viewof ask = Inputs.radio(["P(T < t)", "P(T > t)", "P(|T| > t)"], {value: "P(|T| > t)", label: "Find"})
viewof t = Inputs.range([-6, 6], {value: 2.23, step: 0.01, label: "t"})
viewof conf = Inputs.range([80, 99.9], {value: 95, step: 0.1, label: "Confidence %"})
```
''', r'''
```{ojs}
''' + FMTP + r'''
F = x => jstat.studentt.cdf(x, df)
tt = +t.toFixed(2)
at = Math.abs(tt)
prob = ({"P(T < t)": F(tt), "P(T > t)": 1 - F(tt), "P(|T| > t)": at === 0 ? 1 : 2 * F(-at)})[ask]
shade = ({"P(T < t)": x => x <= tt, "P(T > t)": x => x >= tt, "P(|T| > t)": x => Math.abs(x) >= at})[ask]
label = ({"P(T < t)": `P(T < ${tt})`, "P(T > t)": `P(T > ${tt})`, "P(|T| > t)": `P(|T| > ${at})`})[ask]
rcode = ({"P(T < t)": `pt(${tt}, ${df})`, "P(T > t)": `pt(${tt}, ${df}, lower.tail = FALSE)`, "P(|T| > t)": `2 * pt(${at}, ${df}, lower.tail = FALSE)`})[ask]
upper = +(1 - (1 - conf / 100) / 2).toFixed(4)
tstar = jstat.studentt.inv(upper, df)
zstar = jstat.normal.inv(upper, 0, 1)
grid = d3.range(-6, 6.001, 0.01)
Plot.plot({
  width: 560, height: 330, style: {fontSize: "18px"},
  x: {label: "t"}, y: {label: "Density"},
  ariaLabel: `t curve with ${df} degrees of freedom, shaded for ${label}, and a dashed standard normal curve`,
  marks: [
    Plot.areaY(grid, {x: d => d, y: d => shade(d) ? jstat.studentt.pdf(d, df) : 0, fill: "#1a73e8", fillOpacity: 0.4}),
    Plot.line(grid, {x: d => d, y: d => jstat.normal.pdf(d, 0, 1), stroke: "#5f6368", strokeWidth: 2, strokeDasharray: "8 6"}),
    Plot.line(grid, {x: d => d, y: d => jstat.studentt.pdf(d, df), stroke: "#1a73e8", strokeWidth: 3}),
    Plot.ruleY([0])
  ]
})
```
''') + r'''

::: {aria-live="polite"}
${label} ${ptext(prob)} with ${df} df. For ${+conf.toFixed(1)}% confidence the critical value is **${tstar.toFixed(3)}** (normal: ${zstar.toFixed(3)}).

<small>In R: <code>${rcode}</code> and <code>qt(${upper}, ${df})</code>. Dashed curve: standard normal.</small>
:::
''')

tool('chisq-f', 'distributions', 'Chi-square and F: right-tail areas', 'Chi-square and F', 'Pick the distribution and its degrees of freedom. The p-value is the shaded tail.', r'''
## Chi-square and F: right-tail areas

''' + cols(r'''
```{ojs}
jstat = require("jstat@1.9.6")
viewof fam = Inputs.radio(["Chi-square", "F"], {value: "Chi-square", label: "Distribution"})
```

```{ojs}
isF = fam === "F"
viewof df1 = Inputs.range([1, 50], {value: isF ? 3 : 4, step: 1, label: isF ? "Top df" : "df"})
viewof df2 = Inputs.range([1, 100], {value: 20, step: 1, label: "Bottom df", disabled: !isF})
viewof x = Inputs.range([0, isF ? 10 : 80], {value: isF ? 3.1 : 9.49, step: 0.01, label: isF ? "F value" : "χ² value"})
```
''', r'''
```{ojs}
''' + FMTP + r'''
xx = +x.toFixed(2)
pdf = v => isF ? jstat.centralF.pdf(v, df1, df2) : jstat.chisquare.pdf(v, df1)
cdf = v => isF ? jstat.centralF.cdf(v, df1, df2) : jstat.chisquare.cdf(v, df1)
crit = isF ? jstat.centralF.inv(0.95, df1, df2) : jstat.chisquare.inv(0.95, df1)
pvalue = 1 - cdf(xx)
right = Math.max(xx * 1.25, isF ? Math.min(10, jstat.centralF.inv(0.99, df1, df2)) : jstat.chisquare.inv(0.999, df1))
grid = d3.range(1, 801).map(i => right * i / 800)
ytop = 1.1 * d3.max(grid.filter(v => v > 0.02 * right), pdf)
rcode = isF ? `pf(${xx}, ${df1}, ${df2}, lower.tail = FALSE)` : `pchisq(${xx}, ${df1}, lower.tail = FALSE)`
Plot.plot({
  width: 560, height: 330, style: {fontSize: "18px"},
  x: {label: isF ? "F" : "χ²", domain: [0, right]}, y: {label: "Density", domain: [0, ytop]},
  ariaLabel: `${fam} density with the area to the right of ${xx} shaded`,
  marks: [
    Plot.areaY(grid, {x: d => d, y: d => d >= xx ? pdf(d) : 0, fill: "#1a73e8", fillOpacity: 0.4, clip: true}),
    Plot.line(grid, {x: d => d, y: pdf, stroke: "#1a73e8", strokeWidth: 3, clip: true}),
    Plot.ruleX([xx], {stroke: "#202124", strokeWidth: 2}),
    Plot.ruleY([0])
  ]
})
```
''') + r'''

::: {aria-live="polite"}
P(${isF ? "F" : "χ²"} ≥ ${xx}) ${ptext(pvalue)} with ${isF ? `${df1} and ${df2}` : df1} df. The 5% cutoff is ${crit.toFixed(3)}.

<small>In R: <code>${rcode}</code></small>
:::
''')

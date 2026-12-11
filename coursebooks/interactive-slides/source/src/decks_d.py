"""Part D: recipes for modeling and theory courses."""
from decks_c import recipe, D
GROUPS = 'groups = [[0, 8, 0], [1, 12, 1], [2, 18, 5], [3, 24, 8], [4, 28, 13], [5, 28, 19], [6, 24, 19], [7, 20, 17], [8, 16, 15], [9, 12, 12], [10, 10, 10]]\n  .map(([hours, n, passed]) => ({hours, n, passed}))'

recipe('influence', 'An influential point', 'One point can move the line', 'Models', 'Move one point. Watch the least-squares line follow it.', r'''
## One point can move the line

```{ojs}
base = [[1, 2.1], [2, 2.9], [3, 4.2], [4, 4.8], [5, 6.1], [6, 6.8], [7, 8.2]]
viewof px = Inputs.range([0, 14], {value: 12, step: 0.1, label: "The point: x"})
viewof py = Inputs.range([0, 12], {value: 3, step: 0.1, label: "The point: y"})
```

```{ojs}
fit = pts => {
  const mx = d3.mean(pts, d => d[0]), my = d3.mean(pts, d => d[1]);
  const b1 = d3.sum(pts, d => (d[0] - mx) * (d[1] - my)) / d3.sum(pts, d => (d[0] - mx) ** 2);
  return {b0: my - b1 * mx, b1};
}
without = fit(base)
withPoint = fit([...base, [px, py]])
```

```{ojs}
Plot.plot({
  width: 950, height: 330, style: {fontSize: "18px"},
  x: {domain: [0, 14], label: "x"}, y: {domain: [0, 12], label: "y"},
  ariaLabel: `Scatterplot with one movable point. Slope without it ${without.b1.toFixed(2)}, with it ${withPoint.b1.toFixed(2)}.`,
  marks: [
    Plot.line([0, 14], {x: d => d, y: d => without.b0 + without.b1 * d, stroke: "#5f6368", strokeWidth: 3, strokeDasharray: "8 6", clip: true}),
    Plot.line([0, 14], {x: d => d, y: d => withPoint.b0 + withPoint.b1 * d, stroke: "#e8710a", strokeWidth: 4, clip: true}),
    Plot.dot(base, {x: d => d[0], y: d => d[1], r: 7, fill: "#1a73e8"}),
    Plot.dot([[px, py]], {x: d => d[0], y: d => d[1], r: 11, fill: "#e8710a", symbol: "diamond"})
  ]
})
```

::: {aria-live="polite"}
Slope without the point (dashed): ${without.b1.toFixed(2)}. Slope with the point (solid): **${withPoint.b1.toFixed(2)}**
:::
''')

recipe('logistic', 'Logistic regression dials', 'Fit the S-curve by eye', 'Models', 'Two dials shape the curve. The log-likelihood scores the fit.', r'''
## Fit the S-curve by eye

```{ojs}
''' + GROUPS + r'''
viewof b0 = Inputs.range([-6, 2], {value: -1, step: 0.1, label: "β₀"})
viewof b1 = Inputs.range([0, 1.5], {value: 0.3, step: 0.01, label: "β₁"})
```

```{ojs}
sigmoid = z => 1 / (1 + Math.exp(-z))
loglik = d3.sum(groups, g => {
  const p = sigmoid(b0 + b1 * g.hours);
  return g.passed * Math.log(p) + (g.n - g.passed) * Math.log(1 - p);
})
```

```{ojs}
Plot.plot({
  width: 950, height: 330, style: {fontSize: "18px"},
  x: {label: "Hours studied"}, y: {domain: [0, 1], label: "Proportion who passed"},
  ariaLabel: `Proportion who passed at each number of hours, with the logistic curve for intercept ${b0} and slope ${b1}`,
  marks: [
    Plot.line(d3.range(0, 10.01, 0.05), {x: d => d, y: d => sigmoid(b0 + b1 * d), stroke: "#e8710a", strokeWidth: 4}),
    Plot.dot(groups, {x: "hours", y: d => d.passed / d.n, r: 8, fill: "#1a73e8"})
  ]
})
```

::: {aria-live="polite"}
Log-likelihood: **${loglik.toFixed(1)}**. The best possible is −92.3, at β₀ = −2.8 and β₁ = 0.7. Simulated data: 200 students.
:::
''')

recipe('threshold', 'Threshold and mistakes', 'From a probability to a decision', 'Models', 'Move the threshold. One kind of mistake is traded for the other.', r'''
## From a probability to a decision

```{ojs}
''' + GROUPS + r'''
viewof cut = Inputs.range([0.05, 0.95], {value: 0.5, step: 0.05, label: "Threshold"})
```

```{ojs}
t = {
  let tp = 0, fn = 0, fp = 0, tn = 0;
  for (const g of groups) {
    const saysPass = 1 / (1 + Math.exp(2.8 - 0.7 * g.hours)) >= cut;
    if (saysPass) { tp += g.passed; fp += g.n - g.passed; }
    else { fn += g.passed; tn += g.n - g.passed; }
  }
  return {tp, fn, fp, tn};
}
```

```{ojs}
htl.html`<table style="font-size: 0.8em; margin: 0.4em 0;">
  <caption>Model: σ(−2.8 + 0.7 × hours). It says pass when this is at least ${cut.toFixed(2)}.</caption>
  <thead><tr><td></td><th scope="col">Model says pass</th><th scope="col">Model says not pass</th></tr></thead>
  <tbody>
    <tr><th scope="row">Passed</th><td>${t.tp}</td><td>${t.fn}</td></tr>
    <tr><th scope="row">Did not pass</th><td>${t.fp}</td><td>${t.tn}</td></tr>
  </tbody>
</table>`
```

::: {aria-live="polite"}
Right: **${t.tp + t.tn} of 200**. Of those who passed, the model finds ${(100 * t.tp / (t.tp + t.fn)).toFixed(0)}%. Of those who did not, it finds ${(100 * t.tn / (t.tn + t.fp)).toFixed(0)}%.
:::

Simulated data: 200 students.
''')

recipe('overfitting', 'Overfitting', 'How flexible should a model be?', 'Models', 'A higher degree always fits the points better. It does not follow the truth better.', r'''
## How flexible should the curve be?

```{ojs}
reg = require("d3-regression@1.3.10")
data = {
  const noise = d3.randomNormal.source(d3.randomLcg(4))(0, 0.25);
  return d3.range(12).map(i => ({x: i / 11, y: Math.sin(2 * Math.PI * i / 11) + noise()}));
}
viewof degree = Inputs.range([1, 9], {value: 1, step: 1, label: "Degree"})
```

```{ojs}
model = reg.regressionPoly().x(d => d.x).y(d => d.y).order(degree)(data)
grid = d3.range(0, 1.001, 0.005)
Plot.plot({
  width: 950, height: 340, style: {fontSize: "18px"},
  x: {label: "x"}, y: {domain: [-2, 2], label: "y"},
  ariaLabel: `Twelve points with a polynomial of degree ${degree} and the true curve`,
  marks: [
    Plot.line(grid, {x: d => d, y: d => Math.sin(2 * Math.PI * d), stroke: "#5f6368", strokeWidth: 3, strokeDasharray: "8 6"}),
    Plot.line(grid, {x: d => d, y: d => model.predict(d), stroke: "#e8710a", strokeWidth: 4, clip: true}),
    Plot.dot(data, {x: "x", y: "y", r: 7, fill: "#1a73e8"})
  ]
})
```

::: {aria-live="polite"}
Dashed: the truth. Solid: the fit. R² on these 12 points: **${model.rSquared.toFixed(3)}**
:::
''')

recipe('kernel-density', 'Kernel density bandwidth', 'Smoothing a histogram', 'Models', 'A small bandwidth chases noise. A large one hides the two groups.', r'''
## How much should we smooth?

```{ojs}
data = {
  const z = d3.randomNormal.source(d3.randomLcg(9))(0, 1);
  return d3.range(120).map(i => i < 70 ? 2 + 0.6 * z() : 5 + 0.9 * z());
}
viewof h = Inputs.range([0.05, 2], {value: 0.4, step: 0.05, label: "Bandwidth h"})
```

```{ojs}
kde = x => d3.mean(data, d => Math.exp(-0.5 * ((x - d) / h) ** 2)) / (h * Math.sqrt(2 * Math.PI))
Plot.plot({
  width: 950, height: 360, style: {fontSize: "18px"},
  x: {domain: [0, 8], label: "x"}, y: {label: "Density"},
  ariaLabel: `Histogram of 120 values with a kernel density estimate, bandwidth ${h}`,
  marks: [
    Plot.rectY(data, Plot.binX({y: (bin, {x1, x2}) => bin.length / data.length / (x2 - x1)}, {x: d => d, thresholds: d3.range(0, 8.01, 0.25), fill: "#d2e3fc", stroke: "#5f6368"})),
    Plot.line(d3.range(0, 8.01, 0.02), {x: d => d, y: kde, stroke: "#1a73e8", strokeWidth: 4}),
    Plot.ruleX(data, {x: d => d, y1: 0, y2: 0.02, stroke: "#202124"}),
    Plot.ruleY([0])
  ]
})
```

Simulated data: 120 values from two groups.
''')

recipe('distributions', 'Distribution explorer', 'A family of distributions', 'Theory', 'Pick a family. Its parameters become sliders.', r'''
## Explore a family

```{ojs}
jstat = require("jstat@1.9.6")
viewof family = Inputs.select(["Normal", "Gamma", "Beta", "Chi-square", "t"], {label: "Family"})
spec = ({
  "Normal":     {a: ["Mean μ", -3, 3, 0, 0.1], b: ["SD σ", 0.3, 3, 1, 0.1], dom: () => [-12, 12],
                 pdf: (x, a, b) => jstat.normal.pdf(x, a, b), mean: (a, b) => a, variance: (a, b) => b * b},
  "Gamma":      {a: ["Shape α", 0.5, 10, 2, 0.1], b: ["Scale θ", 0.2, 3, 1, 0.1], dom: (a, b) => [0, jstat.gamma.inv(0.995, a, b)],
                 pdf: (x, a, b) => jstat.gamma.pdf(x, a, b), mean: (a, b) => a * b, variance: (a, b) => a * b * b},
  "Beta":       {a: ["α", 0.5, 10, 2, 0.1], b: ["β", 0.5, 10, 5, 0.1], dom: () => [0, 1],
                 pdf: (x, a, b) => jstat.beta.pdf(x, a, b), mean: (a, b) => a / (a + b), variance: (a, b) => a * b / ((a + b) ** 2 * (a + b + 1))},
  "Chi-square": {a: ["Degrees of freedom", 1, 30, 4, 1], b: null, dom: a => [0, jstat.chisquare.inv(0.995, a)],
                 pdf: (x, a) => jstat.chisquare.pdf(x, a), mean: a => a, variance: a => 2 * a},
  "t":          {a: ["Degrees of freedom", 1, 30, 3, 1], b: null, dom: () => [-6, 6],
                 pdf: (x, a) => jstat.studentt.pdf(x, a), mean: a => a > 1 ? 0 : NaN, variance: a => a > 2 ? a / (a - 2) : a > 1 ? Infinity : NaN}
})[family]
```

```{ojs}
viewof a = Inputs.range([spec.a[1], spec.a[2]], {value: spec.a[3], step: spec.a[4], label: spec.a[0]})
viewof b = spec.b ? Inputs.range([spec.b[1], spec.b[2]], {value: spec.b[3], step: spec.b[4], label: spec.b[0]}) : Object.assign(html`<span></span>`, {value: null})
```

```{ojs}
dom = spec.dom(a, b)
grid = d3.range(400).map(i => dom[0] + (dom[1] - dom[0]) * (i + 0.5) / 400)
show = v => Number.isNaN(v) ? "does not exist" : v === Infinity ? "infinite" : v.toFixed(2)
Plot.plot({
  width: 950, height: 300, style: {fontSize: "18px"},
  x: {label: "x", domain: dom}, y: {label: "Density"},
  ariaLabel: `Density of the ${family} distribution`,
  marks: [
    Plot.line(grid, {x: d => d, y: d => spec.pdf(d, a, b), stroke: "#1a73e8", strokeWidth: 3}),
    Plot.ruleY([0])
  ]
})
```

::: {aria-live="polite"}
Mean: **${show(spec.mean(a, b))}**. Variance: **${show(spec.variance(a, b))}**.
:::
''')

recipe('likelihood', 'The likelihood function', 'The likelihood function', 'Theory', 'The data stay fixed. The parameter moves. The peak is the estimate.', r'''
## Which p makes the data most likely?

```{ojs}
jstat = require("jstat@1.9.6")
viewof heads = Inputs.range([0, 20], {value: 14, step: 1, label: "Heads in 20 flips"})
viewof p = Inputs.range([0.01, 0.99], {value: 0.5, step: 0.01, label: "Try a value of p"})
```

```{ojs}
lik = q => jstat.binomial.pdf(heads, 20, q)
Plot.plot({
  width: 950, height: 340, style: {fontSize: "18px"},
  x: {domain: [0, 1], label: "p"}, y: {label: "Likelihood L(p)"},
  ariaLabel: `Binomial likelihood for ${heads} heads in 20 flips, with a point at p = ${p}`,
  marks: [
    Plot.line(d3.range(0.005, 1, 0.005), {x: d => d, y: lik, stroke: "#1a73e8", strokeWidth: 3}),
    Plot.ruleX([heads / 20], {stroke: "#5f6368", strokeDasharray: "8 6"}),
    Plot.ruleX([p], {y2: lik(p), stroke: "#e8710a", strokeWidth: 2}),
    Plot.dot([p], {x: d => d, y: lik, r: 9, fill: "#e8710a"}),
    Plot.ruleY([0])
  ]
})
```

::: {aria-live="polite"}
L(${p.toFixed(2)}) = **${lik(p).toFixed(4)}**. The peak is at ${(heads / 20).toFixed(2)}, where L = ${lik(heads / 20).toFixed(4)}.
:::
''')

recipe('bayes-update', 'Prior to posterior', 'From prior to posterior', 'Theory', 'A beta prior and binomial data give a beta posterior. More data, less prior.', r'''
## From prior to posterior

```{ojs}
jstat = require("jstat@1.9.6")
viewof a = Inputs.range([0.5, 20], {value: 2, step: 0.5, label: "Prior a"})
viewof b = Inputs.range([0.5, 20], {value: 2, step: 0.5, label: "Prior b"})
viewof s = Inputs.range([0, 30], {value: 9, step: 1, label: "Successes in 30 trials"})
```

```{ojs}
grid = d3.range(400).map(i => (i + 0.5) / 400)
Plot.plot({
  width: 950, height: 300, style: {fontSize: "18px"},
  x: {domain: [0, 1], label: "θ"}, y: {domain: [0, 8], label: "Density"},
  ariaLabel: `Beta prior with parameters ${a} and ${b}, and the posterior after ${s} successes in 30 trials`,
  marks: [
    Plot.line(grid, {x: d => d, y: d => jstat.beta.pdf(d, a, b), stroke: "#5f6368", strokeWidth: 3, strokeDasharray: "8 6", clip: true}),
    Plot.line(grid, {x: d => d, y: d => jstat.beta.pdf(d, a + s, b + 30 - s), stroke: "#1a73e8", strokeWidth: 4, clip: true}),
    Plot.ruleY([0])
  ]
})
```

::: {aria-live="polite"}
Dashed: prior. Solid: posterior. Posterior mean **${((a + s) / (a + b + 30)).toFixed(3)}**, 95% interval ${jstat.beta.inv(0.025, a + s, b + 30 - s).toFixed(2)} to ${jstat.beta.inv(0.975, a + s, b + 30 - s).toFixed(2)}.
:::
''')

recipe('bias', 'A biased estimator', 'Why divide by n − 1?', 'Theory', 'Average each estimator over many samples. One of them misses the target.', r'''
## Why divide by n − 1?

```{ojs}
viewof n = Inputs.range([2, 30], {value: 5, step: 1, label: "Sample size n"})
viewof reps = Inputs.button(
  [["Add 1", v => v + 1], ["Add 1000", v => v + 1000], ["Start again", () => 0]],
  {value: 0, label: "Samples"}
)
```

```{ojs}
ss = {
  const draw = d3.randomNormal.source(d3.randomLcg(2))(0, 2);   // the true variance is 4
  return d3.range(reps).map(() => {
    const x = d3.range(n).map(draw), xbar = d3.mean(x);
    return d3.sum(x, v => (v - xbar) ** 2);
  });
}
est = reps ? [
  {name: "Divide by n − 1", value: d3.mean(ss) / (n - 1)},
  {name: "Divide by n", value: d3.mean(ss) / n}
] : []
```

```{ojs}
Plot.plot({
  width: 950, height: 240, marginLeft: 190, style: {fontSize: "18px"},
  x: {domain: [0, 6], label: "Average of the estimates"}, y: {label: null, domain: ["Divide by n − 1", "Divide by n"]},
  ariaLabel: `Average of two variance estimators over ${reps} samples, compared with the true variance 4`,
  marks: [
    Plot.barX(est, {y: "name", x: "value", fill: "#1a73e8"}),
    Plot.ruleX([4], {stroke: "#202124", strokeWidth: 3, strokeDasharray: "8 6"})
  ]
})
```

::: {aria-live="polite"}
True variance: 4 (dashed line). After ${reps} samples, dividing by n gives **${reps ? (d3.mean(ss) / n).toFixed(2) : "nothing yet"}**. Theory says ${(4 * (n - 1) / n).toFixed(2)}.
:::
''')

recipe('monte-carlo', 'Monte Carlo', 'Estimating π with random points', 'Theory', 'Random points estimate an area. More points, less error.', r'''
## Estimate π with random points

```{ojs}
viewof reps = Inputs.button(
  [["Add 10", v => v + 10], ["Add 1000", v => v + 1000], ["Start again", () => 0]],
  {value: 0, label: "Points"}
)
```

:::: {.columns}
::: {.column width="52%"}
```{ojs}
pts = {
  const u = d3.randomUniform.source(d3.randomLcg(8))(-1, 1);
  return d3.range(Math.min(reps, 20000)).map(() => {
    const x = u(), y = u();
    return {x, y, inside: x * x + y * y <= 1};
  });
}
inside = pts.filter(d => d.inside).length
Plot.plot({
  width: 440, height: 440, marginBottom: 30, style: {fontSize: "16px"},
  x: {domain: [-1, 1], label: null}, y: {domain: [-1, 1], label: null},
  ariaLabel: `${pts.length} random points in a square. ${inside} fall inside the circle.`,
  marks: [
    Plot.dot(pts, {x: "x", y: "y", r: 2.5, symbol: d => d.inside ? "circle" : "times", fill: d => d.inside ? "#1a73e8" : "none", stroke: d => d.inside ? "none" : "#e8710a"}),
    Plot.line(d3.range(0, 6.3, 0.02), {x: t => Math.cos(t), y: t => Math.sin(t), stroke: "#202124", strokeWidth: 2}),
    Plot.frame()
  ]
})
```
:::
::: {.column width="48%"}
The circle covers π/4 of the square.

::: {aria-live="polite"}
Points: ${pts.length}

Inside the circle: ${inside}

Estimate of π: **${pts.length ? (4 * inside / pts.length).toFixed(4) : "none yet"}**
:::
:::
::::
''')

recipe('metropolis', 'A Metropolis sampler', 'The Metropolis algorithm', 'Theory', 'A proposal that is too small crawls. One that is too large gets rejected.', r'''
## The Metropolis algorithm

```{ojs}
viewof step = Inputs.range([0.1, 10], {value: 1, step: 0.1, label: "Proposal SD"})
viewof iters = Inputs.button(
  [["Add 1", v => v + 1], ["Add 500", v => v + 500], ["Start again", () => 0]],
  {value: 0, label: "Iterations"}
)
```

```{ojs}
chain = {
  const rng = d3.randomLcg(6), jump = d3.randomNormal.source(rng)(0, step);
  const target = x => Math.exp(-x * x / 2);   // standard normal, up to a constant
  const xs = [-4];
  let accepted = 0;
  for (let i = 0; i < iters; i++) {
    const candidate = xs[i] + jump();
    if (rng() < target(candidate) / target(xs[i])) { xs.push(candidate); accepted++; }
    else xs.push(xs[i]);
  }
  return {xs, rate: iters ? accepted / iters : 0};
}
```

:::: {.columns}
::: {.column width="58%"}
```{ojs}
Plot.plot({
  width: 540, height: 300, style: {fontSize: "16px"},
  x: {label: "Iteration"}, y: {domain: [-5, 5], label: "x"},
  ariaLabel: `Trace plot of ${iters} Metropolis iterations`,
  marks: [Plot.line(chain.xs, {x: (d, i) => i, y: d => d, stroke: "#1a73e8", strokeWidth: 1.5})]
})
```
:::
::: {.column width="42%"}
```{ojs}
Plot.plot({
  width: 390, height: 300, style: {fontSize: "16px"},
  x: {domain: [-5, 5], label: "x"}, y: {domain: [0, 0.6], label: "Density"},
  ariaLabel: "Histogram of the sampled values with the standard normal density",
  marks: [
    Plot.rectY(chain.xs, Plot.binX({y: (bin, {x1, x2}) => bin.length / chain.xs.length / (x2 - x1)}, {x: d => d, thresholds: d3.range(-5, 5.01, 0.5), fill: "#d2e3fc", stroke: "#5f6368"})),
    Plot.line(d3.range(-5, 5.01, 0.05), {x: d => d, y: d => Math.exp(-d * d / 2) / Math.sqrt(2 * Math.PI), stroke: "#1a73e8", strokeWidth: 3, clip: true}),
    Plot.ruleY([0])
  ]
})
```
:::
::::

::: {aria-live="polite"}
Iterations: ${iters}. Accepted: **${(100 * chain.rate).toFixed(0)}%**. The chain starts at −4.
:::
''')

recipe('random-walk', 'Random walks', 'Random walks', 'Theory', 'Each path is unpredictable. The spread of all paths is not.', r'''
## Eight random walks

```{ojs}
viewof steps = Inputs.range([10, 1000], {value: 200, step: 10, label: "Steps"})
viewof again = Inputs.button("New walks")
```

```{ojs}
walks = {
  const coin = d3.randomBernoulli.source(d3.randomLcg(again + 1))(0.5);
  return d3.range(8).flatMap(walk => {
    let pos = 0;
    return [{walk, t: 0, pos: 0}, ...d3.range(1, steps + 1).map(t => ({walk, t, pos: (pos += coin() ? 1 : -1)}))];
  });
}
```

```{ojs}
Plot.plot({
  width: 950, height: 360, style: {fontSize: "18px"},
  x: {label: "Step t"}, y: {label: "Position"},
  ariaLabel: `Eight random walks of ${steps} steps, with curves at plus and minus two times the square root of t`,
  marks: [
    Plot.line(d3.range(0, steps + 1), {x: d => d, y: d => 2 * Math.sqrt(d), stroke: "#5f6368", strokeWidth: 2, strokeDasharray: "8 6"}),
    Plot.line(d3.range(0, steps + 1), {x: d => d, y: d => -2 * Math.sqrt(d), stroke: "#5f6368", strokeWidth: 2, strokeDasharray: "8 6"}),
    Plot.line(walks, {x: "t", y: "pos", z: "walk", stroke: "#1a73e8", strokeWidth: 1.5}),
    Plot.ruleY([0])
  ]
})
```

The dashed curves are ±2√t. Most walks stay between them.
''')

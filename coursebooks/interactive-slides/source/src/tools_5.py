"""New tools, batch 5: Bayes, theory, stochastic processes, time series, and multivariate methods."""
from tools_1 import tool, cols, FMTP

tool('coin-flips', 'bayes', 'Update a prior with real coin flips', 'Bayesian updating', 'Flip a real coin in class. Press Heads or Tails after each flip and watch the posterior sharpen.', r'''
## Update a prior, one flip at a time

```{ojs}
viewof flips = Inputs.button([["Heads", v => [...v, 1]], ["Tails", v => [...v, 0]], ["Start over", () => []]], {value: [], label: "Record a flip"})
```

''' + cols(r'''
```{ojs}
jstat = require("jstat@1.9.6")
viewof a = Inputs.range([0.5, 20], {value: 1, step: 0.5, label: "Prior a"})
viewof b = Inputs.range([0.5, 20], {value: 1, step: 0.5, label: "Prior b"})
h = d3.sum(flips)
t = flips.length - h
pa = a + h
pb = b + t
ci = [jstat.beta.inv(0.025, pa, pb), jstat.beta.inv(0.975, pa, pb)]
```
''', r'''
```{ojs}
grid = d3.range(0.002, 0.999, 0.002)
ytop = 1.15 * d3.max(grid, v => jstat.beta.pdf(v, pa, pb))
Plot.plot({
  width: 560, height: 340, style: {fontSize: "18px"},
  x: {label: "Chance of heads", domain: [0, 1]}, y: {label: "Density", domain: [0, ytop]},
  ariaLabel: `Prior Beta(${a}, ${b}) dashed and posterior Beta(${pa}, ${pb}) solid after ${flips.length} flips`,
  marks: [
    Plot.areaY(grid, {x: d => d, y: v => v >= ci[0] && v <= ci[1] ? jstat.beta.pdf(v, pa, pb) : 0, fill: "#1a73e8", fillOpacity: 0.25}),
    Plot.line(grid, {x: d => d, y: v => jstat.beta.pdf(v, a, b), stroke: "#5f6368", strokeWidth: 2, strokeDasharray: "8 6", clip: true}),
    Plot.line(grid, {x: d => d, y: v => jstat.beta.pdf(v, pa, pb), stroke: "#1a73e8", strokeWidth: 3, clip: true})
  ]
})
```
''') + r'''

::: {aria-live="polite"}
${flips.length} flips: ${h} heads, ${t} tails${flips.length ? ` (last ones: ${flips.slice(-12).map(f => f ? "H" : "T").join(" ")})` : ""}. Posterior Beta(${pa}, ${pb}): mean **${(pa / (pa + pb)).toFixed(3)}**, 95% credible interval (**${ci[0].toFixed(3)}**, **${ci[1].toFixed(3)}**).

<small>Dashed: prior. Shaded: middle 95% of the posterior. In R: <code>qbeta(c(0.025, 0.975), ${pa}, ${pb})</code></small>
:::
''')

tool('max-uniform', 'theory', 'Biased and unbiased estimators of a maximum', 'Estimating a maximum', 'Values come from 0 to 100. The sample maximum always falls short; a small correction fixes it.', r'''
## Estimating the top of a range

```{ojs}
viewof n = Inputs.range([1, 50], {value: 5, step: 1, label: "Sample size n"})
theta = 100
fmax = m => m < 0 || m > theta ? 0 : n * m ** (n - 1) / theta ** n
c = (n + 1) / n
grid = d3.range(0, 2 * theta + 0.01, 0.25)
```

```{ojs}
Plot.plot({
  width: 950, height: 300, style: {fontSize: "18px"},
  x: {label: "Estimate of the top (true value 100)", domain: [0, 200]}, y: {label: "Density", domain: [0, Math.min(0.6, 1.1 * fmax(theta))]},
  ariaLabel: `Sampling distributions of the sample maximum and of (n + 1)/n times the maximum for n = ${n}`,
  marks: [
    Plot.areaY(grid, {x: d => d, y: fmax, fill: "#e8710a", fillOpacity: 0.3, stroke: "#e8710a", strokeWidth: 2, clip: true}),
    Plot.line(grid, {x: d => d, y: d => fmax(d / c) / c, stroke: "#1a73e8", strokeWidth: 3, clip: true}),
    Plot.ruleX([theta], {stroke: "#202124", strokeWidth: 2, strokeDasharray: "6 4"})
  ]
})
```

::: {aria-live="polite"}
Sample maximum (orange): averages **${(n * theta / (n + 1)).toFixed(2)}**, always too low. (n + 1)/n × maximum (blue): averages **100.00**, SD ${(theta / Math.sqrt(n * (n + 2))).toFixed(2)}. Twice the sample mean is also unbiased, but its SD is ${(theta / Math.sqrt(3 * n)).toFixed(2)}.

<small>Exact sampling distributions for a Uniform(0, 100) population.</small>
:::
''')

tool('bivariate-normal', 'theory', 'Regression to the mean in a bivariate normal', 'Regression to the mean', 'Pick a correlation and slice at x. The conditional mean is pulled toward 0.', r'''
## Regression to the mean

''' + cols(r'''
```{ojs}
jstat = require("jstat@1.9.6")
viewof rho = Inputs.range([-0.95, 0.95], {value: 0.6, step: 0.05, label: "Correlation ρ"})
viewof x0 = Inputs.range([-2.5, 2.5], {value: 1.5, step: 0.1, label: "Slice at x"})
cm = rho * x0
cs = Math.sqrt(1 - rho * rho)
ring = c => d3.range(0, 2 * Math.PI + 0.01, 0.05).map(t => [c * Math.cos(t), c * (rho * Math.cos(t) + cs * Math.sin(t))])
```

```{ojs}
Plot.plot({
  width: 420, height: 295, style: {fontSize: "18px"},
  x: {label: "x (in SDs)", domain: [-3.2, 3.2]}, y: {label: "y (in SDs)", domain: [-3.2, 3.2]},
  ariaLabel: `Contours of a bivariate normal with correlation ${rho}. At x = ${x0} the average y is ${cm.toFixed(2)}.`,
  marks: [
    Plot.line([[-3.2, -3.2], [3.2, 3.2]], {stroke: "#9aa0a6", strokeDasharray: "2 4"}),
    Plot.line([[-3.2, -3.2 * rho], [3.2, 3.2 * rho]], {stroke: "#e8710a", strokeWidth: 2}),
    Plot.line(ring(1), {stroke: "#1a73e8", strokeWidth: 2}),
    Plot.line(ring(2), {stroke: "#1a73e8", strokeWidth: 2, strokeOpacity: 0.5}),
    Plot.ruleX([x0], {stroke: "#202124", strokeWidth: 2}),
    Plot.dot([[x0, cm]], {r: 8, fill: "#e8710a"})
  ]
})
```
''', r'''
```{ojs}
Plot.plot({
  width: 560, height: 400, style: {fontSize: "18px"},
  x: {label: "y given x", domain: [-4, 4]}, y: {label: "Density"},
  ariaLabel: `Conditional distribution of y given x = ${x0}: mean ${cm.toFixed(2)}, SD ${cs.toFixed(2)}`,
  marks: [
    Plot.line(d3.range(-4, 4.01, 0.02), {x: d => d, y: d => jstat.normal.pdf(d, 0, 1), stroke: "#5f6368", strokeWidth: 2, strokeDasharray: "8 6"}),
    Plot.areaY(d3.range(-4, 4.01, 0.02), {x: d => d, y: d => jstat.normal.pdf(d, cm, cs), fill: "#1a73e8", fillOpacity: 0.3, stroke: "#1a73e8", strokeWidth: 3})
  ]
})
```
''', w=44) + r'''

::: {aria-live="polite"}
At x = ${x0}, y averages ρx = **${cm.toFixed(2)}** with SD √(1 − ρ²) = **${cs.toFixed(2)}**. The average is closer to 0 than ${x0}: regression to the mean.

<small>Dotted: y = x. Orange line: y = ρx. Dashed curve: all y, ignoring x.</small>
:::
''')

tool('markov-chain', 'computing', 'A two-state Markov chain', 'Markov chains', 'Set the chances of switching between sunny and rainy days. Every start leads to the same long-run mix.', r'''
## A two-state Markov chain

''' + cols(r'''
```{ojs}
viewof p = Inputs.range([0.01, 0.99], {value: 0.2, step: 0.01, label: "Sunny → rainy"})
viewof q = Inputs.range([0.01, 0.99], {value: 0.5, step: 0.01, label: "Rainy → sunny"})
viewof start = Inputs.radio(["Sunny", "Rainy"], {value: "Sunny", label: "Day 0"})
rain = { const r = [start === "Rainy" ? 1 : 0]; for (let d = 1; d <= 30; d++) r.push(r[d - 1] * (1 - q) + (1 - r[d - 1]) * p); return r; }
pi = p / (p + q)
```
''', r'''
```{ojs}
Plot.plot({
  width: 560, height: 360, style: {fontSize: "18px"},
  x: {label: "Day", domain: [0, 30]}, y: {label: "Chance of rain", domain: [0, 1]},
  ariaLabel: `Chance of rain by day, settling at ${pi.toFixed(3)}`,
  marks: [
    Plot.ruleY([pi], {stroke: "#e8710a", strokeWidth: 2, strokeDasharray: "8 6"}),
    Plot.line(rain, {x: (d, i) => i, y: d => d, stroke: "#1a73e8", strokeWidth: 3}),
    Plot.dot(rain, {x: (d, i) => i, y: d => d, r: 5, fill: "#1a73e8"})
  ]
})
```
''') + r'''

::: {aria-live="polite"}
Chance of rain on day 1: **${rain[1].toFixed(3)}**, day 7: **${rain[7].toFixed(3)}**. In the long run: p/(p + q) = **${pi.toFixed(3)}** (dashed), whatever day 0 was.
:::
''')

tool('ar1', 'time-series', 'Autocorrelation in an AR(1) series', 'Autocorrelation', 'Turn up φ. The series gets smoother and its autocorrelations die off slowly.', r'''
## Autocorrelation in an AR(1) series

```{ojs}
viewof phi = Inputs.range([-0.95, 0.95], {value: 0.7, step: 0.05, label: "φ"})
viewof seed = Inputs.button("New series", {value: 1, reduce: v => v + 1})
x = { const e = d3.randomNormal.source(d3.randomLcg(seed))(0, 1), out = [e() / Math.sqrt(1 - phi * phi)]; for (let t = 1; t < 200; t++) out.push(phi * out[t - 1] + e()); return out; }
acf = { const m = d3.mean(x), d = x.map(v => v - m), s0 = d3.sum(d, v => v * v); return d3.range(1, 16).map(k => ({k, r: d3.sum(d3.range(200 - k), t => d[t] * d[t + k]) / s0})); }
```

:::: {.columns}
::: {.column width="56%"}
```{ojs}
Plot.plot({
  width: 560, height: 260, style: {fontSize: "18px"},
  x: {label: "Time"}, y: {label: "Value"},
  ariaLabel: `Simulated AR(1) series of 200 values with φ = ${phi}`,
  marks: [Plot.line(x, {x: (d, i) => i, y: d => d, stroke: "#1a73e8", strokeWidth: 1.5})]
})
```
:::
::: {.column width="44%"}
```{ojs}
Plot.plot({
  width: 430, height: 260, style: {fontSize: "18px"},
  x: {label: "Lag"}, y: {label: "Autocorrelation", domain: [-1, 1]},
  ariaLabel: `Sample autocorrelations at lags 1 to 15 with the theoretical values φ to the power k`,
  marks: [
    Plot.ruleY([1.96 / Math.sqrt(200), -1.96 / Math.sqrt(200)], {stroke: "#9aa0a6", strokeDasharray: "6 4"}),
    Plot.ruleY([0]),
    Plot.ruleX(acf, {x: "k", y: "r", stroke: "#1a73e8", strokeWidth: 6}),
    Plot.dot(acf, {x: "k", y: d => phi ** d.k, r: 6, fill: "#e8710a", symbol: "diamond"})
  ]
})
```
:::
::::

::: {aria-live="polite"}
Lag-1 autocorrelation: sample **${acf[0].r.toFixed(3)}**, theory φ = **${phi}**. Diamonds show φ<sup>k</sup>. Simulated series of 200 values.

<small>In R: <code>acf(arima.sim(list(ar = ${phi}), n = 200))</code>. Dashed lines: ±1.96/√n.</small>
:::
''')

PCA = '[[5.07, 4.99], [7.45, 5.11], [4.4, 3.27], [6.14, 4.64], [6.49, 3.6], [8.13, 5.81], [6.36, 4.72], [4.24, 3.87], [6.65, 4.85], [4.69, 4.3], [3.26, 1.9], [5.79, 4.0], [1.16, 1.13], [4.06, 2.6], [2.02, 2.23], [6.79, 4.91], [3.51, 3.38], [6.43, 4.65], [6.09, 5.38], [4.59, 3.18], [5.7, 4.59], [7.2, 4.42], [3.68, 2.62], [1.53, 2.01], [6.06, 4.12], [7.77, 6.24], [6.25, 5.03], [6.91, 4.21], [6.23, 5.16], [1.46, 2.12], [4.5, 4.25], [4.12, 3.46], [5.69, 3.8], [6.2, 4.64], [5.98, 4.23], [7.17, 5.73], [4.64, 4.23], [7.52, 6.77], [1.85, 2.73], [5.93, 4.49]]'
tool('pca', 'multivariate', 'Principal components: the direction of most spread', 'Principal components', 'Turn the line. The spread of the points along it peaks at the first principal component.', r'''
## The direction of most spread

''' + cols(r'''
```{ojs}
viewof angle = Inputs.range([0, 179], {value: 70, step: 1, label: "Line angle (°)"})
pts = ''' + PCA + r'''
mx = d3.mean(pts, d => d[0])
my = d3.mean(pts, d => d[1])
sxx = d3.variance(pts, d => d[0])
syy = d3.variance(pts, d => d[1])
sxy = d3.sum(pts, d => (d[0] - mx) * (d[1] - my)) / (pts.length - 1)
along = deg => { const t = deg * Math.PI / 180, c = Math.cos(t), s = Math.sin(t); return c * c * sxx + 2 * c * s * sxy + s * s * syy; }
l1 = (sxx + syy) / 2 + Math.sqrt(((sxx - syy) / 2) ** 2 + sxy ** 2)
l2 = (sxx + syy) / 2 - Math.sqrt(((sxx - syy) / 2) ** 2 + sxy ** 2)
best = ((Math.atan2(2 * sxy, sxx - syy) / 2) * 180 / Math.PI + 180) % 180
```
''', r'''
```{ojs}
t = angle * Math.PI / 180
proj = pts.map(([x, y]) => { const k = (x - mx) * Math.cos(t) + (y - my) * Math.sin(t); return {x, y, px: mx + k * Math.cos(t), py: my + k * Math.sin(t)}; })
Plot.plot({
  width: 560, height: 380, style: {fontSize: "18px"},
  x: {label: "x", domain: [0, 10]}, y: {label: "y", domain: [-0.5, 8.5]},
  ariaLabel: `Scatter plot with a line at ${angle} degrees. Variance along the line ${along(angle).toFixed(2)}.`,
  marks: [
    Plot.link(proj, {x1: "x", y1: "y", x2: "px", y2: "py", stroke: "#9aa0a6"}),
    Plot.line([[mx - 6 * Math.cos(t), my - 6 * Math.sin(t)], [mx + 6 * Math.cos(t), my + 6 * Math.sin(t)]], {stroke: "#e8710a", strokeWidth: 3, clip: true}),
    Plot.dot(pts, {x: d => d[0], y: d => d[1], r: 6, fill: "#1a73e8"}),
    Plot.dot(proj, {x: "px", y: "py", r: 3, fill: "#e8710a"})
  ]
})
```
''') + r'''

::: {aria-live="polite"}
Spread (variance) along the line: **${along(angle).toFixed(3)}**. Most spread: **${l1.toFixed(3)}** at ${best.toFixed(1)}°, the first principal component. Across it: ${l2.toFixed(3)}.

<small>In R: <code>prcomp(cbind(x, y))$sdev^2</code> gives ${l1.toFixed(3)} and ${l2.toFixed(3)}. Made-up data.</small>
:::
''')

KM = '[[8.2, 3.48], [3.82, 0.4], [6.56, 4.09], [5.19, 7.73], [4.72, 6.47], [4.52, 7.49], [4.92, 6.9], [3.42, 2.38], [1.09, 3.13], [2.22, 3.36], [3.62, 7.3], [1.73, 0.82], [6.34, 3.35], [4.54, 6.25], [3.76, 6.69], [0.86, 2.51], [2.08, 5.7], [1.99, 1.82], [8.19, 5.31], [1.33, 2.27], [6.26, 2.42], [3.17, 0.56], [6.83, 1.7], [4.17, 7.99], [1.48, 2.63], [7.28, 2.92], [4.02, 7.83], [6.8, 1.84], [6.58, 1.7], [8.9, 3.06]]'
tool('kmeans', 'multivariate', 'k-means clustering, one step at a time', 'k-means', 'Press Next step. Points join the nearest center, then each center moves to the middle of its points.', r'''
## k-means, one step at a time

''' + cols(r'''
```{ojs}
viewof k = Inputs.range([2, 5], {value: 3, step: 1, label: "Clusters k"})
viewof steps = Inputs.button([["Next step", v => v + 1], ["Start over", () => 0]], {value: 0})
pts = ''' + KM + r'''
run = {
  let centers = pts.slice(0, k).map(p => [...p]), group = pts.map(() => 0), moved = true, done = 0;
  for (let s = 0; s < steps && moved; s++) {
    group = pts.map(p => d3.minIndex(centers, c => (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2));
    const next = centers.map((c, j) => { const m = pts.filter((p, i) => group[i] === j); return m.length ? [d3.mean(m, p => p[0]), d3.mean(m, p => p[1])] : c; });
    moved = next.some((c, j) => c[0] !== centers[j][0] || c[1] !== centers[j][1]);
    centers = next; done = s + 1;
  }
  const wss = steps === 0 ? NaN : d3.sum(pts, (p, i) => (p[0] - centers[group[i]][0]) ** 2 + (p[1] - centers[group[i]][1]) ** 2);
  return {centers, group, done, moved, wss};
}
```
''', r'''
```{ojs}
Plot.plot({
  width: 560, height: 380, style: {fontSize: "18px"},
  x: {label: "x", domain: [0, 10]}, y: {label: "y", domain: [0, 9]},
  color: {domain: d3.range(5), range: ["#1a73e8", "#e8710a", "#188038", "#a142f4", "#5f6368"]},
  ariaLabel: `${pts.length} points in ${k} clusters after ${run.done} steps`,
  marks: [
    Plot.dot(pts, {x: d => d[0], y: d => d[1], r: 7, fill: (d, i) => steps ? run.group[i] : 4, symbol: (d, i) => steps ? run.group[i] : 0}),
    Plot.dot(run.centers, {x: d => d[0], y: d => d[1], r: 14, symbol: "cross", fill: "#202124", stroke: "white", strokeWidth: 2})
  ]
})
```
''') + r'''

::: {aria-live="polite"}
${steps === 0 ? `Start: ${k} centers (black crosses) sit on the first ${k} points. Press Next step.` : `After ${run.done} ${run.done === 1 ? "step" : "steps"}: within-cluster sum of squares **${run.wss.toFixed(3)}**. ${run.moved ? "The centers are still moving." : "Nothing moved: the algorithm has converged."}`}

<small>In R: <code>kmeans(x, centers = x[1:${k}, ], algorithm = "Lloyd")</code>. Made-up data.</small>
:::
''')

KNN = '[[3.5, 3.6, "A"], [3.73, 3.7, "A"], [3.26, 3.23, "A"], [1.05, 2.78, "A"], [2.03, 3.16, "A"], [2.39, 3.8, "A"], [4.06, 3.4, "A"], [3.41, 3.12, "A"], [2.42, 2.79, "A"], [2.36, 3.5, "A"], [3.02, 3.76, "A"], [1.27, 4.15, "A"], [2.01, 2.05, "A"], [2.74, 2.27, "A"], [3.38, 2.25, "A"], [1.61, 1.9, "A"], [4.71, 3.06, "A"], [1.48, 3.01, "A"], [0.98, 5.33, "A"], [1.02, 3.62, "A"], [6.71, 3.11, "B"], [6.39, 6.3, "B"], [6.61, 5.34, "B"], [7.23, 5.21, "B"], [6.44, 4.84, "B"], [6.82, 3.78, "B"], [7.03, 4.34, "B"], [4.58, 5.47, "B"], [8.2, 6.25, "B"], [5.33, 5.91, "B"], [5.41, 4.84, "B"], [6.12, 1.99, "B"], [6.25, 3.66, "B"], [5.09, 3.08, "B"], [4.03, 3.77, "B"], [7.07, 7.17, "B"], [5.97, 6.42, "B"], [5.66, 2.51, "B"], [6.19, 5.58, "B"], [5.44, 5.39, "B"]]'
tool('knn', 'multivariate', 'k-nearest neighbors classification', 'Nearest neighbors', 'Change k. Small k follows every point; large k draws a smoother boundary.', r'''
## k-nearest neighbors

''' + cols(r'''
```{ojs}
viewof k = Inputs.range([1, 15], {value: 5, step: 2, label: "Neighbors k"})
pts = ''' + KNN + r'''
vote = (x, y, skip) => { const near = d3.sort(d3.range(pts.length).filter(i => i !== skip), i => (pts[i][0] - x) ** 2 + (pts[i][1] - y) ** 2).slice(0, k); return d3.sum(near, i => pts[i][2] === "B") > k / 2 ? "B" : "A"; }
loo = d3.mean(pts, (p, i) => vote(p[0], p[1], i) === p[2])
cells = d3.range(0, 9.01, 0.15).flatMap(x => d3.range(0, 8.01, 0.15).map(y => ({x, y, c: vote(x, y, -1)})))
```
''', r'''
```{ojs}
Plot.plot({
  width: 560, height: 400, style: {fontSize: "18px"},
  x: {label: "x₁", domain: [0, 9]}, y: {label: "x₂", domain: [0, 8]},
  color: {domain: ["A", "B"], range: ["#1a73e8", "#e8710a"]},
  ariaLabel: `Decision regions for k = ${k}. Leave-one-out accuracy ${(100 * loo).toFixed(1)} percent.`,
  marks: [
    Plot.dot(cells, {x: "x", y: "y", r: 2, fill: "c", fillOpacity: 0.35}),
    Plot.dot(pts, {x: d => d[0], y: d => d[1], r: 8, fill: d => d[2], symbol: d => d[2], stroke: "white", strokeWidth: 1.5})
  ]
})
```
''') + r'''

::: {aria-live="polite"}
k = ${k}. Leave-one-out accuracy: **${(100 * loo).toFixed(1)}%** (each point classified by its ${k} nearest other points). Circles: class A. Crosses: class B.

<small>In R: <code>class::knn.cv(x, labels, k = ${k})</code>. Made-up data.</small>
:::
''')

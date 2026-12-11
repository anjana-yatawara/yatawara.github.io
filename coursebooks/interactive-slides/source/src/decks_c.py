"""Part C: recipes for introductory courses."""
from decks_a import deck, LIVE, D
def recipe(slug, title, deck_title, level, say, body, **kw):
    deck('r-' + slug, title, body, head=LIVE.format(title=deck_title), kind='recipe', level=level, deck_title=deck_title, say=say, new=[], **kw)

recipe('histogram', 'Histogram bins', 'How many bins?', 'Intro', 'The same data look different with different bins.', r'''
## How many bins?

```{ojs}
data = d3.range(300).map(d3.randomGamma.source(d3.randomLcg(7))(2, 10))
viewof bins = Inputs.range([4, 60], {value: 10, step: 1, label: "Number of bins"})
```

```{ojs}
Plot.plot({
  width: 950, height: 400, style: {fontSize: "18px"},
  x: {domain: [0, 100], label: "Waiting time (minutes)"}, y: {label: "Count"},
  ariaLabel: `Histogram of 300 waiting times with ${bins} bins`,
  marks: [
    Plot.rectY(data, Plot.binX({y: "count"}, {x: d => d, thresholds: d3.range(0, 100.01, 100 / bins), fill: "#1a73e8"})),
    Plot.ruleY([0])
  ]
})
```

Simulated data: 300 waiting times. Each bin is ${(100 / bins).toFixed(1)} minutes wide.
''')

recipe('mean-median', 'Mean and median', 'Mean and median', 'Intro', 'One extreme value pulls the mean. The median stays.', r'''
## Move one value

```{ojs}
viewof last = Inputs.range([40, 200], {value: 60, step: 1, label: "Tenth value"})
data = [42, 45, 47, 48, 50, 51, 53, 55, 58, last]
```

```{ojs}
Plot.plot({
  width: 950, height: 280, marginTop: 60, style: {fontSize: "18px"},
  x: {domain: [30, 205], label: "Value"},
  ariaLabel: `Ten values. The mean is ${d3.mean(data).toFixed(1)} and the median is ${d3.median(data).toFixed(1)}.`,
  marks: [
    Plot.dot(data, Plot.dodgeY({x: d => d, r: 10, fill: "#1a73e8"})),
    Plot.ruleX([d3.mean(data)], {stroke: "#e8710a", strokeWidth: 5}),
    Plot.ruleX([d3.median(data)], {stroke: "#202124", strokeWidth: 4, strokeDasharray: "8 6"}),
    Plot.text([d3.mean(data)], {x: d => d, text: ["mean"], frameAnchor: "top", dy: -50, fontSize: 18}),
    Plot.text([d3.median(data)], {x: d => d, text: ["median"], frameAnchor: "top", dy: -26, fontSize: 18})
  ]
})
```

::: {aria-live="polite"}
Mean (solid line): **${d3.mean(data).toFixed(1)}**. Median (dashed line): **${d3.median(data).toFixed(1)}**.
:::
''')

recipe('binomial', 'Binomial and normal', 'The binomial distribution', 'Intro', 'With more trials, the bars take the shape of a normal curve.', r'''
## The binomial distribution

```{ojs}
jstat = require("jstat@1.9.6")
viewof n = Inputs.range([1, 100], {value: 20, step: 1, label: "Trials n"})
viewof p = Inputs.range([0.01, 0.99], {value: 0.3, step: 0.01, label: "Probability p"})
viewof curve = Inputs.toggle({label: "Normal curve"})
```

```{ojs}
bars = d3.range(n + 1).map(k => ({k, prob: jstat.binomial.pdf(k, n, p)}))
Plot.plot({
  width: 950, height: 340, style: {fontSize: "18px"},
  x: {label: "Number of successes"}, y: {label: "Probability"},
  ariaLabel: `Binomial distribution with ${n} trials and success probability ${p}`,
  marks: [
    Plot.rectY(bars, {x1: d => d.k - 0.4, x2: d => d.k + 0.4, y: "prob", fill: "#1a73e8"}),
    curve ? Plot.line(d3.range(0, n + 0.01, n / 400), {x: d => d, y: d => jstat.normal.pdf(d, n * p, Math.sqrt(n * p * (1 - p))), stroke: "#e8710a", strokeWidth: 4}) : null,
    Plot.ruleY([0])
  ]
})
```

Mean np = **${(n * p).toFixed(1)}**. Standard deviation = **${Math.sqrt(n * p * (1 - p)).toFixed(2)}**.
''')

recipe('confidence-intervals', 'Confidence interval coverage', 'What does 95% confident mean?', 'Intro', 'About 95 of 100 intervals contain the true mean. The level changes the width.', r'''
## 100 samples, 100 intervals

```{ojs}
jstat = require("jstat@1.9.6")
viewof level = Inputs.range([80, 99], {value: 95, step: 1, label: "Confidence level (%)"})
viewof n = Inputs.range([5, 100], {value: 25, step: 5, label: "Sample size n"})
viewof again = Inputs.button("100 new samples")
```

```{ojs}
cis = {
  const draw = d3.randomNormal.source(d3.randomLcg(again + 1))(50, 10);
  const half = jstat.normal.inv(1 - (1 - level / 100) / 2, 0, 1) * 10 / Math.sqrt(n);
  return d3.range(100).map(i => {
    const mean = d3.mean(d3.range(n), draw);
    return {i, lo: mean - half, hi: mean + half, hit: Math.abs(mean - 50) <= half};
  });
}
hits = cis.filter(d => d.hit).length
```

```{ojs}
Plot.plot({
  width: 950, height: 295, style: {fontSize: "16px"},
  x: {domain: [32, 68], label: "Score"}, y: {axis: null},
  ariaLabel: `One hundred confidence intervals. ${hits} contain the true mean of 50.`,
  marks: [
    Plot.ruleY(cis, {y: "i", x1: "lo", x2: "hi", stroke: d => d.hit ? "#1a73e8" : "#e8710a", strokeWidth: d => d.hit ? 2 : 5}),
    Plot.ruleX([50], {stroke: "#202124", strokeWidth: 2})
  ]
})
```

::: {aria-live="polite"}
**${hits} of 100** intervals contain μ = 50. The ones that miss are thick and orange.
:::
''')

recipe('p-value', 'The p-value as an area', 'What is a p-value?', 'Intro', 'The p-value is the area at least as extreme as what we saw.', r'''
## The p-value is an area

```{ojs}
jstat = require("jstat@1.9.6")
viewof zobs = Inputs.range([-4, 4], {value: 1.8, step: 0.01, label: "Observed z"})
viewof tails = Inputs.radio(["Two-sided", "Greater", "Less"], {value: "Two-sided", label: "Alternative"})
```

```{ojs}
extreme = d => tails === "Two-sided" ? Math.abs(d) >= Math.abs(zobs) : tails === "Greater" ? d >= zobs : d <= zobs
pvalue = tails === "Two-sided" ? 2 * (1 - jstat.normal.cdf(Math.abs(zobs), 0, 1))
       : tails === "Greater" ? 1 - jstat.normal.cdf(zobs, 0, 1)
       : jstat.normal.cdf(zobs, 0, 1)
grid = d3.range(-4.5, 4.51, 0.01)
```

```{ojs}
Plot.plot({
  width: 950, height: 330, style: {fontSize: "18px"},
  x: {label: "z"}, y: {label: "Density"},
  ariaLabel: `Standard normal curve with the ${tails} tail area beyond z = ${zobs} shaded`,
  marks: [
    Plot.areaY(grid, {x: d => d, y: d => extreme(d) ? jstat.normal.pdf(d, 0, 1) : 0, fill: "#e8710a", fillOpacity: 0.6}),
    Plot.line(grid, {x: d => d, y: d => jstat.normal.pdf(d, 0, 1), stroke: "#1a73e8", strokeWidth: 3}),
    Plot.ruleX([zobs], {stroke: "#202124", strokeWidth: 2}),
    Plot.ruleY([0])
  ]
})
```

::: {aria-live="polite"}
p-value = **${pvalue.toFixed(4)}**
:::
''')

recipe('power', 'Power', 'Power of a test', 'Intro', 'A bigger effect or a bigger sample moves the curves apart, and power goes up.', r'''
## Power

```{ojs}
jstat = require("jstat@1.9.6")
viewof effect = Inputs.range([0, 1.5], {value: 0.5, step: 0.05, label: "Effect (in SDs)"})
viewof n = Inputs.range([5, 200], {value: 20, step: 5, label: "Sample size n"})
viewof alpha = Inputs.radio([0.01, 0.05, 0.1], {value: 0.05, label: "α"})
```

```{ojs}
shift = effect * Math.sqrt(n)
crit = jstat.normal.inv(1 - alpha, 0, 1)
power = 1 - jstat.normal.cdf(crit - shift, 0, 1)
grid = d3.range(-4, 9.01, 0.02)
```

```{ojs}
Plot.plot({
  width: 950, height: 300, style: {fontSize: "18px"},
  x: {label: "Test statistic z"}, y: {label: "Density"},
  ariaLabel: `Sampling distributions of the test statistic under the null and the alternative. Power is ${(100 * power).toFixed(0)} percent.`,
  marks: [
    Plot.areaY(grid.filter(d => d >= crit), {x: d => d, y: d => jstat.normal.pdf(d, shift, 1), fill: "#1a73e8", fillOpacity: 0.4}),
    Plot.line(grid, {x: d => d, y: d => jstat.normal.pdf(d, 0, 1), stroke: "#5f6368", strokeWidth: 3, strokeDasharray: "8 6"}),
    Plot.line(grid, {x: d => d, y: d => jstat.normal.pdf(d, shift, 1), stroke: "#1a73e8", strokeWidth: 3}),
    Plot.ruleX([crit], {stroke: "#202124", strokeWidth: 2}),
    Plot.ruleY([0])
  ]
})
```

::: {aria-live="polite"}
One-sided z test. Dashed: no effect. Solid: a real effect of this size. Shaded area = power = **${(100 * power).toFixed(0)}%**
:::
''')

recipe('correlation', 'Correlation', 'What does r look like?', 'Intro', 'The same 200 points, reshaped to any correlation.', r'''
## What does r look like?

```{ojs}
base = {
  const z = d3.randomNormal.source(d3.randomLcg(3))(0, 1);
  return d3.range(200).map(() => ({x: z(), e: z()}));
}
viewof r = Inputs.range([-1, 1], {value: 0.6, step: 0.01, label: "Population ρ"})
pts = base.map(d => ({x: d.x, y: r * d.x + Math.sqrt(1 - r * r) * d.e}))
rs = {
  const mx = d3.mean(pts, d => d.x), my = d3.mean(pts, d => d.y);
  return d3.sum(pts, d => (d.x - mx) * (d.y - my)) / Math.sqrt(d3.sum(pts, d => (d.x - mx) ** 2) * d3.sum(pts, d => (d.y - my) ** 2));
}
```

```{ojs}
Plot.plot({
  width: 560, height: 420, style: {fontSize: "18px"},
  x: {domain: [-3.5, 3.5], label: "x"}, y: {domain: [-3.5, 3.5], label: "y"},
  ariaLabel: `Scatterplot of 200 points. Their correlation is ${rs.toFixed(2)}.`,
  marks: [
    Plot.dot(pts, {x: "x", y: "y", r: 5, fill: "#1a73e8", fillOpacity: 0.7})
  ]
})
```

::: {aria-live="polite"}
Correlation of these 200 points: **r = ${rs.toFixed(2)}**. The slider sets the correlation ρ of the population they come from.
:::
''')

recipe('bayes', 'A positive test', 'What does a positive test mean?', 'Intro', 'Count people, not probabilities. Most positives can be healthy people.', r'''
## 1000 people take a test

```{ojs}
viewof prev = Inputs.range([1, 50], {value: 2, step: 1, label: "Have the disease (%)"})
viewof sens = Inputs.range([50, 100], {value: 90, step: 1, label: "Sensitivity (%)"})
viewof spec = Inputs.range([50, 100], {value: 91, step: 1, label: "Specificity (%)"})
```

```{ojs}
sick = 10 * prev
truePos = Math.round(sick * sens / 100)
falsePos = Math.round((1000 - sick) * (1 - spec / 100))
people = d3.range(1000).map(i => ({
  col: i % 50, row: Math.floor(i / 50),
  group: i < truePos ? "Sick, positive" : i < sick ? "Sick, negative" : i < sick + falsePos ? "Healthy, positive" : "Healthy, negative"
}))
```

```{ojs}
Plot.plot({
  width: 950, height: 250, marginTop: 10, marginBottom: 10, marginLeft: 20, style: {fontSize: "16px"},
  x: {axis: null}, y: {axis: null, reverse: true},
  color: {domain: ["Sick, positive", "Sick, negative", "Healthy, positive", "Healthy, negative"], range: ["#e8710a", "#202124", "#1a73e8", "#80868b"]},
  symbol: {domain: ["Sick, positive", "Sick, negative", "Healthy, positive", "Healthy, negative"], range: ["circle", "times", "triangle", "square"]},
  ariaLabel: `One thousand people: ${truePos} sick with a positive test, ${falsePos} healthy with a positive test`,
  marks: [Plot.dot(people, {x: "col", y: "row", fill: "group", stroke: "group", symbol: "group", r: 3.5})]
})
```

::: {aria-live="polite"}
● sick, positive: ${truePos}. ✕ sick, negative: ${sick - truePos}. ▲ healthy, positive: ${falsePos}. ■ healthy, negative: ${1000 - sick - falsePos}. Of the ${truePos + falsePos} positive tests, ${truePos} are sick people: **${(100 * truePos / (truePos + falsePos)).toFixed(0)}%**
:::
''')

recipe('bootstrap', 'The bootstrap', 'The bootstrap', 'Intro', 'Resample the sample. The means pile up into a sampling distribution.', r'''
## Resample the sample

```{ojs}
sample = d3.range(20).map(d3.randomGamma.source(d3.randomLcg(11))(2, 5)).map(d => Math.round(d))
viewof reps = Inputs.button(
  [["Add 1", v => v + 1], ["Add 500", v => v + 500], ["Start again", () => 0]],
  {value: 0, label: "Resamples"}
)
```

```{ojs}
boot = {
  const pick = d3.randomInt.source(d3.randomLcg(5))(sample.length);
  return d3.range(reps).map(() => d3.mean(sample, () => sample[pick()]));
}
```

```{ojs}
Plot.plot({
  width: 950, height: 310, style: {fontSize: "18px"},
  x: {domain: [4, 18], label: "Mean of a resample"}, y: {label: "Count"},
  ariaLabel: `Histogram of ${reps} bootstrap means around the sample mean ${d3.mean(sample).toFixed(1)}`,
  marks: [
    Plot.rectY(boot, Plot.binX({y: "count"}, {x: d => d, thresholds: d3.range(4, 18.01, 0.25), fill: "#1a73e8"})),
    Plot.ruleX([d3.mean(sample)], {stroke: "#e8710a", strokeWidth: 4}),
    Plot.ruleY([0])
  ]
})
```

::: {aria-live="polite"}
Sample mean: ${d3.mean(sample).toFixed(1)}. 95% interval from ${reps} resamples: **${reps >= 100 ? d3.quantile(boot, 0.025).toFixed(1) + " to " + d3.quantile(boot, 0.975).toFixed(1) : "add at least 100"}**
:::
''')

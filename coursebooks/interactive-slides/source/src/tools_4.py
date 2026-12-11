"""New tools, batch 4: nonparametric methods and design of experiments."""
from tools_1 import tool, cols, FMTP, LOGFACT

RANK = 'rank = v => { const o = d3.range(v.length).sort((i, j) => v[i] - v[j]), r = new Array(v.length); for (let i = 0; i < o.length;) { let j = i; while (j + 1 < o.length && v[o[j + 1]] === v[o[i]]) j++; for (let k = i; k <= j; k++) r[o[k]] = (i + j) / 2 + 1; i = j + 1; } return r; }'

# ---------------------------------------------------------------- nonparametric
tool('permutation', 'nonparametric', 'Permutation test, done exactly', 'Permutation test', 'Shift one group. The p-value counts every possible way to split the data.', r'''
## Permutation test

```{ojs}
viewof shift = Inputs.range([-8, 8], {value: 0, step: 0.5, label: "Shift group B by"})
''' + FMTP + r'''
a = [23, 31, 27, 35, 29, 33, 26, 30, 34, 28]
b = [25, 22, 28, 24, 21, 27, 26, 23, 20, 25].map(v => v + shift)
obs = d3.mean(a) - d3.mean(b)
diffs = {
  const all = [...a, ...b], N = all.length, k = a.length, total = d3.sum(all), out = [];
  const pick = (start, left, sum) => {
    if (left === 0) { out.push(sum / k - (total - sum) / (N - k)); return; }
    for (let i = start; i <= N - left; i++) pick(i + 1, left - 1, sum + all[i]);
  };
  pick(0, k, 0);
  return out;
}
hits = diffs.filter(d => Math.abs(d) >= Math.abs(obs) - 1e-9).length
top = Math.max(1, d3.max(diffs, Math.abs))
bins = d3.bin().domain([-top, top]).thresholds(d3.range(51).map(i => -top + 2 * top * i / 50))(diffs)
```

```{ojs}
Plot.plot({
  width: 950, height: 300, style: {fontSize: "18px"}, marginLeft: 80,
  x: {label: "Difference in means (A − B) after reshuffling", domain: [-top, top]}, y: {label: "Splits"},
  ariaLabel: `Histogram of the difference in means over all ${diffs.length} splits. Observed difference ${obs.toFixed(2)}.`,
  marks: [
    Plot.rectY(bins, {x1: "x0", x2: "x1", y: d => d.length, fill: d => Math.min(Math.abs(d.x0), Math.abs(d.x1)) >= Math.abs(obs) - 1e-9 ? "#1a73e8" : "#d2e3fc", stroke: "#5f6368", strokeWidth: 0.5}),
    Plot.ruleX([obs, -obs], {stroke: "#e8710a", strokeWidth: 3}),
    Plot.ruleY([0])
  ]
})
```

::: {aria-live="polite"}
Observed difference: **${obs.toFixed(2)}**. Of all ${diffs.length.toLocaleString("en-US")} ways to split these 20 values into two groups of 10, ${hits.toLocaleString("en-US")} give a difference at least this big (either sign). Exact p-value ${ptext(hits / diffs.length)}.
:::
''')

tool('sign-test', 'nonparametric', 'Sign test: count the pluses', 'Sign test', 'Shift the paired differences. The test only counts how many are positive.', r'''
## Sign test: count the pluses

```{ojs}
viewof shift = Inputs.range([-3, 3], {value: 0, step: 0.1, label: "Shift every difference"})
''' + LOGFACT + '\n' + FMTP + r'''
base = [1.2, -0.4, 2.1, 0.8, 1.5, -0.9, 0.6, 1.9, 0.3, -0.2, 1.1, 0.7]
d = base.map(v => Math.round((v + shift) * 1e9) / 1e9)
k = d.filter(v => v > 0).length
m = d.filter(v => v !== 0).length
dens = d3.range(m + 1).map(i => Math.exp(logfact[m] - logfact[i] - logfact[m - i] - m * Math.LN2))
pval = m === 0 ? 1 : Math.min(1, d3.sum(dens.filter(v => v <= dens[k] * (1 + 1e-7))))
```

```{ojs}
Plot.plot({
  width: 950, height: 260, style: {fontSize: "18px"},
  x: {label: "Difference (after − before)", domain: [-4, 6]}, y: {axis: null},
  ariaLabel: `${d.length} paired differences: ${k} positive, ${m - k} negative, ${d.length - m} zero`,
  marks: [
    Plot.ruleX([0], {stroke: "#202124", strokeWidth: 2}),
    Plot.dot(d, Plot.dodgeY({x: v => v, r: 12, fill: v => v > 0 ? "#1a73e8" : v < 0 ? "#e8710a" : "#9aa0a6", symbol: v => v > 0 ? "plus" : v < 0 ? "times" : "circle"}))
  ]
})
```

::: {aria-live="polite"}
${m} nonzero differences, **${k}** positive (blue +). If nothing changed, each is positive with chance 1/2. Two-sided p-value ${ptext(pval)}.

<small>In R: <code>binom.test(${k}, ${m})</code>. Zeros are dropped. Made-up data.</small>
:::
''')

tool('rank-sum', 'nonparametric', 'Wilcoxon rank-sum test', 'Rank-sum test', 'Shift group B. Only the order of the values matters.', r'''
## Wilcoxon rank-sum test

```{ojs}
viewof shift = Inputs.range([-10, 10], {value: 0, step: 1, label: "Shift group B by"})
''' + FMTP + '\n' + RANK + r'''
a = [12.3, 15.3, 9.3, 18.3, 14.3, 11.3, 16.3, 13.3]
b = [10.7, 8.7, 13.7, 7.7, 11.7, 9.7, 12.7].map(v => v + shift)
r = rank([...a, ...b])
W = d3.sum(r.slice(0, a.length)) - a.length * (a.length + 1) / 2
counts = {
  const m = a.length, n = b.length, f = d3.range(m + 1).map(() => d3.range(n + 1).map(() => null));
  const g = (i, j) => { if (f[i][j]) return f[i][j]; const out = new Array(i * j + 1).fill(0);
    if (i === 0 || j === 0) out[0] = 1;
    else { g(i - 1, j).forEach((c, u) => out[u + j] += c); g(i, j - 1).forEach((c, u) => out[u] += c); }
    return f[i][j] = out; };
  return g(m, n);
}
total = d3.sum(counts)
lower = q => d3.sum(counts.slice(0, Math.max(0, q + 1))) / total
pval = Math.min(1, 2 * (W > a.length * b.length / 2 ? 1 - lower(W - 1) : lower(W)))
pts = [...a.map((v, i) => ({g: "A", v, r: r[i]})), ...b.map((v, i) => ({g: "B", v, r: r[a.length + i]}))]
```

```{ojs}
Plot.plot({
  width: 950, height: 230, style: {fontSize: "18px"}, marginLeft: 50,
  x: {label: "Value", domain: [-5, 32]}, y: {label: null, domain: ["A", "B"]},
  ariaLabel: `Group A and group B values with their ranks. W = ${W}.`,
  marks: [
    Plot.dot(pts, {x: "v", y: "g", r: 12, fill: d => d.g === "A" ? "#1a73e8" : "#e8710a"}),
    Plot.text(pts, {x: "v", y: "g", text: "r", fill: "white", fontSize: 13, fontWeight: 700})
  ]
})
```

::: {aria-live="polite"}
Numbers in the dots are ranks. W = (sum of A's ranks) − 36 = **${W}**. Exact two-sided p-value ${ptext(pval)}.

<small>In R: <code>wilcox.test(a, b)</code>. Also called the Mann–Whitney test. Made-up data.</small>
:::
''')

tool('spearman', 'nonparametric', 'Spearman versus Pearson correlation', 'Spearman and Pearson', 'Drag the last point far away. Pearson jumps; Spearman only sees ranks.', r'''
## Spearman versus Pearson

''' + cols(r'''
```{ojs}
viewof last = Inputs.range([-20, 30], {value: 12, step: 0.5, label: "Last point's y"})
''' + RANK + r'''
x = d3.range(1, 13)
y = [2.1, 2.9, 3.4, 4.8, 5.1, 6.3, 6.8, 8.2, 8.9, 9.6, 11.0, last]
cor = (u, v) => { const mu = d3.mean(u), mv = d3.mean(v); return d3.sum(u, (a, i) => (a - mu) * (v[i] - mv)) / Math.sqrt(d3.sum(u, a => (a - mu) ** 2) * d3.sum(v, b => (b - mv) ** 2)); }
pearson = cor(x, y)
spearman = cor(rank(x), rank(y))
```
''', r'''
```{ojs}
Plot.plot({
  width: 560, height: 360, style: {fontSize: "18px"},
  x: {label: "x", domain: [0, 13]}, y: {label: "y", domain: [-21, 31]},
  ariaLabel: `Scatter plot of 12 points. The last point is at y = ${last}.`,
  marks: [
    Plot.dot(x.slice(0, 11), {x: d => d, y: (d, i) => y[i], r: 7, fill: "#1a73e8"}),
    Plot.dot([12], {x: d => d, y: last, r: 11, symbol: "times", stroke: "#e8710a", strokeWidth: 4})
  ]
})
```
''') + r'''

::: {aria-live="polite"}
Pearson r = **${pearson.toFixed(3)}**. Spearman ρ = **${spearman.toFixed(3)}**. Spearman is Pearson computed on the ranks.

<small>In R: <code>cor(x, y)</code> and <code>cor(x, y, method = "spearman")</code>.</small>
:::
''')

WAIT = '[2.1, 3.5, 0.8, 5.9, 1.7, 4.2, 2.8, 7.4, 1.2, 3.1, 9.8, 2.4, 0.5, 4.9, 3.8, 1.9, 6.3, 2.6, 1.4, 12.1]'
tool('ks', 'nonparametric', 'Empirical CDF and the KS distance', 'The KS distance', 'Fit a normal curve by hand. D is the biggest vertical gap.', r'''
## Empirical CDF and the KS distance

''' + cols(r'''
```{ojs}
jstat = require("jstat@1.9.6")
viewof mu = Inputs.range([0, 10], {value: 4, step: 0.1, label: "Normal mean"})
viewof sigma = Inputs.range([0.5, 6], {value: 3, step: 0.1, label: "Normal SD"})
x = ''' + WAIT + r'''.sort((p, q) => p - q)
n = x.length
F = v => jstat.normal.cdf(v, mu, sigma)
gaps = x.map((v, i) => ({v, up: (i + 1) / n - F(v), down: F(v) - i / n}))
worst = d3.greatest(gaps, g => Math.max(g.up, g.down))
D = Math.max(worst.up, worst.down)
```
''', r'''
```{ojs}
Plot.plot({
  width: 560, height: 360, style: {fontSize: "18px"},
  x: {label: "Waiting time (min)", domain: [-2, 14]}, y: {label: "Fraction at or below", domain: [0, 1]},
  ariaLabel: `Empirical CDF of ${n} values and a normal CDF. Largest gap D = ${D.toFixed(3)} at ${worst.v}.`,
  marks: [
    Plot.line([[-2, 0], ...x.map((v, i) => [v, (i + 1) / n]), [14, 1]], {curve: "step-after", stroke: "#1a73e8", strokeWidth: 3}),
    Plot.line(d3.range(-2, 14.01, 0.05), {x: d => d, y: F, stroke: "#e8710a", strokeWidth: 3, strokeDasharray: "8 6"}),
    Plot.ruleX([worst.v], {y1: worst.up >= worst.down ? F(worst.v) : x.indexOf(worst.v) / n, y2: worst.up >= worst.down ? (x.indexOf(worst.v) + 1) / n : F(worst.v), stroke: "#202124", strokeWidth: 4})
  ]
})
```
''') + r'''

::: {aria-live="polite"}
D = **${D.toFixed(3)}** at x = ${worst.v} (black bar). A rough 5% cutoff for large samples is 1.36/√n = ${(1.36 / Math.sqrt(n)).toFixed(3)}.

<small>In R: <code>ks.test(x, "pnorm", ${mu}, ${sigma})</code>. Made-up data. Choosing μ and σ from the same data makes the usual p-value too large.</small>
:::
''')

# ---------------------------------------------------------------- design of experiments
AGES = '[23, 25, 28, 31, 33, 35, 38, 40, 42, 45, 47, 50, 52, 55, 58, 61, 63, 66, 69, 72]'
tool('random-assignment', 'design', 'Random assignment balances the groups', 'Random assignment', 'Let volunteers pick, then split at random. Watch the age gap between groups.', r'''
## Random assignment balances groups

```{ojs}
viewof how = Inputs.radio(["Volunteers choose", "Random split"], {value: "Volunteers choose", label: "Who gets the treatment?"})
viewof seed = Inputs.button("Split again", {value: 1, reduce: v => v + 1, disabled: how !== "Random split"})
ages = ''' + AGES + r'''
split = s => { const r = d3.randomLcg(s), o = d3.range(20); for (let i = 19; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [o[i], o[j]] = [o[j], o[i]]; } return new Set(o.slice(0, 10)); }
treat = how === "Volunteers choose" ? new Set(d3.range(10, 20)) : split(seed)
pts = ages.map((v, i) => ({age: v, g: treat.has(i) ? "Treatment" : "Control"}))
mt = d3.mean(pts.filter(d => d.g === "Treatment"), d => d.age)
mc = d3.mean(pts.filter(d => d.g === "Control"), d => d.age)
many = d3.range(2000).map(i => { const t = split(1e6 + i); return d3.mean([...t], j => ages[j]) - d3.mean(d3.range(20).filter(j => !t.has(j)), j => ages[j]); })
```

```{ojs}
Plot.plot({
  width: 950, height: 230, style: {fontSize: "18px"}, marginLeft: 110,
  x: {label: "Age", domain: [20, 75]}, y: {label: null, domain: ["Treatment", "Control"]},
  ariaLabel: `Ages in each group. Treatment mean ${mt.toFixed(1)}, control mean ${mc.toFixed(1)}.`,
  marks: [
    Plot.dot(pts, {x: "age", y: "g", r: 10, fill: d => d.g === "Treatment" ? "#1a73e8" : "#e8710a", symbol: d => d.g === "Treatment" ? "circle" : "square"}),
    Plot.tickX([{g: "Treatment", m: mt}, {g: "Control", m: mc}], {x: "m", y: "g", stroke: "#202124", strokeWidth: 4})
  ]
})
```

::: {aria-live="polite"}
Mean age: treatment ${mt.toFixed(1)}, control ${mc.toFixed(1)}. Gap: **${(mt - mc).toFixed(1)} years**. Over 2,000 simulated random splits the gap averages ${d3.mean(many).toFixed(1)}, and 95% of gaps fall between ${d3.quantile(many, 0.025).toFixed(1)} and ${d3.quantile(many, 0.975).toFixed(1)}.
:::
''')

BEFORE = '[142, 118, 135, 160, 127, 151, 139, 122, 147, 131]'
NOISE = '[1.2, -0.8, 0.5, -1.5, 2.0, -0.3, 0.9, -1.1, 0.4, -0.6]'
tool('pairing', 'design', 'Paired data: use the pairs', 'Paired designs', 'Same people, before and after. The paired test sees the change; the two-group test misses it.', r'''
## Paired data: use the pairs

''' + cols(r'''
```{ojs}
jstat = require("jstat@1.9.6")
viewof effect = Inputs.range([0, 8], {value: 3, step: 0.1, label: "Drop after treatment"})
''' + FMTP + r'''
before = ''' + BEFORE + r'''
after = before.map((v, i) => v - effect + ''' + NOISE + r'''[i])
diff = after.map((v, i) => v - before[i])
n = diff.length
tp = d3.mean(diff) / (d3.deviation(diff) / Math.sqrt(n))
pp = tp === 0 ? 1 : 2 * jstat.studentt.cdf(-Math.abs(tp), n - 1)
va = d3.variance(after) / n
vb = d3.variance(before) / n
tw = (d3.mean(after) - d3.mean(before)) / Math.sqrt(va + vb)
dfw = (va + vb) ** 2 / (va ** 2 / (n - 1) + vb ** 2 / (n - 1))
pw = tw === 0 ? 1 : 2 * jstat.studentt.cdf(-Math.abs(tw), dfw)
```
''', r'''
```{ojs}
Plot.plot({
  width: 560, height: 360, style: {fontSize: "18px"},
  x: {domain: ["Before", "After"], label: null, padding: 0.4}, y: {label: "Blood pressure", domain: [105, 165]},
  ariaLabel: `Ten people measured before and after. Average change ${d3.mean(diff).toFixed(2)}.`,
  marks: [
    Plot.link(before, {x1: () => "Before", x2: () => "After", y1: d => d, y2: (d, i) => after[i], stroke: "#5f6368", strokeWidth: 2}),
    Plot.dot(before, {x: () => "Before", y: d => d, r: 7, fill: "#1a73e8"}),
    Plot.dot(after, {x: () => "After", y: d => d, r: 7, fill: "#e8710a"})
  ]
})
```
''') + r'''

::: {aria-live="polite"}
Paired t = **${tp.toFixed(2)}** on ${n - 1} df, p-value ${ptext(pp)}. Ignoring the pairs (Welch): t = **${tw.toFixed(2)}**, p-value ${ptext(pw)}.

<small>In R: <code>t.test(after, before, paired = TRUE)</code> versus <code>t.test(after, before)</code>. Made-up data.</small>
:::
''')

tool('factorial', 'design', 'Two factors at once: the 2 × 2 design', 'Factorial designs', 'Set two effects and their interaction. Parallel lines mean no interaction.', r'''
## Two factors: the 2 × 2 design

''' + cols(r'''
```{ojs}
viewof fe = Inputs.range([-5, 10], {value: 5, step: 0.5, label: "Fertilizer effect"})
viewof we = Inputs.range([-5, 10], {value: 3, step: 0.5, label: "Water effect"})
viewof ie = Inputs.range([-10, 10], {value: 4, step: 0.5, label: "Interaction"})
cell = (f, w) => 20 + fe * f + we * w + ie * f * w
cells = [0, 1].flatMap(f => [0, 1].map(w => ({fert: f ? "Fertilizer" : "None", water: w ? "High" : "Low", y: cell(f, w)})))
```
''', r'''
```{ojs}
Plot.plot({
  width: 560, height: 360, style: {fontSize: "18px"},
  x: {domain: ["Low", "High"], label: "Water", padding: 0.3}, y: {label: "Mean yield", domain: [0, 50]},
  color: {domain: ["None", "Fertilizer"], range: ["#e8710a", "#1a73e8"]}, marginRight: 110,
  ariaLabel: `Interaction plot. Cell means: ${cells.map(c => `${c.fert}, ${c.water} water: ${c.y}`).join("; ")}.`,
  marks: [
    Plot.line(cells, {x: "water", y: "y", stroke: "fert", z: "fert", strokeWidth: 4}),
    Plot.dot(cells, {x: "water", y: "y", fill: "fert", symbol: "fert", r: 9}),
    Plot.text(cells.filter(c => c.water === "High"), {x: "water", y: "y", text: "fert", fill: "fert", dx: 16, textAnchor: "start", fontSize: 18})
  ]
})
```
''') + r'''

::: {aria-live="polite"}
Fertilizer adds ${cell(1, 0) - cell(0, 0)} with low water and ${cell(1, 1) - cell(0, 1)} with high water. The difference, **${ie}**, is the interaction. ${ie === 0 ? "The lines are parallel." : "The lines are not parallel."}

<small>In R: <code>interaction.plot(water, fertilizer, yield)</code> and <code>lm(yield ~ fertilizer * water)</code>.</small>
:::
''')

tool('sample-size', 'design', 'How many subjects do I need?', 'Sample size', 'Set the difference you care about, the noise and the power. Read off n per group.', r'''
## How many per group?

''' + cols(r'''
```{ojs}
jstat = require("jstat@1.9.6")
viewof delta = Inputs.range([1, 20], {value: 5, step: 0.5, label: "Difference"})
viewof sd = Inputs.range([1, 30], {value: 10, step: 0.5, label: "SD"})
viewof target = Inputs.range([50, 99], {value: 80, step: 1, label: "Power %"})
viewof alpha = Inputs.radio(["0.01", "0.05", "0.10"], {value: "0.05", label: "α"})
```
''', r'''
```{ojs}
a = +alpha
ptnc = (t, df, ncp) => {
  const w = 12 * Math.sqrt(2 * df) + 40, lo = Math.max(0, df - w), hi = df + w, m = 800, h = (hi - lo) / m;
  let s = 0;
  for (let i = 0; i <= m; i++) { const v = lo + i * h, c = i === 0 || i === m ? 1 : i % 2 ? 4 : 2; s += c * jstat.normal.cdf(t * Math.sqrt(v / df) - ncp, 0, 1) * jstat.chisquare.pdf(v, df); }
  return s * h / 3;
}
power = n => { const df = 2 * (n - 1); return 1 - ptnc(jstat.studentt.inv(1 - a / 2, df), df, delta / (sd * Math.sqrt(2 / n))); }
nt = { if (power(2) >= target / 100) return 2; let lo = 2, hi = 1e6; for (let i = 0; i < 70; i++) { const mid = (lo + hi) / 2; if (power(mid) < target / 100) lo = mid; else hi = mid; } return hi; }
nz = 2 * (jstat.normal.inv(1 - a / 2, 0, 1) + jstat.normal.inv(target / 100, 0, 1)) ** 2 * sd ** 2 / delta ** 2
top = Math.max(10, Math.ceil(2 * nt))
Plot.plot({
  width: 560, height: 330, style: {fontSize: "18px"},
  x: {label: "n per group", domain: [2, top]}, y: {label: "Power (%)", domain: [0, 100]},
  ariaLabel: `Power against sample size. ${Math.ceil(nt)} per group gives ${target} percent power.`,
  marks: [
    Plot.ruleY([target], {stroke: "#5f6368", strokeDasharray: "6 4"}),
    Plot.line(d3.range(81).map(i => 2 + (top - 2) * i / 80), {x: d => d, y: d => 100 * power(d), stroke: "#1a73e8", strokeWidth: 3}),
    Plot.dot([nt], {x: d => d, y: target, r: 9, fill: "#e8710a"})
  ]
})
```
''') + r'''

::: {aria-live="polite"}
Two-sample t test: ${nt === 2 ? "the smallest possible design," : `n = ${nt.toFixed(2)}, so`} **${Math.ceil(nt)} per group**. The normal shortcut 2(z<sub>1−α/2</sub> + z<sub>power</sub>)²σ²/δ² gives ${nz.toFixed(2)}, or ${Math.ceil(nz)}.

<small>In R: <code>power.t.test(delta = ${delta}, sd = ${sd}, power = ${target / 100}, sig.level = ${a})</code></small>
:::
''')

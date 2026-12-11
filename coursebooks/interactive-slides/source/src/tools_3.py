"""New tools, batch 3: regression."""
from tools_1 import tool, cols, FMTP

OLS = 'ols = (x, y) => { const mx = d3.mean(x), my = d3.mean(y), sxx = d3.sum(x, v => (v - mx) ** 2), b1 = d3.sum(x, (v, i) => (v - mx) * (y[i] - my)) / sxx; return {b0: my - b1 * mx, b1, sxx, mx}; }'
SIGN = 'pm = v => (v < 0 ? "− " : "+ ") + Math.abs(v).toFixed(3)'

tool('residuals', 'regression', 'Residual plots: spot what the line misses', 'Residual plots', 'Bend the data. The straight line still fits, but the residual plot shows the curve.', r'''
## Residual plots

```{ojs}
viewof bend = Inputs.range([0, 2], {value: 1, step: 0.05, label: "Curve in the data"})
''' + OLS + '\n' + SIGN + r'''
x = d3.range(1, 21)
e = [0.3, -0.8, 0.5, 1.1, -0.4, -1.2, 0.7, 0.2, -0.6, 0.9, -0.3, 0.4, -1.0, 0.6, 0.1, -0.7, 1.2, -0.2, 0.5, -0.9]
y = x.map((v, i) => 2 + 0.5 * v + bend * (v - 10.5) ** 2 / 10 + e[i])
fit = ols(x, y)
pts = x.map((v, i) => ({x: v, y: y[i], fitted: fit.b0 + fit.b1 * v, res: y[i] - fit.b0 - fit.b1 * v}))
r2 = 1 - d3.sum(pts, d => d.res ** 2) / d3.sum(y, v => (v - d3.mean(y)) ** 2)
```

:::: {.columns}
::: {.column width="50%"}
```{ojs}
Plot.plot({
  width: 500, height: 320, style: {fontSize: "18px"},
  x: {label: "x"}, y: {label: "y"},
  ariaLabel: `Scatter plot of 20 points with the least squares line`,
  marks: [
    Plot.line([1, 20], {x: d => d, y: d => fit.b0 + fit.b1 * d, stroke: "#e8710a", strokeWidth: 3}),
    Plot.dot(pts, {x: "x", y: "y", r: 7, fill: "#1a73e8"})
  ]
})
```
:::
::: {.column width="50%"}
```{ojs}
Plot.plot({
  width: 500, height: 320, style: {fontSize: "18px"},
  x: {label: "Fitted value"}, y: {label: "Residual"},
  ariaLabel: `Residuals against fitted values`,
  marks: [
    Plot.ruleY([0], {stroke: "#5f6368", strokeDasharray: "6 4"}),
    Plot.dot(pts, {x: "fitted", y: "res", r: 7, fill: "#1a73e8"})
  ]
})
```
:::
::::

::: {aria-live="polite"}
Line: ŷ = ${fit.b0.toFixed(3)} ${pm(fit.b1)}x. R² = **${r2.toFixed(3)}**.

<small>A U-shape on the right means a straight line misses a curve. In R: <code>plot(lm(y ~ x), which = 1)</code></small>
:::
''')

tool('r-squared', 'regression', 'R²: how much the line explains', 'R-squared', 'Add noise around the line. R² falls from 1 toward 0.', r'''
## What R² measures

''' + cols(r'''
```{ojs}
viewof noise = Inputs.range([0, 6], {value: 2, step: 0.1, label: "Noise"})
''' + OLS + r'''
x = d3.range(1, 21)
e = [0.3, -0.8, 0.5, 1.1, -0.4, -1.2, 0.7, 0.2, -0.6, 0.9, -0.3, 0.4, -1.0, 0.6, 0.1, -0.7, 1.2, -0.2, 0.5, -0.9]
y = x.map((v, i) => 3 + 0.8 * v + noise * e[i])
fit = ols(x, y)
my = d3.mean(y)
sst = d3.sum(y, v => (v - my) ** 2)
sse = d3.sum(x, (v, i) => (y[i] - fit.b0 - fit.b1 * v) ** 2)
```
''', r'''
```{ojs}
Plot.plot({
  width: 560, height: 360, style: {fontSize: "18px"},
  x: {label: "x"}, y: {label: "y", domain: [-5, 30]},
  ariaLabel: `Scatter plot with the least squares line and a dashed line at the mean of y`,
  marks: [
    Plot.ruleY([my], {stroke: "#5f6368", strokeDasharray: "6 4"}),
    Plot.line([1, 20], {x: d => d, y: d => fit.b0 + fit.b1 * d, stroke: "#e8710a", strokeWidth: 3}),
    Plot.dot(x, {x: d => d, y: (d, i) => y[i], r: 7, fill: "#1a73e8"})
  ]
})
```
''') + r'''

::: {aria-live="polite"}
Total spread around the mean (dashed): ${sst.toFixed(1)}. Left over around the line: ${sse.toFixed(1)}. R² = 1 − ${sse.toFixed(1)}/${sst.toFixed(1)} = **${(1 - sse / sst).toFixed(3)}**.
:::
''')

HX = '[1, 2, 2.5, 3, 4, 4.5, 5, 6, 6.5, 7, 8, 8.5, 9, 10, 11]'
HY = '[52, 58, 55, 61, 63, 68, 66, 72, 70, 75, 79, 77, 83, 85, 88]'
tool('bands', 'regression', 'Confidence band versus prediction band', 'Two kinds of interval', 'Move x. The mean is pinned down tightly; one new value is not.', r'''
## Confidence vs prediction bands

''' + cols(r'''
```{ojs}
jstat = require("jstat@1.9.6")
viewof x0 = Inputs.range([0, 12], {value: 6, step: 0.1, label: "Hours studied"})
''' + OLS + r'''
x = ''' + HX + r'''
y = ''' + HY + r'''
n = x.length
fit = ols(x, y)
s = Math.sqrt(d3.sum(x, (v, i) => (y[i] - fit.b0 - fit.b1 * v) ** 2) / (n - 2))
tc = jstat.studentt.inv(0.975, n - 2)
band = (v, extra) => tc * s * Math.sqrt(extra + 1 / n + (v - fit.mx) ** 2 / fit.sxx)
grid = d3.range(0, 12.01, 0.1).map(v => ({v, fit: fit.b0 + fit.b1 * v, ci: band(v, 0), pi: band(v, 1)}))
at = ({fit: fit.b0 + fit.b1 * x0, ci: band(x0, 0), pi: band(x0, 1)})
```
''', r'''
```{ojs}
Plot.plot({
  width: 560, height: 300, style: {fontSize: "18px"},
  x: {label: "Hours studied", domain: [0, 12]}, y: {label: "Exam score", domain: [35, 105]},
  ariaLabel: `Regression line with a narrow confidence band and a wider prediction band. At ${x0} hours the prediction is ${at.fit.toFixed(1)}.`,
  marks: [
    Plot.areaY(grid, {x: "v", y1: d => d.fit - d.pi, y2: d => d.fit + d.pi, fill: "#e8f0fe"}),
    Plot.areaY(grid, {x: "v", y1: d => d.fit - d.ci, y2: d => d.fit + d.ci, fill: "#8ab4f8"}),
    Plot.line(grid, {x: "v", y: "fit", stroke: "#174ea6", strokeWidth: 3}),
    Plot.dot(x, {x: d => d, y: (d, i) => y[i], r: 6, fill: "#202124"}),
    Plot.ruleX([x0], {stroke: "#e8710a", strokeWidth: 3})
  ]
})
```
''') + r'''

::: {aria-live="polite"}
At ${x0} hours the line predicts ${at.fit.toFixed(2)}. Mean score, 95% CI: (**${(at.fit - at.ci).toFixed(2)}**, **${(at.fit + at.ci).toFixed(2)}**). One new student, 95% prediction interval: (**${(at.fit - at.pi).toFixed(2)}**, **${(at.fit + at.pi).toFixed(2)}**).

<small>In R: <code>predict(fit, data.frame(x = ${x0}), interval = "confidence")</code>, or <code>"prediction"</code>. Made-up data.</small>
:::
''')

LY = '[4.0, 4.6, 7.0, 7.9, 11.2, 12.2, 17.6, 24.0, 26.8, 38.0, 42.9, 64.0, 75.8, 108.7, 121.3]'
tool('log-transform', 'regression', 'A log transform straightens a curve', 'Log transforms', 'Fit y, then fit log(y). Only one of them leaves residuals with no pattern.', r'''
## A log straightens a curve

```{ojs}
viewof scale = Inputs.radio(["y", "log(y)"], {value: "y", label: "Fit a line to"})
''' + OLS + '\n' + SIGN + r'''
x = d3.range(1, 16)
raw = ''' + LY + r'''
y = scale === "y" ? raw : raw.map(Math.log)
fit = ols(x, y)
pts = x.map((v, i) => ({x: v, y: y[i], fitted: fit.b0 + fit.b1 * v, res: y[i] - fit.b0 - fit.b1 * v}))
r2 = 1 - d3.sum(pts, d => d.res ** 2) / d3.sum(y, v => (v - d3.mean(y)) ** 2)
```

:::: {.columns}
::: {.column width="50%"}
```{ojs}
Plot.plot({
  width: 500, height: 300, style: {fontSize: "18px"},
  x: {label: "x"}, y: {label: scale},
  ariaLabel: `${scale} against x with the least squares line`,
  marks: [
    Plot.line([1, 15], {x: d => d, y: d => fit.b0 + fit.b1 * d, stroke: "#e8710a", strokeWidth: 3}),
    Plot.dot(pts, {x: "x", y: "y", r: 7, fill: "#1a73e8"})
  ]
})
```
:::
::: {.column width="50%"}
```{ojs}
Plot.plot({
  width: 500, height: 300, style: {fontSize: "18px"},
  x: {label: "Fitted value"}, y: {label: "Residual"},
  ariaLabel: `Residuals against fitted values for the fit to ${scale}`,
  marks: [
    Plot.ruleY([0], {stroke: "#5f6368", strokeDasharray: "6 4"}),
    Plot.dot(pts, {x: "fitted", y: "res", r: 7, fill: "#1a73e8"})
  ]
})
```
:::
::::

::: {aria-live="polite"}
${scale === "y" ? `ŷ = ${fit.b0.toFixed(3)} ${pm(fit.b1)}x. R² = **${r2.toFixed(3)}**, but the residuals curve: wrong shape.` : `log(ŷ) = ${fit.b0.toFixed(3)} ${pm(fit.b1)}x. R² = **${r2.toFixed(3)}**. Each step in x multiplies y by e<sup>${fit.b1.toFixed(3)}</sup> = **${Math.exp(fit.b1).toFixed(3)}**.`}

<small>In R: <code>lm(${scale === "y" ? "y" : "log(y)"} ~ x)</code>. Made-up data. R's <code>log()</code> is the natural log.</small>
:::
''')

tool('simpson', 'regression', "Simpson's paradox", "Simpson's paradox", 'Pull the two groups apart. The overall trend flips sign.', r'''
## Simpson's paradox

''' + cols(r'''
```{ojs}
viewof gap = Inputs.range([0, 8], {value: 5, step: 0.1, label: "Gap between groups"})
''' + OLS + '\n' + SIGN + r'''
base = d3.range(1, 9)
e = [0.4, -0.3, 0.2, -0.5, 0.6, -0.2, 0.1, -0.3]
pts = [...base.map((v, i) => ({g: "A", x: v, y: 9 - 0.5 * v + e[i]})), ...base.map((v, i) => ({g: "B", x: v + gap, y: 9 - 0.5 * v + 1.5 * gap + e[i]}))]
all = ols(pts.map(d => d.x), pts.map(d => d.y))
fa = ols(base, pts.slice(0, 8).map(d => d.y))
fb = ols(pts.slice(8).map(d => d.x), pts.slice(8).map(d => d.y))
```
''', r'''
```{ojs}
Plot.plot({
  width: 560, height: 340, style: {fontSize: "18px"},
  x: {label: "x", domain: [0, 17]}, y: {label: "y", domain: [3, 22]},
  color: {domain: ["A", "B"], range: ["#1a73e8", "#e8710a"]},
  ariaLabel: `Two groups. Slope inside each group ${fa.b1.toFixed(2)}. Slope ignoring groups ${all.b1.toFixed(2)}.`,
  marks: [
    Plot.line([0, 17], {x: d => d, y: d => all.b0 + all.b1 * d, stroke: "#202124", strokeWidth: 3, strokeDasharray: "8 6"}),
    Plot.line([1, 8], {x: d => d, y: d => fa.b0 + fa.b1 * d, stroke: "#1a73e8", strokeWidth: 3}),
    Plot.line([1 + gap, 8 + gap], {x: d => d, y: d => fb.b0 + fb.b1 * d, stroke: "#e8710a", strokeWidth: 3}),
    Plot.dot(pts, {x: "x", y: "y", r: 7, fill: "g", symbol: "g"})
  ]
})
```
''') + r'''

::: {aria-live="polite"}
Slope inside each group: **${fa.b1.toFixed(3)}** (A, circles) and **${fb.b1.toFixed(3)}** (B, crosses). Slope ignoring the groups (dashed): **${pm(all.b1)}**. ${all.b1 > 0 ? "The sign has flipped." : "Same sign as inside the groups."}

<small>In R: <code>lm(y ~ x)</code> ignores the groups; <code>lm(y ~ x + group)</code> adjusts for them. Made-up data.</small>
:::
''')

tool('interaction', 'regression', 'Interaction: when slopes differ by group', 'Interaction', 'Change how much faster group B grows. The interaction term measures the difference in slopes.', r'''
## Interaction: different slopes

''' + cols(r'''
```{ojs}
jstat = require("jstat@1.9.6")
viewof delta = Inputs.range([-1.5, 1.5], {value: 0.5, step: 0.05, label: "Extra slope for B"})
''' + OLS + '\n' + FMTP + r'''
x = d3.range(1, 11)
ea = [0.2, -0.4, 0.1, -0.9, -0.5, -0.2, 0.7, 0.9, -1.1, -0.6]
eb = [0.5, -1.6, -0.4, -0.1, 1.0, 0.6, -0.3, -0.3, -0.2, 1.2]
ya = x.map((v, i) => 5 + v + ea[i])
yb = x.map((v, i) => 7 + (1 + delta) * v + eb[i])
fa = ols(x, ya)
fb = ols(x, yb)
sse = d3.sum(x, (v, i) => (ya[i] - fa.b0 - fa.b1 * v) ** 2 + (yb[i] - fb.b0 - fb.b1 * v) ** 2)
s2 = sse / (2 * x.length - 4)
diff = fb.b1 - fa.b1
se = Math.sqrt(s2 * (1 / fa.sxx + 1 / fb.sxx))
tstat = diff / se
pval = 2 * jstat.studentt.cdf(-Math.abs(tstat), 2 * x.length - 4)
```
''', r'''
```{ojs}
Plot.plot({
  width: 560, height: 310, style: {fontSize: "18px"},
  x: {label: "x"}, y: {label: "y", domain: [-5, 36]},
  ariaLabel: `Two groups with fitted lines. Slope A ${fa.b1.toFixed(2)}, slope B ${fb.b1.toFixed(2)}.`,
  marks: [
    Plot.line([1, 10], {x: d => d, y: d => fa.b0 + fa.b1 * d, stroke: "#1a73e8", strokeWidth: 3}),
    Plot.line([1, 10], {x: d => d, y: d => fb.b0 + fb.b1 * d, stroke: "#e8710a", strokeWidth: 3, strokeDasharray: "8 6"}),
    Plot.dot(x, {x: d => d, y: (d, i) => ya[i], r: 7, fill: "#1a73e8"}),
    Plot.dot(x, {x: d => d, y: (d, i) => yb[i], r: 8, symbol: "times", stroke: "#e8710a", strokeWidth: 3})
  ]
})
```
''') + r'''

::: {aria-live="polite"}
Slopes: A ${fa.b1.toFixed(3)} (circles), B ${fb.b1.toFixed(3)} (crosses). Interaction: **${diff.toFixed(3)}**, SE ${se.toFixed(3)}, t = ${tstat.toFixed(2)} on ${2 * x.length - 4} df, p-value ${ptext(pval)}.

<small>In R: the <code>x:groupB</code> row of <code>summary(lm(y ~ x * group))</code>. Made-up data.</small>
:::
''')

Z1 = '[0.0, 0.3, -0.27, -0.89, -0.45, -0.99, 0.06, 1.34, -0.49, -0.62, 0.49, 0.36, 0.11, -0.93, -0.03, 0.7, -1.34, -0.46, -1.9, -1.29, -1.84, -0.24, -1.27, 0.27, 0.16, -0.19, -2.52, -0.54, -0.05, 0.11]'
Z2 = '[-1.53, -0.48, -0.98, -0.81, 1.06, -0.81, -0.03, 0.88, -0.58, -0.11, 0.11, 0.06, -1.23, 0.08, 1.36, -1.55, 0.86, 0.12, -0.64, 2.0, 0.76, -1.2, 0.07, 0.58, -0.19, 0.68, -0.07, 0.67, 1.44, -0.68]'
tool('collinearity', 'regression', 'Correlated predictors inflate standard errors', 'Collinearity', 'Raise the correlation between two predictors. Watch the variance inflation factor take off.', r'''
## Correlated predictors

```{ojs}
viewof r = Inputs.range([0, 0.99], {value: 0.9, step: 0.01, label: "Correlation r"})
unit = v => { const m = d3.mean(v), s = d3.deviation(v); return v.map(a => (a - m) / s); }
z1 = unit(''' + Z1 + r''')
z2raw = unit(''' + Z2 + r''')
proj = d3.sum(z1, (a, i) => a * z2raw[i]) / d3.sum(z1, a => a * a)
z2 = unit(z2raw.map((a, i) => a - proj * z1[i]))
x2 = z1.map((a, i) => r * a + Math.sqrt(1 - r * r) * z2[i])
vif = r => 1 / (1 - r * r)
```

:::: {.columns}
::: {.column width="45%"}
```{ojs}
Plot.plot({
  width: 450, height: 270, style: {fontSize: "18px"},
  x: {label: "x₁", domain: [-3.5, 3.5]}, y: {label: "x₂", domain: [-3.5, 3.5]},
  ariaLabel: `Scatter plot of two predictors with correlation ${r}`,
  marks: [Plot.dot(z1, {x: d => d, y: (d, i) => x2[i], r: 6, fill: "#1a73e8"})]
})
```
:::
::: {.column width="55%"}
```{ojs}
Plot.plot({
  width: 540, height: 270, style: {fontSize: "18px"},
  x: {label: "Correlation r", domain: [0, 1]}, y: {label: "SE grows by (×)", domain: [1, 8]},
  ariaLabel: `Standard error multiplier against correlation. At r = ${r} it is ${Math.sqrt(vif(r)).toFixed(2)}.`,
  marks: [
    Plot.line(d3.range(0, 0.9901, 0.005), {x: d => d, y: d => Math.sqrt(vif(d)), stroke: "#1a73e8", strokeWidth: 3}),
    Plot.dot([r], {x: d => d, y: d => Math.sqrt(vif(d)), r: 9, fill: "#e8710a"})
  ]
})
```
:::
::::

::: {aria-live="polite"}
VIF = 1/(1 − r²) = **${vif(r).toFixed(2)}**. Each slope's standard error is √VIF = **${Math.sqrt(vif(r)).toFixed(2)}** times as large as with uncorrelated predictors.

<small>Holding the noise and the spread of each predictor fixed. In R: <code>car::vif(fit)</code>.</small>
:::
''')

tool('roc', 'regression', 'ROC curve and AUC', 'ROC curves', 'Move the cutoff along the ROC curve. Separate the groups to raise the AUC.', r'''
## ROC curve and AUC

```{ojs}
jstat = require("jstat@1.9.6")
viewof d = Inputs.range([0, 4], {value: 1.5, step: 0.05, label: "Separation"})
viewof cut = Inputs.range([-3, 5], {value: 0.75, step: 0.05, label: "Cutoff"})
tpr = t => 1 - jstat.normal.cdf(t, d, 1)
fpr = t => 1 - jstat.normal.cdf(t, 0, 1)
auc = jstat.normal.cdf(d / Math.SQRT2, 0, 1)
grid = d3.range(-4, 8.001, 0.02)
```

:::: {.columns}
::: {.column width="55%"}
```{ojs}
Plot.plot({
  width: 560, height: 290, style: {fontSize: "18px"},
  x: {label: "Test score", domain: [-4, 8]}, y: {label: "Density"},
  ariaLabel: `Healthy scores centered at 0 and sick scores centered at ${d}. Cutoff at ${cut}.`,
  marks: [
    Plot.areaY(grid, {x: d => d, y: v => v >= cut ? jstat.normal.pdf(v, 0, 1) : 0, fill: "#5f6368", fillOpacity: 0.25}),
    Plot.areaY(grid, {x: d => d, y: v => v >= cut ? jstat.normal.pdf(v, d, 1) : 0, fill: "#1a73e8", fillOpacity: 0.35}),
    Plot.line(grid, {x: d => d, y: v => jstat.normal.pdf(v, 0, 1), stroke: "#5f6368", strokeWidth: 3, strokeDasharray: "8 6"}),
    Plot.line(grid, {x: d => d, y: v => jstat.normal.pdf(v, d, 1), stroke: "#1a73e8", strokeWidth: 3}),
    Plot.ruleX([cut], {stroke: "#202124", strokeWidth: 2})
  ]
})
```
:::
::: {.column width="45%"}
```{ojs}
Plot.plot({
  width: 400, height: 290, style: {fontSize: "18px"},
  x: {label: "False positive rate", domain: [0, 1]}, y: {label: "True positive rate", domain: [0, 1]},
  ariaLabel: `ROC curve with area ${auc.toFixed(3)}`,
  marks: [
    Plot.line([[0, 0], [1, 1]], {stroke: "#5f6368", strokeDasharray: "6 4"}),
    Plot.line(d3.range(8, -4.001, -0.02), {x: fpr, y: tpr, stroke: "#1a73e8", strokeWidth: 3}),
    Plot.dot([cut], {x: fpr, y: tpr, r: 9, fill: "#e8710a"})
  ]
})
```
:::
::::

::: {aria-live="polite"}
Cutoff ${cut}: catches **${(100 * tpr(cut)).toFixed(1)}%** of sick people (solid curve) and wrongly flags **${(100 * fpr(cut)).toFixed(1)}%** of healthy people (dashed). AUC = **${auc.toFixed(3)}**.

<small>Scores are normal with SD 1 in both groups, so AUC = Φ(separation/√2). Shaded: flagged as sick.</small>
:::
''')

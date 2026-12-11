N = r'([−-]?\d+(?:\.\d+)?)'
S = r'([+−] \d+(?:\.\d+)?)'
P = r'([=<>] (?:0\.\d+|\d+(?:\.\d+)?))'
E = 'c(0.3, -0.8, 0.5, 1.1, -0.4, -1.2, 0.7, 0.2, -0.6, 0.9, -0.3, 0.4, -1.0, 0.6, 0.1, -0.7, 1.2, -0.2, 0.5, -0.9)'
CASES = []
for bend in (0, 1, 2, 0.35):
    fit = f'lm(y ~ x, data.frame(x = 1:20, y = 2 + 0.5 * (1:20) + {bend} * ((1:20) - 10.5)^2 / 10 + {E}))'
    CASES.append(('r-residuals', [('Curve in the data', bend)], [('num', r'ŷ = ' + N, f'coef({fit})[1]'), ('num', r'ŷ = \S+ ' + S + 'x', f'coef({fit})[2]'), ('num', r'R² = ' + N, f'summary({fit})$r.squared')]))
for noise in (0, 2, 6, 0.7):
    y = f'(3 + 0.8 * (1:20) + {noise} * {E})'
    fit = f'lm(y ~ x, data.frame(x = 1:20, y = {y}))'
    CASES.append(('r-r-squared', [('Noise', noise)], [('num', r'= ' + N + r'\.?\s*$', f'summary({fit})$r.squared'), ('num', r'mean \(dashed\): ' + N, f'sum(({y} - mean({y}))^2)'), ('num', r'around the line: ' + N, f'sum(resid({fit})^2)')]))
HX = 'c(1, 2, 2.5, 3, 4, 4.5, 5, 6, 6.5, 7, 8, 8.5, 9, 10, 11)'
HY = 'c(52, 58, 55, 61, 63, 68, 66, 72, 70, 75, 79, 77, 83, 85, 88)'
for x0 in (6, 0, 12, 3.3):
    pr = f'predict(lm(y ~ x, data.frame(x = {HX}, y = {HY})), data.frame(x = {x0}), interval = "%s")'
    CASES.append(('r-bands', [('Hours studied', x0)], [
        ('num', r'line predicts ' + N, f'{pr % "confidence"}[1, "fit"]'),
        ('num', r'95% CI: \(' + N, f'{pr % "confidence"}[1, "lwr"]'), ('num', r'95% CI: \([\d.]+, ' + N, f'{pr % "confidence"}[1, "upr"]'),
        ('num', r'prediction interval: \(' + N, f'{pr % "prediction"}[1, "lwr"]'), ('num', r'prediction interval: \([\d.]+, ' + N, f'{pr % "prediction"}[1, "upr"]')]))
LY = 'c(4.0, 4.6, 7.0, 7.9, 11.2, 12.2, 17.6, 24.0, 26.8, 38.0, 42.9, 64.0, 75.8, 108.7, 121.3)'
for sc, rhs in (('y', LY), ('log(y)', f'log({LY})')):
    fit = f'lm(y ~ x, data.frame(x = 1:15, y = {rhs}))'
    chk = [('num', r'= ' + N + r' [+−]', f'coef({fit})[1]'), ('num', r'= \S+ ' + S + 'x', f'coef({fit})[2]'), ('num', r'R² = ' + N, f'summary({fit})$r.squared')]
    if sc == 'log(y)': chk.append(('num', r'= ' + N + r'\.\s+In R', f'exp(coef({fit})[2])'))
    CASES.append(('r-log-transform', [('Fit a line to', sc)], chk))
EA = 'c(0.4, -0.3, 0.2, -0.5, 0.6, -0.2, 0.1, -0.3)'
for gap in (0, 5, 8, 2.4):
    d = f'data.frame(x = c(1:8, 1:8 + {gap}), y = c(9 - 0.5 * (1:8) + {EA}, 9 - 0.5 * (1:8) + 1.5 * {gap} + {EA}), g = rep(c("A", "B"), each = 8))'
    CASES.append(('r-simpson', [('Gap between groups', gap)], [('num', r'each group: ' + N, f'coef(lm(y ~ x + g, {d}))[2]'), ('num', r'\(A, circles\) and ' + N, f'coef(lm(y ~ x, subset({d}, g == "B")))[2]'), ('num', r'groups \(dashed\): ' + S, f'coef(lm(y ~ x, {d}))[2]')]))
ea = 'c(0.2, -0.4, 0.1, -0.9, -0.5, -0.2, 0.7, 0.9, -1.1, -0.6)'
eb = 'c(0.5, -1.6, -0.4, -0.1, 1.0, 0.6, -0.3, -0.3, -0.2, 1.2)'
for dl in (0.5, 0, -1.5, 1.5, 0.1):
    co = f'summary(lm(y ~ x * g, data.frame(x = c(1:10, 1:10), y = c(5 + (1:10) + {ea}, 7 + (1 + {dl}) * (1:10) + {eb}), g = rep(c("A", "B"), each = 10))))$coefficients["x:gB", ]'
    CASES.append(('r-interaction', [('Extra slope for B', dl)], [('num', r'Interaction: ' + N, f'{co}[1]'), ('num', r'SE ' + N, f'{co}[2]'), ('num', r't = ' + N, f'{co}[3]'), ('p', r'p-value ' + P, f'{co}[4]')]))
for r in (0, 0.5, 0.9, 0.99):
    CASES.append(('r-collinearity', [('Correlation r', r)], [('num', r'VIF = 1/\(1 − r²\) = ' + N, f'1 / (1 - {r}^2)'), ('num', r'√VIF = ' + N, f'sqrt(1 / (1 - {r}^2))')]))
for d, cut in ((1.5, 0.75), (0, 0), (4, 2), (2.2, -1.3), (0.8, 4.9)):
    CASES.append(('r-roc', [('Separation', d), ('Cutoff', cut)], [('num', r'catches ' + N + '%', f'100 * (1 - pnorm({cut}, {d}))'), ('num', r'flags ' + N + '%', f'100 * (1 - pnorm({cut}))'), ('num', r'AUC = ' + N, f'pnorm({d} / sqrt(2))')]))

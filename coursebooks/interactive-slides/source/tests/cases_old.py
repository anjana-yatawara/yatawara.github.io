"""Checks for the 19 steps and the original ready-made slides."""
N = r'([−-]?\d+(?:\.\d+)?)'
CASES = []
for n in (4, 25, 64, 100):
    CASES.append(('08-slider', [('Sample size n', n)], [('num', r'standard error is ' + N, f'10 / sqrt({n})')]))
for z in (1.96, -1, 0, 2.5, -3.2):
    for slug in ('10-area', 'hero'):
        CASES.append((slug, [('z', z)], [('num', r'\) = ' + N, f'pnorm({z})')]))
for x in (0, 1.5, -2):
    CASES.append(('15-link', [('x', x)], [('num', r'right: ' + N, f'pnorm({x})')]))
MT = 'sum((mtcars$mpg - (%s) - (%s) * mtcars$wt)^2)'
for b0, b1 in ((37.5, -5.3), (30, -3), (40, -6.5)):
    CASES.append(('16-rdata', [('Intercept', b0), ('Slope', b1)], [('num', r'squared errors: ' + N, MT % (b0, b1)), ('num', r'reaches ' + N, 'sum(resid(lm(mpg ~ wt, mtcars))^2)')]))
for k in (1, 2, 3, 6):
    newton = f'{{l <- 0.8; for (i in seq_len({k})) l <- l + (30 / l - 10) / (30 / l^2); l}}'
    CASES.append(('18-steps', [('button:Start again', None)] + [('button:Next step', None)] * k, [('num', r'λ = ' + N, newton)]))
for df in (1, 5, 30):
    CASES.append(('20-access', [('Degrees of freedom', df)], [('num', r'P\(T > 2\) = ' + N, f'1 - pt(2, {df})'), ('num', r'normal curve it is ' + N, '1 - pnorm(2)')]))
for s in (1, 0.5, 3, 2.2):
    CASES.append(('starter#3', [('SD σ', s)], [('num', r'between ' + N, f'-1.96 * {s}'), ('num', r'and ' + N + r'\.', f'1.96 * {s}')]))
for n in (5, 30):
    CASES.append(('13-build', [('Sample size n', n), ('button:Start again', None)] + [('button:Add 100', None)] * 5, [('num', r'Theory says ' + N, f'1 / sqrt({n})'), ('approx:0.1', r'SD of the means: ' + N, f'1 / sqrt({n})')]))
CASES.append(('17-check', [('Your answer', '2'), ('button:Show the answer', None)], [('str', r'(Correct\.)', '"Correct."'), ('num', r'The answer is ' + N, '16 / sqrt(64)')]))
for last in (60, 200, 40, 133):
    d = f'c(42, 45, 47, 48, 50, 51, 53, 55, 58, {last})'
    CASES.append(('r-mean-median', [('Tenth value', last)], [('num', r'Mean \(solid line\): ' + N, f'mean({d})'), ('num', r'Median \(dashed line\): ' + N, f'median({d})')]))
for bins in (10, 4, 25):
    CASES.append(('r-histogram', [('Number of bins', bins)], [('num', r'Each bin is ' + N, f'100 / {bins}')]))
for n, p in ((20, 0.3), (100, 0.05), (7, 0.5)):
    CASES.append(('r-binomial', [('Trials n', n), ('Probability p', p)], [('num', r'Mean np = ' + N, f'{n} * {p}'), ('num', r'Standard deviation = ' + N, f'sqrt({n} * {p} * (1 - {p}))')]))
for z, t in ((1.8, 'Two-sided'), (1.8, 'Greater'), (1.8, 'Less'), (-2.5, 'Two-sided'), (-2.5, 'Less'), (0, 'Greater')):
    r = {'Two-sided': f'2 * pnorm(-abs({z}))', 'Greater': f'pnorm({z}, lower.tail = FALSE)', 'Less': f'pnorm({z})'}[t]
    CASES.append(('r-p-value', [('Observed z', z), ('Alternative', t)], [('num', r'p-value = ' + N, r)]))
for e, n, a in ((0.5, 20, '0.05'), (0, 50, '0.05'), (0.2, 100, '0.01'), (1, 5, '0.1')):
    CASES.append(('r-power', [('Effect (in SDs)', e), ('Sample size n', n), ('α', a)], [('num', r'power = ' + N + '%', f'100 * pnorm(qnorm(1 - {a}) - {e} * sqrt({n}), lower.tail = FALSE)')]))
for rho in (0.6, 0, -0.9, 0.99):
    CASES.append(('r-correlation', [('Population ρ', rho)], [('num', r'r = ' + N, 'with({ojs:pts}, cor(x, y))')]))
for prev, se, sp in ((2, 90, 91), (10, 99, 95), (50, 50, 50), (1, 85, 99)):
    tp = f'floor(10 * {prev} * {se} / 100 + 0.5)'; fp = f'floor((1000 - 10 * {prev}) * (1 - {sp} / 100) + 0.5)'
    CASES.append(('r-bayes', [('Have the disease (%)', prev), ('Sensitivity (%)', se), ('Specificity (%)', sp)], [('num', r'sick, positive: ' + N, tp), ('num', r'healthy, positive: ' + N, fp), ('num', r'sick people: ' + N + '%', f'100 * {tp} / ({tp} + {fp})')]))
CASES.append(('r-bootstrap', [('button:Start again', None), ('button:Add 500', None), ('button:Add 500', None)], [('num', r'Sample mean: ' + N, 'mean({ojs:sample})'), ('num', r'resamples: ' + N, 'quantile({ojs:boot}, 0.025)'), ('num', r'resamples: [\d.]+ to ' + N, 'quantile({ojs:boot}, 0.975)')]))
B = 'data.frame(x = c(1:7, %s), y = c(2.1, 2.9, 4.2, 4.8, 6.1, 6.8, 8.2, %s))'
for px, py in ((12, 3), (4, 5.5), (0, 12), (14, 0)):
    CASES.append(('r-influence', [('The point: x', px), ('The point: y', py)], [('num', r'without the point \(dashed\): ' + N, 'coef(lm(y ~ x, data.frame(x = 1:7, y = c(2.1, 2.9, 4.2, 4.8, 6.1, 6.8, 8.2))))[2]'), ('num', r'with the point \(solid\): ' + N, f'coef(lm(y ~ x, {B % (px, py)}))[2]')]))
G = '{ojs:groups}'
for b0, b1 in ((-1, 0.3), (-2.8, 0.7), (-6, 1.5), (2, 0)):
    CASES.append(('r-logistic', [('β₀', b0), ('β₁', b1)], [('num', r'Log-likelihood: ' + N, f'with({G}, {{p <- plogis({b0} + {b1} * hours); sum(passed * log(p) + (n - passed) * log(1 - p))}})'),
        ('num', r'best possible is ' + N, f'with({G}, {{f <- glm(cbind(passed, n - passed) ~ hours, binomial); p <- fitted(f); sum(passed * log(p) + (n - passed) * log(1 - p))}})'),
        ('num', r'at β₀ = ' + N, f'coef(glm(cbind(passed, n - passed) ~ hours, binomial, {G}))[1]'), ('num', r'β₁ = ' + N + r'\. Simulated', f'coef(glm(cbind(passed, n - passed) ~ hours, binomial, {G}))[2]')]))
for cut in (0.5, 0.05, 0.95, 0.3):
    T = f'with({G}, {{s <- plogis(-2.8 + 0.7 * hours) >= {cut}; c(tp = sum(passed[s]), fn = sum(passed[!s]), fp = sum((n - passed)[s]), tn = sum((n - passed)[!s]))}})'
    CASES.append(('r-threshold', [('Threshold', cut)], [('num', r'Right: (\d+) of 200', f'{{t <- {T}; t[["tp"]] + t[["tn"]]}}'), ('num', r'model finds (\d+)%\. Of', f'{{t <- {T}; 100 * t[["tp"]] / (t[["tp"]] + t[["fn"]])}}'), ('num', r'it finds (\d+)%', f'{{t <- {T}; 100 * t[["tn"]] / (t[["tn"]] + t[["fp"]])}}')]))
for deg in (1, 3, 9, 5):
    CASES.append(('r-overfitting', [('Degree', deg)], [('num', r'12 points: ' + N, f'summary(lm(y ~ poly(x, {deg}, raw = TRUE), {{ojs:data}}))$r.squared')]))
dist = [('Normal', [('Mean μ', 1.5), ('SD σ', 2)], '1.5', '4'), ('Gamma', [('Shape α', 3), ('Scale θ', 0.5)], '1.5', '0.75'), ('Beta', [('α', 2), ('β', 5)], '2/7', '10/(49*8)'),
        ('Chi-square', [('Degrees of freedom', 7)], '7', '14'), ('t', [('Degrees of freedom', 5)], '0', '5/3')]
for fam, s, m, v in dist:
    CASES.append(('r-distributions', [('Family', fam)] + s, [('num', r'Mean: ' + N, m), ('num', r'Variance: ' + N, v)]))
CASES.append(('r-distributions', [('Family', 't'), ('Degrees of freedom', 1)], [('str', r'Mean: ([a-z ]+)\.', '"does not exist"'), ('str', r'Variance: ([a-z ]+)\.', '"does not exist"')]))
CASES.append(('r-distributions', [('Family', 't'), ('Degrees of freedom', 2)], [('num', r'Mean: ' + N, '0'), ('str', r'Variance: (\w+)\.', '"infinite"')]))
for h, p in ((14, 0.5), (14, 0.7), (0, 0.01), (20, 0.99), (7, 0.33)):
    CASES.append(('r-likelihood', [('Heads in 20 flips', h), ('Try a value of p', p)], [('num', r'\) = ' + N + r'\. The peak', f'dbinom({h}, 20, {p})'), ('num', r'peak is at ' + N, f'{h} / 20'), ('num', r'where L = ' + N, f'dbinom({h}, 20, {h} / 20)')]))
for a, b, s in ((1, 1, 10), (5, 5, 25), (0.5, 0.5, 0), (10, 2, 30)):
    CASES.append(('r-bayes-update', [('Prior a', a), ('Prior b', b), ('Successes in 30 trials', s)], [('num', r'Posterior mean ' + N, f'({a} + {s}) / ({a} + {b} + 30)'), ('num', r'95% interval ' + N, f'qbeta(0.025, {a} + {s}, {b} + 30 - {s})'), ('num', r'95% interval [\d.]+ to ' + N, f'qbeta(0.975, {a} + {s}, {b} + 30 - {s})')]))
for n in (5, 2, 30):
    CASES.append(('r-bias', [('Sample size n', n), ('button:Start again', None), ('button:Add 1000', None), ('button:Add 1000', None)], [('num', r'Theory says ' + N, f'4 * ({n} - 1) / {n}'), ('approx:0.05', r'dividing by n gives ' + N, f'4 * ({n} - 1) / {n}')]))
CASES.append(('r-monte-carlo', [('button:Start again', None)] + [('button:Add 1000', None)] * 4, [('abs:0.12', r'Estimate of π: ' + N, 'pi')]))
for lv, n in ((95, 25), (80, 5), (99, 100)):
    C = '({ojs:cis})'
    CASES.append(('r-confidence-intervals', [('Confidence level (%)', lv), ('Sample size n', n)], [
        ('num', r'(\d+) of 100', f'sum(abs(({C}$lo + {C}$hi) / 2 - 50) <= ({C}$hi - {C}$lo) / 2 + 1e-9)'),
        ('approx:1e-6', r'(\d+) of 100', f'{{h <- ({C}$hi - {C}$lo) / 2; if (max(abs(h - qnorm(1 - (1 - {lv} / 100) / 2) * 10 / sqrt({n}))) < 1e-9) sum({C}$hit) else -1}}')]))

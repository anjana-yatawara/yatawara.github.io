N = r'([−-]?\d+(?:\.\d+)?)'
P = r'([=<>] (?:0\.\d+|\d+(?:\.\d+)?))'
CASES = []
pops = {'Bell-shaped': '10', 'Flat': '100 / sqrt(12)', 'Skewed right': '50', 'Two humps': 'sqrt(425)'}
for shape, sg in pops.items():
    for n in (1, 5, 30, 100):
        CASES.append(('r-clt', [('Population', shape), ('Sample size n', n)], [
            ('num', r'σ/√n = ' + N + r'\)', f'{sg} / sqrt({n})'),
            ('approx:0.08', r'Their SD: ' + N, f'{sg} / sqrt({n})'),
            ('approx:0.02', r'Mean of the sample means: ' + N, '50')]))
for p, n in ((0.3, 20), (0.5, 200), (0.01, 5), (0.99, 137), (0.07, 60)):
    CASES.append(('r-sample-proportions', [('True proportion p', p), ('Sample size n', n)], [
        ('num', r'= ' + N + r'\. np', f'sqrt({p} * (1 - {p}) / {n})'), ('num', r'np = ' + N, f'{n} * {p}'), ('num', r'n\(1 − p\) = ' + N, f'{n} * (1 - {p})')]))
for n, ph, conf in ((1000, 0.5, 95), (10, 0.05, 80), (3000, 0.95, 99.9), (400, 0.3, 90), (250, 0.62, 99)):
    z = f'qnorm(1 - (1 - {conf} / 100) / 2)'
    CASES.append(('r-margin-of-error', [('Sample size n', n), ('Sample p̂', ph), ('Confidence %', conf)], [
        ('num', r'Margin of error: ± ' + N, f'100 * {z} * sqrt({ph} * (1 - {ph}) / {n})'), ('num', r'critical value ' + N, z),
        ('num', r'n = \d+: ± ' + N, f'100 * {z} * sqrt({ph} * (1 - {ph}) / (4 * {n}))')]))
for n, conf in ((5, 95), (2, 95), (50, 99), (12, 80), (30, 90)):
    CASES.append(('r-z-vs-t', [('Sample size n', n), ('Confidence %', conf)], [('num', r'catches the true mean ' + N + '%', f'100 * (2 * pt(qnorm(1 - (1 - {conf} / 100) / 2), {n} - 1) - 1)')]))
X = 'c(6.2, 7.1, 5.8, 6.9, 7.4, 6.5, 8.0, 5.9, 6.8, 7.2, 6.1, 7.7, 6.6, 7.0, 6.4)'
alts = {'μ ≠ μ₀': 'two.sided', 'μ < μ₀': 'less', 'μ > μ₀': 'greater'}
for mu0, alt in ((7, 'μ ≠ μ₀'), (6.5, 'μ > μ₀'), (6.5, 'μ < μ₀'), (5, 'μ ≠ μ₀'), (6.75, 'μ ≠ μ₀'), (9, 'μ < μ₀')):
    tt = f't.test({X}, mu = {mu0}, alternative = "{alts[alt]}")'
    CASES.append(('r-one-sample-t', [('Null mean μ₀', mu0), ('Alternative', alt)], [
        ('num', r't = ' + N + ' on', f'{tt}$statistic'), ('p', r'p-value ' + P, f'{tt}$p.value'),
        ('num', r'CI for μ: \(' + N, f't.test({X})$conf.int[1]'), ('num', r'CI for μ: \([−-]?[\d.]+, ' + N, f't.test({X})$conf.int[2]'),
        ('num', r's = ' + N, f'sd({X})')]))
A = 'c(512, 480, 455, 530, 498, 470, 541, 465, 503, 489, 520, 476)'
B = 'c(468, 452, 497, 431, 475, 444, 488, 459, 421, 480)'
for sh in (0, 20, 33, -60, 60, 7):
    tt = f't.test({A}, {B} + {sh})'
    CASES.append(('r-two-sample-t', [('Shift group B by', sh)], [('num', r'Welch t = ' + N, f'{tt}$statistic'), ('num', r'on ' + N + ' df', f'{tt}$parameter'), ('p', r'p-value ' + P, f'{tt}$p.value')]))
for m, a in ((20, 0.05), (1, 0.05), (100, 0.01), (7, 0.1)):
    CASES.append(('r-many-tests', [('Number of tests', m), ('α per test', a)], [('num', r'false alarm: ' + N + '%', f'100 * (1 - (1 - {a})^{m})'), ('num', r': ' + N + r'% \(dashed', f'100 * (1 - (1 - {a} / {m})^{m})')]))
for a, b, c, d in ((30, 20, 18, 32), (5, 1, 2, 9), (100, 0, 50, 50), (12, 12, 12, 12), (0, 40, 3, 60)):
    ct = f'chisq.test(matrix(c({a}, {b}, {c}, {d}), nrow = 2, byrow = TRUE), correct = FALSE)'
    CASES.append(('r-chisq-2x2', [('New, improved', a), ('New, not', b), ('Old, improved', c), ('Old, not', d)], [
        ('num', r'X² = ' + N, f'suppressWarnings({ct}$statistic)'), ('p', r'p-value ' + P, f'suppressWarnings({ct}$p.value)'),
        ('nums', r'Expected counts: ([\d., ]+?)\. X', f'as.vector(t(suppressWarnings({ct}$expected)))')]))
RAW = 'list(c(-1.2, 0.4, 1.5, -0.3, 0.8, -1.9, 0.2, 0.5), c(0.9, -0.6, -1.4, 1.1, 0.3, -0.2, 1.7, -1.8), c(-0.5, 1.3, -1.1, 0.6, -0.9, 1.6, -0.4, 0.2))'
for gap, noise in ((1, 2), (0, 1), (5, 0.5), (0.3, 5), (2.2, 3.1)):
    fit = f'{{r <- {RAW}; y <- unlist(lapply(1:3, function(g) 10 + (g - 2) * {gap} + {noise} * as.vector(scale(r[[g]])))); grp <- factor(rep(c("A", "B", "C"), each = 8)); summary(aov(y ~ grp))[[1]]}}'
    CASES.append(('r-anova', [('Gap between means', gap), ('Noise inside groups', noise)], [('num', r'= ' + N + ' on 2', f'{fit}[1, "F value"]'), ('p', r'p-value ' + P, f'{fit}[1, "Pr(>F)"]')]))

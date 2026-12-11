BOX = 'c(11, 12.5, 13, 14, 15, 15.5, 16, 17, 18, 19, 20.5, %s)'
BASE = 'c(-1.6, -1.1, -0.7, -0.4, -0.1, 0.2, 0.5, 0.9, 1.1, 1.2)'
CASES = []
for top in (25, 26, 26.5, 60):
    x = BOX % top
    CASES.append(('r-boxplot', [('Largest value', top)], [
        ('nums', r'Five-number summary: ([\d., ]+?)\. ', f'fivenum({x})'),
        ('str', r'Outliers \(✕\): (.+?)\. Same', f'{{o <- boxplot.stats({x})$out; if (length(o)) paste(o, collapse = ", ") else "none"}}')]))
for sp in (0, 0.35, 1, 2):
    CASES.append(('r-sd', [('Spread', sp)], [('num', r'Standard deviation (\d+(?:\.\d+)?)\.', f'sd(50 + 10 * {sp} * {BASE})'), ('num', r'Mean (\d+(?:\.\d+)?)\.', f'mean(50 + 10 * {sp} * {BASE})')]))
for w in ((1, 3, 4, 1, 1), (0, 0, 0, 0, 7), (2, 0, 0, 0, 2), (5, 1, 9, 2, 6)):
    W = 'c(%s)' % ', '.join(map(str, w))
    CASES.append(('r-expected-value', [(f'Weight on {i}', v) for i, v in enumerate(w)], [
        ('num', r'E\(X\) = (\d+(?:\.\d+)?)', f'sum(0:4 * {W}) / sum({W})'),
        ('num', r'SD = (\d+(?:\.\d+)?)\.', f'{{p <- {W} / sum({W}); m <- sum(0:4 * p); sqrt(sum((0:4 - m)^2 * p))}}')]))
binom = [(20, 0.3, 'P(X ≤ a)', 5, None), (20, 0.3, 'P(X = a)', 6, None), (20, 0.3, 'P(X ≥ a)', 9, None), (20, 0.3, 'P(X ≥ a)', 0, None),
         (60, 0.01, 'P(X ≥ a)', 10, None), (12, 0.5, 'P(a ≤ X ≤ b)', 8, 3), (1, 0.99, 'P(X = a)', 1, None), (40, 0.75, 'P(a ≤ X ≤ b)', 25, 35), (60, 0.99, 'P(X ≤ a)', 50, None)]
for n, p, ask, a, b in binom:
    s = [('Trials n', n), ('Chance p', p), ('Find', ask), ('a', a)] + ([('b', b)] if b is not None else [])
    CASES.append(('r-binomial-calc', s, [('p', r'\) ([=<>] (?:0\.\d+|\d+(?:\.\d+)?))\. Mean', '{code0}'), ('num', r'Mean np = (\d+(?:\.\d+)?)', f'{n} * {p}'), ('num', r'SD = (\d+(?:\.\d+)?)\.', f'sqrt({n} * {p} * (1 - {p}))')]))
pois = [(4, 'P(X ≥ a)', 7, None), (4, 'P(X = a)', 0, None), (0.1, 'P(X ≥ a)', 40, None), (20, 'P(X ≤ a)', 15, None), (2.5, 'P(a ≤ X ≤ b)', 4, 1), (12.3, 'P(X ≥ a)', 0, None), (0.7, 'P(X ≤ a)', 3, None)]
for lam, ask, a, b in pois:
    s = [('Mean λ', lam), ('Find', ask), ('a', a)] + ([('b', b)] if b is not None else [])
    CASES.append(('r-poisson-calc', s, [('p', r'\) ([=<>] (?:0\.\d+|\d+(?:\.\d+)?))\. Mean', '{code0}')]))
for n, p in ((50, 0.04), (500, 0.002), (10, 0.3), (200, 0.05)):
    CASES.append(('r-poisson-approx', [('Trials n', n), ('Chance p', p)], [('num', r'Largest difference between them: (\d+(?:\.\d+)?)', f'{{k <- 0:({n} + 59); max(abs(dbinom(k, {n}, {p}) - dpois(k, {n} * {p})))}}'), ('num', r'np = (\d+(?:\.\d+)?)\.', f'{n} * {p}')]))
for d in (1, 2, 3, 6):
    tab = f'{{t <- table(rowSums(expand.grid(rep(list(1:6), {d})))) / 6^{d}; t}}'
    CASES.append(('r-dice', [('Number of dice', d)], [('num', r'SD (\d+(?:\.\d+)?)\.', f'sqrt({d} * 35 / 12)'), ('nums', r'sums?: ([\d, ]+) \(', f'{{t <- {tab}; as.numeric(names(t)[abs(t - max(t)) < 1e-12])}}'), ('num', r'\(probability (\d+(?:\.\d+)?)', f'max({tab})')]))
norm = [(0, 1, 'Below a', -1, None), (100, 15, 'Below a', 130, None), (100, 15, 'Above a', 130, None), (100, 15, 'Between', 85, 115), (100, 15, 'Outside', 70, 130), (0, 1, 'Above a', 3.9, None), (-20, 2.5, 'Between', -21.3, -25.75), (50, 10, 'Outside', 49.99, 50.01)]
for mu, sg, ask, a, b in norm:
    s = [('Mean μ', mu), ('SD σ', sg), ('Find', ask), ('a', a)] + ([('b', b)] if b is not None else [])
    zc = [('num', r'z = ([−-]?\d+(?:\.\d+)?)', f'(min({a}, {b if b is not None else a}) - {mu}) / {sg}')]
    CASES.append(('r-normal-calc', s, [('p', r'\) ([=<>] (?:0\.\d+|\d+(?:\.\d+)?))\. In z', '{code0}')] + zc))
inv = [(0, 1, 'Middle', 0.95), (0, 1, 'Lower tail', 0.9), (0, 1, 'Upper tail', 0.05), (100, 15, 'Middle', 0.5), (100, 15, 'Upper tail', 0.999), (-50, 0.5, 'Lower tail', 0.001), (70, 8, 'Middle', 0.683)]
for mu, sg, where, p in inv:
    first = r'(?:below|above|between) \*?\*?([−-]?\d+(?:\.\d+)?)'
    CASES.append(('r-normal-inverse', [('Mean μ', mu), ('SD σ', sg), ('Area in the', where), ('Area', p)], [('num', first, '{code0}[1]')] + ([('num', r'and \*?\*?([−-]?\d+(?:\.\d+)?)\*?\*?\. In', '{code0}[2]')] if where == 'Middle' else [])))
tc = [(10, 'P(|T| > t)', 2.23, 95), (5, 'P(T < t)', -1.5, 90), (1, 'P(T > t)', 3, 99), (3, 'P(|T| > t)', 0, 99.9), (100, 'P(T > t)', 6, 80), (29, 'P(|T| > t)', -2.05, 95), (2, 'P(T < t)', 4.3, 97.5)]
for df, ask, t, conf in tc:
    CASES.append(('r-t-calc', [('df', df), ('Find', ask), ('t', t), ('Confidence %', conf)], [('p', r'\) ([=<>] (?:0\.\d+|\d+(?:\.\d+)?)) with', '{code0}'), ('num', r'critical value is (\d+(?:\.\d+)?)', '{code1}'), ('num', r'critical value is [\d.]+ \(normal: (\d+(?:\.\d+)?)\)', f'qnorm(1 - (1 - {conf} / 100) / 2)'), ('num', r'critical value is (\d+(?:\.\d+)?)', f'qt(1 - (1 - {conf} / 100) / 2, {df})')]))
cf = [('Chi-square', 4, None, 9.49), ('Chi-square', 1, None, 3.84), ('Chi-square', 50, None, 80), ('Chi-square', 2, None, 0), ('F', 3, 20, 3.1), ('F', 1, 1, 10), ('F', 50, 100, 1.2), ('F', 2, 5, 0.5)]
for fam, d1, d2, x in cf:
    s = [('Distribution', fam)] + ([('Top df', d1), ('Bottom df', d2), ('F value', x)] if fam == 'F' else [('df', d1), ('χ² value', x)])
    crit = f'qf(0.95, {d1}, {d2})' if fam == 'F' else f'qchisq(0.95, {d1})'
    CASES.append(('r-chisq-f', s, [('p', r'\) ([=<>] (?:0\.\d+|\d+(?:\.\d+)?)) with', '{code0}'), ('num', r'5% cutoff is (\d+(?:\.\d+)?)', crit)]))

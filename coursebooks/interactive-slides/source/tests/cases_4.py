N = r'([−-]?\d+(?:\.\d+)?)'
P = r'([=<>] (?:0\.\d+|\d+(?:\.\d+)?))'
CASES = []
A = 'c(23, 31, 27, 35, 29, 33, 26, 30, 34, 28)'
B = 'c(25, 22, 28, 24, 21, 27, 26, 23, 20, 25)'
for sh in (0, -3, 4.5, 8, -8):
    perm = f'{{a <- {A}; b <- {B} + {sh}; all <- c(a, b); obs <- mean(a) - mean(b); cm <- combn(20, 10); s <- colSums(matrix(all[cm], nrow = 10)); d <- s / 10 - (sum(all) - s) / 10; %s}}'
    CASES.append(('r-permutation', [('Shift group B by', sh)], [('num', r'Observed difference: ' + N, f'mean({A}) - mean({B} + {sh})'), ('num', r'groups of 10, ([\d,]+) give', perm % 'sum(abs(d) >= abs(obs) - 1e-9)'), ('p', r'Exact p-value ' + P, perm % 'mean(abs(d) >= abs(obs) - 1e-9)')]))
D = 'c(1.2, -0.4, 2.1, 0.8, 1.5, -0.9, 0.6, 1.9, 0.3, -0.2, 1.1, 0.7)'
for sh in (0, -0.6, 0.4, -3, 3, -1.1):
    d = f'round({D} + {sh}, 9)'
    CASES.append(('r-sign-test', [('Shift every difference', sh)], [('num', r'(\d+) nonzero', f'sum({d} != 0)'), ('num', r'differences, (\d+) positive', f'sum({d} > 0)'), ('p', r'p-value ' + P, f'{{d <- {d}; if (sum(d != 0) == 0) 1 else binom.test(sum(d > 0), sum(d != 0))$p.value}}')]))
RA = 'c(12.3, 15.3, 9.3, 18.3, 14.3, 11.3, 16.3, 13.3)'
RB = 'c(10.7, 8.7, 13.7, 7.7, 11.7, 9.7, 12.7)'
for sh in (0, 3, -10, 10, -4):
    w = f'wilcox.test({RA}, {RB} + {sh})'
    CASES.append(('r-rank-sum', [('Shift group B by', sh)], [('num', r'= ' + N + r'\. Exact', f'{w}$statistic'), ('p', r'p-value ' + P, f'{w}$p.value')]))
Y = 'c(2.1, 2.9, 3.4, 4.8, 5.1, 6.3, 6.8, 8.2, 8.9, 9.6, 11.0, %s)'
for last in (12, -20, 30, 11, 0):
    y = Y % last
    CASES.append(('r-spearman', [("Last point's y", last)], [('num', r'Pearson r = ' + N, f'cor(1:12, {y})'), ('num', r'Spearman ρ = ' + N, f'cor(1:12, {y}, method = "spearman")')]))
W = 'c(2.1, 3.5, 0.8, 5.9, 1.7, 4.2, 2.8, 7.4, 1.2, 3.1, 9.8, 2.4, 0.5, 4.9, 3.8, 1.9, 6.3, 2.6, 1.4, 12.1)'
for mu, sg in ((4, 3), (0, 0.5), (10, 6), (3.6, 2.9), (2.5, 1.5)):
    CASES.append(('r-ks', [('Normal mean', mu), ('Normal SD', sg)], [('num', r'D = ' + N, f'ks.test({W}, "pnorm", {mu}, {sg})$statistic')]))
AG = 'c(23, 25, 28, 31, 33, 35, 38, 40, 42, 45, 47, 50, 52, 55, 58, 61, 63, 66, 69, 72)'
CASES.append(('r-random-assignment', [('Who gets the treatment?', 'Volunteers choose')], [('num', r'treatment ' + N, f'mean({AG}[11:20])'), ('num', r'control ' + N, f'mean({AG}[1:10])'), ('num', r'Gap: ' + N, f'mean({AG}[11:20]) - mean({AG}[1:10])'), ('approx:5', r'gap averages ' + N, '0.1')]))
BF = 'c(142, 118, 135, 160, 127, 151, 139, 122, 147, 131)'
NZ = 'c(1.2, -0.8, 0.5, -1.5, 2.0, -0.3, 0.9, -1.1, 0.4, -0.6)'
for e in (3, 0, 8, 0.7, 5.5):
    af = f'({BF} - {e} + {NZ})'
    CASES.append(('r-pairing', [('Drop after treatment', e)], [('num', r'Paired t = ' + N, f't.test({af}, {BF}, paired = TRUE)$statistic'), ('p', r'df, p-value ' + P, f't.test({af}, {BF}, paired = TRUE)$p.value'),
        ('num', r'\(Welch\): t = ' + N, f't.test({af}, {BF})$statistic'), ('p', r'\(Welch\): t = [−-]?[\d.]+, p-value ' + P, f't.test({af}, {BF})$p.value')]))
for fe, we, ie in ((5, 3, 4), (0, 0, 0), (-5, 10, -10), (2.5, -1.5, 7.5)):
    CASES.append(('r-factorial', [('Fertilizer effect', fe), ('Water effect', we), ('Interaction', ie)], [('num', r'adds ' + N + ' with low', f'{fe}'), ('num', r'and ' + N + ' with high', f'{fe} + {ie}'), ('num', r'The difference, ' + N, f'{ie}')]))
for d, s, pw, a in ((5, 10, 80, '0.05'), (1, 30, 99, '0.01'), (7.5, 12, 90, '0.05'), (3, 8, 95, '0.01')):
    pt = f'power.t.test(delta = {d}, sd = {s}, power = {pw / 100}, sig.level = {a})$n'
    CASES.append(('r-sample-size', [('Difference', d), ('SD', s), ('Power %', pw), ('α', a)], [('approx:0.0005', r'n = ' + N + ', so', pt), ('num', r'\*?\*?(\d+) per group', f'ceiling({pt})'),
        ('num', r'gives ' + N + ', or', f'2 * (qnorm(1 - {a} / 2) + qnorm({pw / 100}))^2 * {s}^2 / {d}^2')]))
CASES.append(('r-sample-size', [('Difference', 20), ('SD', 1), ('Power %', 50), ('α', '0.10')], [('str', r'(smallest possible design)', '"smallest possible design"'), ('num', r'\*?\*?(\d+) per group', 'max(2, ceiling(power.t.test(delta = 20, sd = 1, power = 0.5, sig.level = 0.10)$n))')]))

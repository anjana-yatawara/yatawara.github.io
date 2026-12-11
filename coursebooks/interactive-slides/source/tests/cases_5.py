N = r'([−-]?\d+(?:\.\d+)?)'
CASES = []
for flips, a, b in ((['Heads'] * 3 + ['Tails'] * 2, 1, 1), ([], 2, 5), (['Tails'] * 7 + ['Heads'], 0.5, 0.5), (['Heads'] * 12, 10, 10)):
    h = flips.count('Heads'); t = flips.count('Tails')
    s = [('button:Start over', None)] + [('Prior a', a), ('Prior b', b)] + [('button:' + f, None) for f in flips]
    CASES.append(('r-coin-flips', s, [('num', r'mean ' + N, f'({a} + {h}) / ({a} + {b} + {len(flips)})'), ('num', r'credible interval \(' + N, f'qbeta(0.025, {a} + {h}, {b} + {t})'), ('num', r'credible interval \([\d.]+, ' + N, f'qbeta(0.975, {a} + {h}, {b} + {t})')]))
for n in (1, 5, 50, 17):
    CASES.append(('r-max-uniform', [('Sample size n', n)], [('num', r'averages ' + N + ', always', f'{n} * 100 / ({n} + 1)'), ('num', r'SD ' + N + r'\. Twice', f'100 / sqrt({n} * ({n} + 2))'), ('num', r'its SD is ' + N, f'100 / sqrt(3 * {n})')]))
for rho, x0 in ((0.6, 1.5), (-0.95, 2.5), (0, -1), (0.85, -2.2)):
    CASES.append(('r-bivariate-normal', [('Correlation ρ', rho), ('Slice at x', x0)], [('num', r'ρx = ' + N, f'{rho} * {x0}'), ('num', r'√\(1 − ρ²\) = ' + N, f'sqrt(1 - ({rho})^2)')]))
for p, q, st in ((0.2, 0.5, 'Sunny'), (0.9, 0.05, 'Rainy'), (0.01, 0.99, 'Sunny'), (0.33, 0.47, 'Rainy')):
    v0 = 'c(1, 0)' if st == 'Sunny' else 'c(0, 1)'
    m = f'{{P <- matrix(c(1 - {p}, {p}, {q}, 1 - {q}), 2, byrow = TRUE); v <- {v0}; for (i in 1:%d) v <- v %%*%% P; v[2]}}'
    CASES.append(('r-markov-chain', [('Sunny → rainy', p), ('Rainy → sunny', q), ('Day 0', st)], [('num', r'day 1: ' + N, m % 1), ('num', r'day 7: ' + N, m % 7), ('num', r'p/\(p \+ q\) = ' + N, f'{p} / ({p} + {q})')]))
for phi in (0.7, 0, -0.95, 0.95):
    CASES.append(('r-ar1', [('φ', phi)], [('num', r'theory φ = ' + N, f'{phi}'), ('abs:0.25', r'sample ' + N, f'{phi}')]))
XY = 'matrix(c(5.07, 4.99, 7.45, 5.11, 4.4, 3.27, 6.14, 4.64, 6.49, 3.6, 8.13, 5.81, 6.36, 4.72, 4.24, 3.87, 6.65, 4.85, 4.69, 4.3, 3.26, 1.9, 5.79, 4.0, 1.16, 1.13, 4.06, 2.6, 2.02, 2.23, 6.79, 4.91, 3.51, 3.38, 6.43, 4.65, 6.09, 5.38, 4.59, 3.18, 5.7, 4.59, 7.2, 4.42, 3.68, 2.62, 1.53, 2.01, 6.06, 4.12, 7.77, 6.24, 6.25, 5.03, 6.91, 4.21, 6.23, 5.16, 1.46, 2.12, 4.5, 4.25, 4.12, 3.46, 5.69, 3.8, 6.2, 4.64, 5.98, 4.23, 7.17, 5.73, 4.64, 4.23, 7.52, 6.77, 1.85, 2.73, 5.93, 4.49), ncol = 2, byrow = TRUE)'
for ang in (70, 0, 90, 33):
    CASES.append(('r-pca', [('Line angle (°)', ang)], [('num', r'along the line: ' + N, f'{{t <- {ang} * pi / 180; var({XY} %*% c(cos(t), sin(t)))[1]}}'), ('num', r'Most spread: ' + N, f'prcomp({XY})$sdev[1]^2'), ('num', r'Across it: ' + N, f'prcomp({XY})$sdev[2]^2'),
        ('num', r'at ' + N + '°', f'{{r <- prcomp({XY})$rotation[, 1]; (atan2(r[2], r[1]) * 180 / pi) %% 180}}')]))
KM = 'matrix(c(8.2, 3.48, 3.82, 0.4, 6.56, 4.09, 5.19, 7.73, 4.72, 6.47, 4.52, 7.49, 4.92, 6.9, 3.42, 2.38, 1.09, 3.13, 2.22, 3.36, 3.62, 7.3, 1.73, 0.82, 6.34, 3.35, 4.54, 6.25, 3.76, 6.69, 0.86, 2.51, 2.08, 5.7, 1.99, 1.82, 8.19, 5.31, 1.33, 2.27, 6.26, 2.42, 3.17, 0.56, 6.83, 1.7, 4.17, 7.99, 1.48, 2.63, 7.28, 2.92, 4.02, 7.83, 6.8, 1.84, 6.58, 1.7, 8.9, 3.06), ncol = 2, byrow = TRUE)'
for k in (2, 3, 4, 5):
    CASES.append(('r-kmeans', [('button:Start over', None), ('Clusters k', k)] + [('button:Next step', None)] * 20, [('num', r'sum of squares ' + N, f'kmeans({KM}, centers = {KM}[1:{k}, , drop = FALSE], algorithm = "Lloyd", iter.max = 100)$tot.withinss'), ('str', r'(has converged)', '"has converged"')]))
KX = 'matrix(c(3.5, 3.6, 3.73, 3.7, 3.26, 3.23, 1.05, 2.78, 2.03, 3.16, 2.39, 3.8, 4.06, 3.4, 3.41, 3.12, 2.42, 2.79, 2.36, 3.5, 3.02, 3.76, 1.27, 4.15, 2.01, 2.05, 2.74, 2.27, 3.38, 2.25, 1.61, 1.9, 4.71, 3.06, 1.48, 3.01, 0.98, 5.33, 1.02, 3.62, 6.71, 3.11, 6.39, 6.3, 6.61, 5.34, 7.23, 5.21, 6.44, 4.84, 6.82, 3.78, 7.03, 4.34, 4.58, 5.47, 8.2, 6.25, 5.33, 5.91, 5.41, 4.84, 6.12, 1.99, 6.25, 3.66, 5.09, 3.08, 4.03, 3.77, 7.07, 7.17, 5.97, 6.42, 5.66, 2.51, 6.19, 5.58, 5.44, 5.39), ncol = 2, byrow = TRUE)'
for k in (1, 5, 9, 15):
    CASES.append(('r-knn', [('Neighbors k', k)], [('num', r'accuracy: ' + N + '%', f'{{cl <- factor(rep(c("A", "B"), each = 20)); 100 * mean(class::knn.cv({KX}, cl, k = {k}) == cl)}}')]))

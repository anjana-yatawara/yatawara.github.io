"""Plain-English names, groups and download file names for every page of the book."""

# The 19 steps: slug -> (page title, download file name)
STEPS = {
    '01-title': ('Make a title slide', '01-title-slide.qmd'),
    '02-text': ('Add slides and bullet points', '02-slides-and-text.qmd'),
    '03-math': ('Write equations', '03-equations.qmd'),
    '04-r': ('Show R code and its output', '04-r-code-and-output.qmd'),
    '05-layout': ('Put things side by side', '05-side-by-side.qmd'),
    '06-reveal': ('Show points one at a time', '06-one-at-a-time.qmd'),
    '07-look': ('Change colors and fonts', '07-colors-and-fonts.qmd'),
    '08-slider': ('Add a slider', '08-add-a-slider.qmd'),
    '09-curve': ('Let a slider move a curve', '09-slider-moves-a-curve.qmd'),
    '10-area': ('Shade an area under a curve', '10-shade-an-area.qmd'),
    '11-choose': ('Let students pick an option', '11-pick-an-option.qmd'),
    '12-draw': ('Draw a random sample with a button', '12-draw-a-sample.qmd'),
    '13-build': ('Build a simulation one click at a time', '13-build-a-simulation.qmd'),
    '14-play': ('Add Play and Pause buttons', '14-play-and-pause.qmd'),
    '15-link': ('One slider, two plots', '15-one-slider-two-plots.qmd'),
    '16-rdata': ('Use your own data from R', '16-data-from-r.qmd'),
    '17-check': ('Ask a question, then show the answer', '17-question-then-answer.qmd'),
    '18-steps': ('Step through an algorithm', '18-step-through-an-algorithm.qmd'),
    '19-ronly': ('A slider made with R only', '19-slider-with-r-only.qmd'),
}
EXTRA_FILES = {'20-access': 'accessible-example.qmd', 'starter': 'my-first-slides.qmd'}

# Ready-made slides, numbered from 20 in this order: (group name, [(slug, page title, short file name)])
GROUPS = [
    ('Describe data', [
        ('r-histogram', 'Histogram bins change the picture', 'histogram-bins'),
        ('r-mean-median', 'Mean versus median', 'mean-versus-median'),
        ('r-boxplot', 'Boxplots and outliers', 'boxplot-and-outliers'),
        ('r-sd', 'Standard deviation', 'standard-deviation')]),
    ('Probability', [
        ('r-expected-value', 'Expected value', 'expected-value'),
        ('r-bayes', 'What a positive test means', 'positive-test'),
        ('r-binomial-calc', 'Binomial probabilities', 'binomial-probabilities'),
        ('r-binomial', 'Binomial shape and the normal curve', 'binomial-shape'),
        ('r-poisson-calc', 'Poisson probabilities', 'poisson-probabilities'),
        ('r-poisson-approx', 'Poisson approximation to the binomial', 'poisson-approximation'),
        ('r-dice', 'Sums of dice', 'sums-of-dice')]),
    ('Normal, t, chi-square and F', [
        ('r-normal-calc', 'Normal probabilities (z)', 'normal-probabilities'),
        ('r-normal-inverse', 'Normal cutoffs from a probability', 'normal-cutoffs'),
        ('r-t-calc', 't probabilities and critical values', 't-probabilities'),
        ('r-chisq-f', 'Chi-square and F tail areas', 'chi-square-and-f'),
        ('r-distributions', 'Explore families of distributions', 'distribution-families')]),
    ('Sampling', [
        ('r-clt', 'Sample means from any population', 'central-limit-theorem'),
        ('r-sample-proportions', 'How sample proportions vary', 'sample-proportions')]),
    ('Confidence intervals', [
        ('r-confidence-intervals', 'What 95% confidence means', 'confidence-coverage'),
        ('r-margin-of-error', 'Margin of error and sample size', 'margin-of-error'),
        ('r-z-vs-t', 'Why small samples need t', 'z-or-t'),
        ('r-bootstrap', 'The bootstrap', 'bootstrap')]),
    ('Hypothesis tests', [
        ('r-p-value', 'The p-value as an area', 'p-value'),
        ('r-power', 'Power of a test', 'power'),
        ('r-one-sample-t', 'One-sample t test', 'one-sample-t-test'),
        ('r-two-sample-t', 'Two-sample t test', 'two-sample-t-test'),
        ('r-many-tests', 'Many tests and false alarms', 'many-tests'),
        ('r-chisq-2x2', 'Chi-square test for a 2 × 2 table', 'chi-square-test'),
        ('r-anova', 'One-way ANOVA', 'one-way-anova')]),
    ('Regression', [
        ('r-correlation', 'What a correlation looks like', 'correlation'),
        ('r-residuals', 'Residual plots', 'residual-plots'),
        ('r-r-squared', 'What R² measures', 'r-squared'),
        ('r-influence', 'One point can move the line', 'influential-point'),
        ('r-bands', 'Confidence and prediction bands', 'confidence-and-prediction-bands'),
        ('r-log-transform', 'A log transform straightens a curve', 'log-transform'),
        ('r-simpson', "Simpson's paradox", 'simpsons-paradox'),
        ('r-interaction', 'Interaction: different slopes', 'interaction'),
        ('r-collinearity', 'Correlated predictors', 'correlated-predictors'),
        ('r-overfitting', 'Overfitting', 'overfitting')]),
    ('Classification', [
        ('r-logistic', 'Logistic regression by eye', 'logistic-regression'),
        ('r-threshold', 'Thresholds and two kinds of mistakes', 'threshold'),
        ('r-roc', 'ROC curve and AUC', 'roc-curve'),
        ('r-knn', 'k-nearest neighbors', 'nearest-neighbors')]),
    ('Nonparametric methods', [
        ('r-permutation', 'Permutation test', 'permutation-test'),
        ('r-sign-test', 'Sign test', 'sign-test'),
        ('r-rank-sum', 'Wilcoxon rank-sum test', 'rank-sum-test'),
        ('r-spearman', 'Spearman versus Pearson', 'spearman-and-pearson'),
        ('r-ks', 'Empirical CDF and the KS distance', 'ks-distance'),
        ('r-kernel-density', 'Kernel density bandwidth', 'kernel-density')]),
    ('Design of experiments', [
        ('r-random-assignment', 'Random assignment', 'random-assignment'),
        ('r-pairing', 'Paired designs', 'paired-design'),
        ('r-factorial', 'Two factors: a 2 × 2 design', 'factorial-design'),
        ('r-sample-size', 'Sample size for two groups', 'sample-size')]),
    ('Bayesian thinking', [
        ('r-bayes-update', 'From prior to posterior', 'prior-to-posterior'),
        ('r-coin-flips', 'Update with real coin flips', 'coin-flips')]),
    ('Estimation theory', [
        ('r-likelihood', 'The likelihood function', 'likelihood'),
        ('r-bias', 'Why divide by n − 1', 'divide-by-n-minus-1'),
        ('r-max-uniform', 'Estimating a maximum', 'estimating-a-maximum'),
        ('r-bivariate-normal', 'Regression to the mean', 'regression-to-the-mean')]),
    ('Simulation and random processes', [
        ('r-monte-carlo', 'Monte Carlo estimate of π', 'monte-carlo'),
        ('r-random-walk', 'Random walks', 'random-walks'),
        ('r-markov-chain', 'A two-state Markov chain', 'markov-chain'),
        ('r-metropolis', 'The Metropolis algorithm', 'metropolis')]),
    ('Time series and multivariate', [
        ('r-ar1', 'Autocorrelation in a time series', 'autocorrelation'),
        ('r-pca', 'Principal components', 'principal-components'),
        ('r-kmeans', 'k-means clustering', 'k-means')]),
]

# Pre-registration, paper 3 stage 2: "How many bets should you make?"

*Committed 28 Nov 2026, before any stage-2 out-of-sample, post-publication, across-strategy or
non-US return was computed. The theory is THEORY.md §10–§14; power is in `power.json`; the code
that will run the tests is `scripts/ep2_run.py` (written after this file and committed
separately). Any change after this commit is logged in §9 as a dated deviation.*

## 1. Question and hypotheses

One rule, from THEORY (10.1)–(10.3): act on the evidence-scaled payoff of a signal, price
concentration with the full covariance, and move along the maximum-entropy (Gibbs) dial to the
utility optimum. Does this rule get the number of bets right at both levels, and does it predict
how much an investor should de-concentrate after a signal is published?

**Within a strategy (US, Chen–Zimmermann VW deciles, 169 predictors):**
- **W1 (direction).** Across predictors, the ex-ante in-sample t-statistic is negatively
  related to the ex-post post-publication optimal dial level. Spearman < 0, one-sided
  permutation p < 0.05. Power 0.75–0.79.
- **W2 (value).** The publication-adjusted rule R-pub (d = 0.58, c = 1) beats 1/N across
  deciles after publication. The statistic is the predictor-equal-weighted mean CEQ gain, with
  a one-sided z on the two-way clustered SE at 5%. Power 0.87–0.94.
- **W3 (amount, pooled).** The post-publication pooled optimal level (the argmax over the
  level grid of the cross-predictor mean CEQ gain) has a 90% two-way bootstrap interval that
  contains the level nearest the median predicted R-pub level.
- **W4 (amount, per predictor; descriptive).** The mean absolute log error between each
  predictor's ex-post optimal level and its R-pub prediction is smaller than for three naive
  predictions:
  - always 1/N;
  - R-believe (d = 0);
  - one constant level for all predictors (the median R-pub level).

**Publication shock (US, within level):**
- **H-P1 (amount).** McLean–Pontiff's d = 0.58 lies inside the 90% two-way bootstrap interval
  of the implied haircut d\* (THEORY 12.1).
- **H-P2 (direction).** That interval excludes 0. Power about 0.9.
- **H-P3 (descriptive).** Point test G(0.60) − G(0) > 0 (power 0.27–0.42). Also the
  before/after picture: the pooled in-sample optimal level against the pooled post-publication
  optimal level.

**Across strategies (US, predictors as assets):**
- **A1 (value).** The across rule A-R1 has a higher Sharpe ratio than 1/N across published
  predictors.
  - Tests: JKM and Ledoit–Wolf, one-sided 5%.
  - Power 0.63 at the ex-ante central IC = 0.02 (one third of the full-information
    post-haircut IC of 0.067 implied by the in-sample calibration). Power is 0.15 at IC = 0.01,
    and higher at 0.03–0.05 (`power.json`).
  - **Confirmatory, with that caveat stated.**
- **A2 (amount; descriptive).** The ex-post best fixed level on the across dial lies inside the
  90% block-bootstrap interval around the mean A-R1 predicted level.
- **A3 (descriptive).** The mean monthly Spearman IC between past evidence z and next-month
  predictor returns, with a Newey–West t (12 lags).

**One formula (U, summary).** The rule "works at both levels" if W2 and A1 both pass; "gets the
amount right at both levels" if W3 and A2 both pass. Anything less is reported as it is.

**Equivalence.** A TOST against 1/N is reported for W2 and A1. The margins are 0.05%/month CEQ
(within) and 0.03 monthly Sharpe (across). Equivalence is declared if the 90% interval lies
inside the margin.

## 2. Data, fixed

- **Chen & Zimmermann Data Release 2026.10** (data to Dec 2025; SHA-256 in
  `results/entropy_portfolio_2/DATA.md`).
  - Primary: `PredictorAltPorts_DecilesVW` (value-weighted deciles).
  - Secondary: `PredictorAltPorts_Deciles` (original-paper weighting).
- **Predictors:** the 169 with ten deciles and at least 60 in-sample months
  (`calibration.csv`).
- **Excess returns** use the French RF.
- **Windows per predictor:**
  - in-sample = SampleStartYear-01 … SampleEndYear-12 (SignalDoc);
  - pre-publication out-of-sample = after the sample end through Year-12;
  - post-publication = (Year + 1)-01 … 2025-12.
- **JKP Global Factor Data** (capped VW): monthly long-short factors and tercile portfolios for
  USA, world ex-US, developed, emerging and India. Publication year is the year in the `cite`
  column of JKP's `factor_details.xlsx`, and in-sample period is its `in-sample period`
  column. Factors without both are dropped.

## 3. Rules and parameters, fixed

- γ = 2.5 within; free leverage (Sharpe) across.
- β grid: 0 to 8 in 1,601 steps.
- Level grid: N_eff/K ∈ {1, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.15, 0.11}.
- **Within-strategy rules** (all estimated on the in-sample window only):

  | Rule | Description |
  |---|---|
  | R-pub (primary) | b × (1 − 0.58), c = 1 |
  | R-believe | b, c = 1 |
  | R-JS | b, c = 1 − 1/t² (0 if t ≤ 1) |
  | R-pub32JS | b × 0.68, c_JS(0.68 t) |
  | top decile | the most concentrated level |
  | 1/N | equal weight across deciles |

- **Across rules:**

  | Rule | Description |
  |---|---|
  | A-R1 (primary) | THEORY (10.3), z from the expanding own t-stat, c_JS of the trailing-120-month f t-stat, Ledoit–Wolf Σ̂ over 60 months, μ̄ the trailing-60 mean of 1/N |
  | A-R2 | the same with c = 1 when the mean of f > 0 |
  | A-pubT | z from the published T-Stat (SignalDoc), c_JS |
  | 1/N | equal weight across the eligible published predictors |
  | fixed levels | the level grid |

  - Eligible at t: published in a calendar year before t, with a complete trailing 60 months.
  - Evaluation starts at the first month with at least 20 eligible predictors and 120 months of
    f history, and ends 2025-12.
- **Costs.**
  - Chen–Zimmermann portfolio returns are gross. The primary results are gross, as
    Chen–Zimmermann report them.
  - Within, the cost sensitivity charges 10 bp/month × (1 − N_eff/K)/(1 − 0.104): concentrating
    in one extreme decile costs at most 10 bp/month more than 1/N.
  - Across, the sensitivity charges 10 bp per unit of weight turnover across sleeves.

## 4. Inference, fixed

- **Two-way clustering** (month, predictor) for every within-level pooled statistic:
  - Cameron–Gelbach–Miller standard error, floored at the larger one-way variance;
  - intervals from a pigeonhole bootstrap (predictors resampled with replacement × 12-month
    calendar blocks resampled with replacement), 999 draws, seed 20261128.
- **Sharpe tests** on the predictor-averaged monthly return series (within) and on the sleeve
  returns (across): Jobson–Korkie–Memmel and Ledoit–Wolf (2008; block 5, 4,999 draws).
- **Multiple testing:**
  - Hansen SPA (consistent p) of all rule variants against 1/N, per level;
  - PBO by CSCV (S = 16) over the level grid plus the rule variants, per level.
- **Permutation p** for W1: 9,999 permutations of t across predictors.

## 5. Holdouts, chosen now, run once after the US

- **Geographic (primary holdout):** JKP world ex-US (reported first), then developed and emerging
  separately.
  - Within: the tercile dial, K = 3. The windows use JKP's own in-sample period and the US
    publication year.
  - Across: JKP long-short factors as sleeves, eligibility by US publication year.
  - The same rules and tests (W1–W4, H-P1–H-P3, A1–A3) apply with K = 3.
  - Jacobs & Müller (2020) find little post-publication decay outside the US. So a failure of
    H-P1 abroad is **not** a failure of the rule's mechanics; it is reported as evidence on
    whether the shock transmits.
- **India (replication, reported separately):** JKP India, the same design. India's history is
  short (JKP from about 1988), so its within-level tests are descriptive.
- **No US time holdout** (THEORY §14): it would remove 49% of post-publication months.

## 6. What has already been seen (honest list)

1. **Paper 3, all of it:**
   - India top-100 2010–2020 and US PIT S&P 2005–2020 for three signals;
   - its 2021–2025 stock-level holdout, where the signals lost their information and 1/N won;
   - paper 3's over-concentration finding (+0.28 of N, 6/6).
2. **Stage 2 data looked at before this file:**
   - each predictor's **in-sample** VW decile returns (calibration and power);
   - the **count** of post-publication months per predictor;
   - first rows and date ranges of the JKP USA factor file and the India portfolio file;
   - SignalDoc columns.
   - **No** post-sample, post-publication, across-strategy or non-US return statistic was
     computed.
3. **The post hoc blind-spot check (THEORY §13)** used paper 3's frozen returns.
4. **Literature priors:**
   - McLean–Pontiff (post-publication decline, about 58%);
   - Chen–Welch 2026 (post-2005 non-micro anomalies near zero);
   - Jacobs–Müller 2020 (little decay abroad).
   - These shaped the hypotheses and are why "1/N after publication" (d\* near 1) is named in
     advance as the main alternative.

## 7. What would count as each outcome

- **The rule's best case.** W1, W2, W3, H-P1 and H-P2 pass in the US; A1 passes; and H-P1/H-P2
  replicate ex-US.
- **Partial cases:**
  - **direction without amount:** W1/H-P2 pass, W3/H-P1 fail;
  - **amount right only within strategies:** W3 passes, A2 fails;
  - **1/N wins after publication:** d\* near 1 with W2 failing. That is consistent with
    Chen–Welch and would itself be a result: the rule's de-concentration was too small.
- Every one of these is reported, with nulls, in `NOTE_2.md`.

## 8. Software

`~/.venvs/strategyhub/bin/python` (numpy 1.24, pandas 2.0.3, scipy 1.11), `OMP_NUM_THREADS=1`,
seed 20261128. Paper 3's `ep_lib.py` provides the Sharpe tests, Ledoit–Wolf, SPA and PBO; it is
unit-tested in `ep_tests.py`.

## 9. Deviations (dated; empty at commit)

- **D1 (28 Nov 2026, computational, before reading any across result).** The across-strategy
  rule searches every 4th point of the β grid (401 points, step 0.02) instead of all 1,601,
  because of the K × K covariance at each month. The within-strategy level uses the full grid.
- **D2 (28 Nov 2026, bug fix, no result read).** The first within run stopped on an index
  error: the calendar grid started in 1927, and some deciles start in 1926-07. The grid now
  starts in 1926-01. No result had been produced.
- **D3 (28 Nov 2026, reporting).** The W4 "constant" prediction uses the median predicted
  R-pub level (0.67), not a grid point.
- **Note on the JKM p-value for W2's Sharpe test.** The rule and 1/N averaged series correlate
  about 0.999, so the JKM variance is tiny and p rounds to 0. Ledoit–Wolf (p = 0.001) is the one
  to read.

- **D4 (28 Nov 2026, before the holdout was read).** JKP's `factor_details.xlsx` signs the
  published t-statistic by factor direction. The secondary "published t" score uses its absolute
  value. The primary rules do not use it.
- **D5 (28 Nov 2026, bug fix after the referee).** A2 was coded in reverse: it bootstrapped the
  ex-post best level and checked the predicted level. It now follows §1: the bootstrap interval
  is around the mean predicted level, and the best fixed level must lie inside it. The reversed
  version is kept in the json as `reverse_version`.
  - Under the registered version, US A2 **fails** (the reversed version had passed).
  - Level and d\* intervals now use grid-point quantiles instead of interpolated ones.
  - The A1 cost test now nets costs from both sides.
  - The holdout had been run once on the earlier code. Its output was not read; it was re-run
    once on the corrected code, and only that run is reported.
- **D6 (28 Nov 2026, not pre-registered; added after the referee).** These are reported and
  labelled, never counted as confirmations:
  - the no-signal decomposition of W2 (d = 1 vs 1/N; d = 0.6 vs d = 1);
  - d\* in the pre-publication out-of-sample window;
  - the same-calendar-month publication contrast;
  - d\* for predictors published from 2014 on;
  - the share of post-publication months after 2005.

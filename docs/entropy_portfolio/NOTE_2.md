# How many bets should you make? One evidence-matched rule, two levels, and publication as a shock

*Paper 3, stage 2. Working note, 28 Nov 2026. Pre-registered in `PREREGISTRATION_2.md`
(committed before any result). Theory: `THEORY.md` §10–§14. Code: `scripts/ep2_*.py`.
Numbers: `results/entropy_portfolio_2/`. This version reports the US run (§3–§5) and the
pre-registered geographic holdout and India (§6).*

## 1. The answer in plain language

*Revised after the referee report (`REFEREE_REPORT_2.md`, `REFEREE_RESPONSE_2.md`). Three
statements in the first version were too strong. They are corrected here; the old wording is
listed in the response.*

Every quant makes the same choice twice: how many stocks to hold inside a strategy, and how
many strategies to hold inside a fund. Paper 3 proposed one rule for that choice. Act on as much
of a signal as your evidence supports, and keep the rest of the portfolio spread out toward the
maximum-entropy, equal-weight end. Stage 2 tests the rule on 169 published US stock-return
predictors (Chen–Zimmermann's open-source data, to December 2025). Each paper's publication date
is treated as a dated outside shock to how much its signal is worth.

**What held:**
- **After publication, the data reward a large haircut, in line with the literature's size.**
  - Here "the evidence" means each predictor's value-weighted in-sample estimate. That is about
    half the strength the papers report (median t 2.0 vs 4.1).
  - Believing that estimate, the theory says hold about 3 of 10 deciles' worth of effective
    bets. After McLean & Pontiff's (2016) 58% decay is applied, it says about 7 of 10.
  - In the data, the best pooled level was 4 (the papers' own samples), then 6 (after the sample
    but before publication), then 8 (after publication).
  - The haircut that post-publication returns reward most is **0.75 (90% interval 0.40–1.00)**.
    0.58 is inside that interval and 0 is outside it, so H-P1 and H-P2 pass. The same holds with
    the papers' own weighting (0.75, interval 0.50–0.85).
  - The interval also includes 1, the "ignore the signal" end, which was named in advance as the
    main alternative (11% of bootstrap draws).
- **The pooled amount within a strategy is right.** After publication the best pooled level is
  0.8 of N (90% interval 0.7–0.9), and the theory's median prediction, 0.67 (grid point 0.7), is
  inside. With the papers' own weighting it is not (prediction 0.5, interval 0.6–0.9).

**What failed or is not identified:**
- **Publication is not separated from calendar time.**
  - 85% of post-publication predictor-months fall in 2005 or later, when anomalies weakened
    everywhere (Chen–Welch 2026).
  - Half of the pooled shift (4 → 6) happens *before* publication.
  - The decisive check fails. Within the same calendar month, predictors already published do
    not reward the haircut more than predictors not yet published: −2.8 bp, Newey–West t = −1.03.
  - So the shift is consistent with a publication effect, a post-2005 decline, or
    out-of-sample decay, and this design cannot tell them apart.
  - The 0.58 input is also not fully ex ante: 156 of the 169 predictors were published by 2013,
    inside the period McLean–Pontiff studied.
- **Most of the rule's gain over equal weight uses no signal.**
  - The publication-adjusted rule beats 1/N by +2.7 bp a month (z = 1.63, p = 0.052): a narrow
    miss of the pre-registered 5% test (bootstrap: 10% of draws ≤ 0).
  - But 2.0 of those 2.7 bp come from the no-signal end of the dial, a minimum-variance tilt
    along the score.
  - The part that uses the evidence is **+0.7 bp, z = 0.67**.
- **No rule beats 1/N after costs.** Under the stylised cost charge every rule's gain is
  negative. R-pub (−1.4 bp) and R-pub32JS (−2.1 bp) are not significantly worse; the others are.
- **The direction, predictor by predictor (W1).** The Spearman correlation is +0.01. Pooled by
  evidence tercile the direction appears (best levels 1.0, 0.9 and 0.7), but per predictor it
  does not.
- **Per-predictor predictions do not beat naive ones (W4).** The mean absolute log error is 0.71,
  against 0.65 for "always 1/N" and 0.63 for "one constant level". It is better than 1.00 for
  acting on the unhaircut estimate.
- **Across strategies the rule does not beat 1/N (A1), and its amount is wrong (A2).**
  - Sharpe 0.253 vs 0.194 a month, one-sided JKM p = 0.12.
  - Past evidence does predict strategy returns (cross-sectional IC 0.041, Newey–West t = 5.1).
  - The rule went to 1/N for long stretches (37% of months, including all but two months from
    2010 to 2018).
  - Its average predicted level (0.79, interval 0.72–0.86) misses the best fixed level, 0.6.

**The geographic holdout (§6) changes the picture.**
- Outside the US, signals did not lose value after US publication: the best haircut is 0 in
  every market, so the publication tests fail there, as Jacobs & Müller (2020) would predict.
- Where the signals kept their information, the other parts of the rule hold, and strongly:
  - stronger evidence goes with a more concentrated best portfolio, factor by factor (world
    ex-US Spearman −0.39, p = 0.0001);
  - the evidence part of the within-strategy gain is significant (z = 4.0);
  - the evidence-tilted fund beats 1/N across strategies (Sharpe 0.48 vs 0.38, p = 0.002).
- The predicted *amount* is still off. The data want the most concentrated point of a coarse
  three-tercile dial.

**Classification against the pre-registered outcomes (§7):** "amount right only within
strategies". The publication shift has the predicted direction and size, but the same-month
contrast does not attribute it to publication. "Works at both levels" is not met.

**One sentence:** evidence tells you how many bets to make where the evidence still carries
information: outside the US, stronger evidence meant fewer, bigger bets and beat equal weight at
both levels. In the US after 2005 the signals faded, the right move was back toward equal
weight by about the literature's haircut, and this design cannot say that publication, rather
than calendar time, caused it.

## 2. Design (pre-registered)

- **Within a strategy.**
  - Assets: each predictor's ten value-weighted decile portfolios.
  - The maximum-entropy dial w(β) ∝ exp(βz) runs from equal weight (10 effective deciles)
    to nearly all in decile 10.
  - The rule (THEORY 10.2) uses the in-sample payoff of the signal, scaled by (1 − d), and the
    in-sample covariance.
  - Windows: in-sample (the original paper's sample), after the sample but before
    publication, and after publication (to 2025-12); 40,567 predictor-months after
    publication.
- **Across strategies.**
  - Assets: the long-short sleeves of every predictor published before the current year
    (27 sleeves in 1997, 145 in 2025).
  - Score: each sleeve's own past t-statistic.
  - The rule (THEORY 10.3) uses the trailing IC payoff, a Ledoit–Wolf covariance and the
    Sharpe objective.
  - Evaluation: 1997-01 to 2025-12 (348 months).
- **Inference:**
  - two-way clustering (month × predictor; pigeonhole bootstrap, 999 draws);
  - JKM and Ledoit–Wolf Sharpe tests, Hansen SPA, PBO;
  - power computed before the run (THEORY §14).

## 3. Results: within a strategy (US, VW deciles; `us/summary.json`)

| Test (pre-registered) | Result | Verdict |
|---|---|---|
| W2: R-pub beats 1/N after publication (CEQ) | +0.027%/month, z = 1.63, p = 0.052; 90% CI −0.007 to +0.064; 10% of bootstrap draws ≤ 0 | **narrow fail** at 5% |
| — of which no signal: d = 1 (minimum-variance end of the dial) vs 1/N | +0.020%/month, z = 1.29 | (added after the referee) |
| — of which evidence: R-pub (d = 0.60) vs d = 1 | **+0.007%/month, z = 0.67** | the evidence adds little |
| W2 Sharpe (predictor-averaged monthly series) | 0.157 vs 0.146; LW p = 0.001 | pass (secondary; equal weight per *month*, no clustering, and largely the no-signal tilt) |
| W2, OP weighting (secondary) | +0.039%/month, z = 1.88 | pass |
| W1: Spearman(ex-ante t, ex-post optimal level) < 0 | +0.012, p = 0.56 | **fail** |
| W3: predicted pooled level inside the 90% interval | best 0.8 [0.7, 0.9]; predicted 0.67 → 0.7; draws at 0.9: 42%, 0.8: 38%, 0.7: 13%, 1/N: 5% | **pass** (at the edge) |
| W3, OP weighting | best 0.8 [0.6, 0.9]; predicted 0.46 → 0.5 | fail |
| W4: per-predictor log error vs naive (descriptive) | R-pub 0.71; 1/N 0.65; constant 0.63; believe 1.00 | fails vs naive (1/N is a grid point, so the naive benchmarks are favoured mechanically) |
| H-P1: 0.58 inside the d\* interval | d\* = 0.75 [0.40, 1.00] (OP: 0.75 [0.50, 0.85]) | **pass** |
| H-P2: d\* interval excludes 0 | yes (both weightings) | **pass** |
| H-P3 (descriptive): G(0.60) − G(0) | +0.028%/month, z = 1.72 | — |
| SPA, rules vs 1/N | consistent p = 0.014 | on month-averaged series (see W2 Sharpe) |
| PBO over levels and rules | 0.49 | the in-sample-best variant is a coin flip out of sample |

**Other rule variants after publication (CEQ gain over 1/N, %/month):**

| Rule | Gain | z |
|---|---|---|
| R-pub | +0.027 | 1.63 |
| d = 1 (no signal) | +0.020 | 1.29 |
| R-pub32JS | +0.020 | 1.30 |
| R-JS | +0.003 | 0.18 |
| R-believe | −0.001 | −0.03 |
| Top decile | −0.107 | −2.40 |

**Costs.** With the concentration cost sensitivity (up to 10 bp/month), every rule's gain turns
negative. R-pub (−0.014, z −0.81) and R-pub32JS (−0.021, z −1.33) are not significantly worse
than 1/N; R-believe, R-JS and the top decile are. **After costs no rule beats 1/N.**

**Publication or calendar time? (added after the referee; not pre-registered)**

| Check | Result |
|---|---|
| Share of post-publication predictor-months in 2005 or later | 85% |
| d\* in the window after the sample, before publication | 0.40 [0.00, 0.85] (post-publication: 0.75) |
| Same calendar month: haircut value [u(0.6) − u(0)] for published minus not-yet-published predictors (516 months) | −0.028%/month, Newey–West t = −1.03 |
| d\* for the 13 predictors published 2014 or later | 0.25 |

The haircut the data reward rises from before to after publication (0.40 → 0.75). In the same
calendar month, though, published predictors do not reward it more than unpublished ones; the
point estimate goes the other way. The shift is therefore consistent with a common decline over
calendar time (Chen–Welch 2026) as much as with a publication effect. **This design does not
identify publication as the cause.**

**Before vs after (Figure 4).**
- The best pooled level is 0.4 of N in the papers' own samples, 0.6 after the samples but before
  publication, and 0.8 after publication.
- The theory predicted 0.31 acting on the unhaircut in-sample estimate and 0.67 after the
  haircut. The size of the shift (about ×2 in effective N) matches, but half of it happens
  before publication.
- The rule's gain before publication was +0.086%/month, three times its gain after.

**By evidence (Figure 3):**

| Evidence tercile | Median t | Predicted N_eff/K after publication | Best level |
|---|---|---|---|
| Weak | 0.7 | 0.95 | 1.0 |
| Medium | 2.0 | 0.74 | 0.9 |
| Strong | 3.7 | 0.51 | 0.7 |

In every tercile the best level is 0.05–0.2 *more* diversified than predicted. That is
paper 3's over-concentration again, much smaller now that the rule prices the full covariance.

## 4. Results: across strategies (US; `us/summary.json`, `us/across_monthly.csv`)

| Test | Result | Verdict |
|---|---|---|
| A1: A-R1 Sharpe > 1/N | 0.253 vs 0.194 monthly; JKM one-sided p = 0.12; LW one-sided p = 0.16; 90% CI of the difference −0.04 to +0.18 | **fail** |
| A1, A-R2 (c = 1) | 0.264; JKM one-sided p = 0.076 | fail |
| A1, published-t score | 0.201; equivalent to 1/N within ±0.03 (TOST) | equivalent |
| A1 net of 10 bp per unit of turnover (both sides net) | 0.250 vs 0.193; JKM one-sided p = 0.12 | unchanged |
| A2 (as registered): best fixed level inside the 90% interval of the mean predicted level | best 0.6 (Sharpe 0.266); predicted mean 0.79 [0.72, 0.86] | **fail** |
| A2, the reversed version run first (deviation D5) | predicted 0.8 inside the best-level interval [0.15, 0.9] | (superseded) |
| A3: IC of past evidence (descriptive) | 0.041, NW t = 5.1; mean knowledge share c = 0.55 | strong signal |
| SPA / PBO | consistent p 0.26 / PBO 0.81 | no robust winner |

**Sub-periods (descriptive):**

| Period | A-R1 Sharpe | 1/N Sharpe | Mean predicted level |
|---|---|---|---|
| 1997–2004 | 0.37 | 0.25 | 0.55 |
| 2005–2025 | 0.21 | 0.18 | 0.88 |

The later average is mostly a switch, not a gradual move. A-R1 held 1/N in all but two months from
2010 to 2018, and then returned to about 0.76 from 2019.

**Reading.**
- Every fixed tilt from 0.9 down to 0.11 beat 1/N on Sharpe (0.23–0.27 vs 0.19), so tilting
  toward evidence across strategies helps.
- The real-time rule went to 1/N too often (37% of months):
  - in 24% of months because the t of the tilt return f was at or below 1, so the James–Stein
    share was zero;
  - in the rest because the Sharpe objective peaked at β = 0.
- The c = 1 variant did better (p = 0.076). This is reported, not re-tested.
- The pre-registered power of 0.63 assumed IC units from a simulation with iid noise. The
  observed IC (0.041) is not on the same scale, so it does not imply higher power than designed.

## 5. What this does and does not show

- **Consistent with the theory:**
  - the size of the post-publication haircut (H-P1, H-P2);
  - the pooled within-strategy amount (W3, VW only);
  - past evidence predicting strategy returns (A3);
  - fixed evidence tilts across strategies beating 1/N.
- **Not shown:**
  - that publication, rather than calendar time, causes the shift (same-month contrast);
  - that the evidence itself adds value within a strategy (+0.7 bp, z 0.67);
  - a per-predictor match between evidence and the best number of bets (W1, W4);
  - a win for the real-time across-strategy rule (A1), or the right across-strategy amount (A2);
  - anything net of costs.
- **One formula at both levels?** The same expression is used at both levels. It gets the pooled
  amount right within strategies (W3) but not across them (A2), and wins significantly at
  neither. Pre-registered classification: **"amount right only within strategies"**.

## 6. Geographic holdout (run once on the final code; `holdout_<market>/summary.json`)

*JKP Global Factor Data, capped value weights.*
- **Within a strategy:** each factor's three tercile portfolios (K = 3). The most concentrated
  grid point is 0.36 of N, the top tercile alone.
- **Across strategies:** JKP long-short factors as sleeves.
- **Publication dates** are the US papers' (JKP `cite`). In-sample windows are JKP's.
- **Run history.** A first run used the code from before the referee fixes. Its numbers were not
  read; the holdout was re-run once on the corrected code (deviation D5).

| Test | World ex-US (primary) | Developed | Emerging | India |
|---|---|---|---|---|
| Factors (within) | 129 | 129 | 99 | 55 |
| **W1** direction: Spearman, one-sided p | **−0.39, 0.0001** | **−0.27, 0.001** | **−0.32, 0.0005** | −0.16, 0.11 |
| **W2** R-pub vs 1/N, %/month (z) | **+0.047 (4.16)** | **+0.043 (3.56)** | **+0.065 (3.81)** | +0.058 (1.53) |
| — evidence part, d = 0.6 vs d = 1 (z) | **+0.014 (4.02)** | **+0.010 (3.12)** | **+0.019 (3.56)** | +0.011 (2.51) |
| R-believe vs 1/N (z) | +0.055 (4.98) | +0.050 (4.35) | +0.069 (4.06) | +0.066 (1.69) |
| **W3** best pooled level [90%]; predicted | 0.36 [0.36, 0.40]; 0.6 — fail | 0.36 [0.36, 0.45]; 0.6 — fail | 0.36 [0.36, 0.40]; 0.5 — fail | 0.36 [0.36, 0.70]; 0.7 — pass |
| **H-P** d\* [90%] | **0.00 [0.00, 0.00]** | 0.00 [0.00, 0.15] | 0.00 [0.00, 0.65] | 0.00 [0.00, 0.95] |
| H-P1 (0.58 inside) / H-P2 (excludes 0) | fail / fail | fail / fail | pass / fail | pass / fail |
| Best level: in-sample → post-publication | 0.7 → 0.36 | 0.7 → 0.36 | 0.36 → 0.36 | 0.45 → 0.36 |
| Predicted median, unhaircut → haircut | 0.36 → 0.58 | 0.39 → 0.61 | 0.33 → 0.51 | 0.57 → 0.71 |
| **A1** A-R1 vs 1/N Sharpe (JKM one-sided p) | **0.482 vs 0.380 (0.002)** | **0.422 vs 0.333 (0.006)** | 0.385 vs 0.374 (0.35) | 0.247 vs 0.172 (0.12) |
| **A2** best fixed level; predicted [90%] | 0.2; 0.52 [0.41, 0.62] — fail | 0.4; 0.61 [0.51, 0.70] — fail | 0.8; 0.74 [0.67, 0.81] — pass | 0.9; 0.73 [0.62, 0.83] — fail |
| A3 IC of past evidence (NW t) | 0.091 (6.3) | 0.070 (4.4) | 0.083 (7.6) | 0.043 (3.4) |
| Across months / sleeves | 299 (2001–2025) / 35→142 | 299 / 35→142 | 264 (2004–) / 42→142 | 257 (2004–) / 25→142 |

**Reading.**
1. **Outside the US there is no post-publication haircut to reward.** In every market the best
   haircut is 0. Acting on the in-sample estimate as it stands (R-believe) beats 1/N by more than
   the haircut rule does. The pre-registered publication tests therefore fail abroad, and
   PREREGISTRATION_2 §5 said in advance how to read that. It is what Jacobs & Müller (2020) found
   for returns: US publication does not reduce anomaly returns elsewhere. Together with the US
   same-month contrast (§3), it points to the US shift being a US, post-2005 phenomenon. It does
   not point to a universal publication effect on the information in a signal.
2. **Where the signals kept their information, the rest of the rule works.**
   - In world ex-US, developed and emerging markets, stronger in-sample evidence goes with a more
     concentrated post-publication optimum, factor by factor (W1). That is the test that failed in
     the US.
   - The evidence part of the gain is significant (z 3.1–4.0).
   - Across strategies, the evidence-tilted fund beats 1/N in world ex-US and developed markets
     (p = 0.002 and 0.006).
3. **The amount is wrong abroad, in the opposite direction from the US.** The data want the most
   concentrated point of the three-tercile dial (a corner solution). The theory's *unhaircut*
   prediction (0.33–0.39) is close to it; the haircut prediction is too diversified. On a
   three-asset dial, "the corner" is a weak test of amount.
4. **India**, the replication market, has the direction and value with the right signs but is
   short (55 factors, data from about 2000) and significant only for the evidence part (z 2.5).

## 7. Limitations

1. **Gross returns.** Chen–Zimmermann portfolios are before trading costs. The cost
   sensitivity is a stylised concentration charge, not measured costs.
2. **Deciles are not stocks.** Ten value-weighted deciles are a coarse stand-in for a stock-level
   dial; the CRSP test (`WRDS_PULL_SPEC.md`) is the real one.
3. **The linear model.** Most anomaly payoffs sit in the extreme deciles. The rule assumes
   expected return is linear in the normal score, which understates the top decile and
   overstates the middle.
4. **Overlapping calendars.** 85% of post-publication months are 2005 or later. The
   same-month contrast (§3) does not attribute the shift to publication. A staggered design with
   month fixed effects on more recent publications, or the non-US holdout, is needed.
5. **Vintage.** The data release is October 2026 (built from CRSP CIZ), not the October 2025
   release named in the brief (`DATA.md`).

## 8. Reproduce

```bash
~/.venvs/strategyhub/bin/python scripts/ep2_download.py
~/.venvs/strategyhub/bin/python scripts/ep2_calibrate.py
~/.venvs/strategyhub/bin/python scripts/ep2_power.py
~/.venvs/strategyhub/bin/python scripts/ep2_run.py
~/.venvs/strategyhub/bin/python scripts/ep2_run.py --weight OP --skip-across
~/.venvs/strategyhub/bin/python scripts/ep2_figures.py
```

The stock-level version is ready for the CRSP files: `scripts/ep2_stocklevel.py --crsp
data_raw/wrds`. It was tested on real data (`--french`: Fama–French 100 size × book-to-market
portfolios standing in for stocks; `results/entropy_portfolio_2/stocklevel_french/`) and on
synthetic files in the exact WRDS CIZ layout (`--selftest`). On the French portfolios the engine
reproduces the expected pattern: momentum and book-to-market carry evidence (in-sample t 3.9 and
3.4) and earn concentration; size (t 1.4) stays at equal weight. These are portfolios of
portfolios, so they test the code, not the hypothesis.

The scripts run in that order. `ep2_run.py` records the commit it ran from in `us/summary.json`.

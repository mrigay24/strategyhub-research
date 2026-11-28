# How many bets should you make? One evidence-matched rule, two levels, and publication as a shock

*Paper 3, stage 2. Working note, 28 Nov 2026. Pre-registered in `PREREGISTRATION_2.md`
(committed before any result). Theory: `THEORY.md` §10–§14. Code: `scripts/ep2_*.py`.
Numbers: `results/entropy_portfolio_2/`. This version reports the **US** run. The geographic
holdout and India are added in §6 when run.*

## 1. The answer in plain language

Every quant makes the same choice twice: how many stocks to hold inside a strategy, and how
many strategies to hold inside a fund. Paper 3 proposed one rule for that choice: act on as much
of a signal as your evidence supports, and keep the rest of the portfolio spread out (the
maximum-entropy, equal-weight end). Stage 2 tests the rule on 169 published US stock-return
predictors (Chen–Zimmermann's open-source data, to December 2025). Each academic paper's
publication date is used as a dated outside shock to how much the signal is worth.

**What held:**
- **Publication makes you de-concentrate, by about the predicted amount.**
  - If you believe the papers, the theory says hold about 3 of 10 deciles' worth of
    effective bets.
  - After publication, using McLean & Pontiff's (2016) 58% decay as an ex-ante input, it says
    about 7 of 10.
  - In the data, the best level moved from 4 (the papers' own samples) to 6 (after the sample,
    before publication) to 8 (after publication).
  - The haircut the post-publication data reward most is **0.75 (90% interval 0.40–1.00)**.
    McLean–Pontiff's 0.58 is inside that interval and 0 is outside it, as pre-registered.
    The same holds with the papers' own portfolio weighting (0.75, interval 0.50–0.85).
- **Acting on the haircut evidence beats equal weight after publication; believing the paper
  does not.** The publication-adjusted rule earns +2.7 bp a month in certainty-equivalent
  terms over 1/N (z = 1.63, one-sided p = 0.052: a narrow miss of the pre-registered 5% test).
  Its Sharpe ratio is significantly higher (Ledoit–Wolf p = 0.001). The rule that takes the
  paper at its word earns exactly nothing (−0.1 bp).
- **The pooled amount is right.** After publication the best pooled level is 0.8 of N (90%
  interval 0.7–0.9). The theory's median prediction, 0.67 (grid point 0.7), is inside.

**What failed:**
- **The direction, predictor by predictor (W1).** Strong-evidence predictors do *not* reliably
  have more concentrated post-publication optima: the Spearman correlation is +0.01. Pooled by
  evidence tercile the direction is there (best levels 1.0, 0.9 and 0.7 for weak, medium and
  strong evidence), but the per-predictor optimum is too noisy to show it.
- **Per-predictor predictions do not beat naive ones (W4).** The rule's mean absolute log error
  (0.71) is no better than "always 1/N" (0.65) or "one constant level" (0.63). It is much better
  than believing the paper (1.00).
- **Across strategies (A1), the rule does not beat 1/N significantly.**
  - Sharpe 0.25 vs 0.19 a month (0.88 vs 0.67 annualised), one-sided JKM p = 0.12.
  - Past evidence does predict which strategies do better: the monthly cross-sectional IC is
    0.041, Newey–West t = 5.1, twice the pre-registered central value.
  - But the rule's James–Stein shrink kept it at 1/N in 37% of months.

**One sentence:** a published anomaly is worth about a quarter of what its paper says, and
an investor who sizes their bets to that evidence ends up holding about twice as many as one
who believes the paper. The data agree with that amount, though not yet predictor by
predictor.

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
| W2: R-pub beats 1/N after publication (CEQ) | +0.027%/month, z = 1.63, p = 0.052; 90% CI −0.007 to +0.064 | **narrow fail** at 5% |
| W2 Sharpe (predictor-averaged series) | 0.157 vs 0.146 monthly; LW p = 0.001 | pass (secondary) |
| W2, OP weighting (secondary) | +0.039%/month, z = 1.88 | pass |
| W1: Spearman(ex-ante t, ex-post optimal level) < 0 | +0.012, p = 0.56 | **fail** |
| W3: predicted pooled level inside the 90% interval | best 0.8 [0.7, 0.9]; predicted 0.67 → 0.7 | **pass** (at the edge) |
| W3, OP weighting | best 0.8 [0.6, 0.9]; predicted 0.46 → 0.5 | fail |
| W4: per-predictor log error vs naive (descriptive) | R-pub 0.71; 1/N 0.65; constant 0.63; believe 1.00 | fails vs naive |
| H-P1: 0.58 inside the d\* interval | d\* = 0.75 [0.40, 1.00] (OP: 0.75 [0.50, 0.85]) | **pass** |
| H-P2: d\* interval excludes 0 | yes (both weightings) | **pass** |
| H-P3 (descriptive): G(0.60) − G(0) | +0.028%/month, z = 1.72 | — |
| SPA, rules vs 1/N | consistent p = 0.014 | some rule beats 1/N |
| PBO over levels and rules | 0.49 | the in-sample-best variant is a coin flip out of sample |

**Other rule variants after publication (CEQ gain over 1/N, %/month):**

| Rule | Gain | z |
|---|---|---|
| R-pub | +0.027 | 1.63 |
| R-pub32JS | +0.020 | 1.30 |
| R-JS | +0.003 | 0.18 |
| R-believe | −0.001 | −0.03 |
| Top decile | −0.107 | −2.40 |

**Costs.** With the concentration cost sensitivity (up to 10 bp/month), every rule's gain turns
negative. R-pub is −0.014 (not significant); the others are significantly negative. **The
publication-adjusted rule is the only one that does not lose to 1/N after costs.**

**Before vs after (Figure 4).** The best pooled level is 0.4 of N in the papers' own samples,
0.6 after the samples but before publication, and 0.8 after publication. The theory predicted
0.31 believing the paper and 0.67 after publication. The direction and size of the shift (about
×2 in effective N) match. The rule's gain before publication was +0.086%/month, three times its
gain after.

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
| A1: A-R1 Sharpe > 1/N | 0.254 vs 0.195 monthly; JKM one-sided p = 0.12; LW p (two-sided) = 0.32; 90% CI of the difference −0.04 to +0.18 | **fail** |
| A1, A-R2 (c = 1) | 0.264; JKM one-sided p = 0.076 | fail |
| A1, published-t score | 0.201; equivalent to 1/N within ±0.03 (TOST) | equivalent |
| A1 net of 10 bp per unit of turnover | 0.250 vs 0.193 | unchanged |
| A2: predicted level inside the best-level interval | best fixed level 0.6 (Sharpe 0.266) [0.195, 0.9]; predicted mean 0.79 | pass (interval wide) |
| A3: IC of past evidence (descriptive) | 0.041, NW t = 5.1; mean knowledge share c = 0.55 | strong signal |
| SPA / PBO | consistent p 0.26 / PBO 0.81 | no robust winner |

**Sub-periods (descriptive):**

| Period | A-R1 Sharpe | 1/N Sharpe | Mean predicted level |
|---|---|---|---|
| 1997–2004 | 0.37 | 0.25 | 0.55 |
| 2005–2025 | 0.21 | 0.18 | 0.88 |

The fund-level rule de-concentrated on its own as the strategy set got older and weaker,
consistent with the publication story at the second level.

**Reading.** Every fixed tilt from 0.9 down to 0.11 beat 1/N on Sharpe (0.23–0.27 vs 0.19), so
evidence-tilting across strategies helps. But the real-time rule shrank too hard: with an IC
t-statistic of about 1.9, the knowledge share 1 − 1/t² averaged 0.55, and it sat at 1/N in 37%
of months. That is the same lesson as paper 3's simulation: on the concave dial, James–Stein
shrinkage over-shrinks. The c = 1 variant did better (p = 0.076). This is reported, not
re-tested.

## 5. What this does and does not show

- **Consistent with the theory:**
  - the publication shift (direction and amount);
  - the pooled within-strategy amount;
  - the value of haircut evidence over believed evidence;
  - evidence-tilting across strategies paying.
- **Not shown:**
  - a per-predictor match between evidence and the best number of bets (W1, W4);
  - a significant win for the real-time across-strategy rule (A1);
  - anything net of realistic stock-level costs. The Chen–Zimmermann portfolio returns are
    gross, and with a concentration cost the gains vanish.
- **One formula at both levels?** The same expression (THEORY 10.1–10.3) is used at both
  levels and gets the pooled amount roughly right at both (W3, A2). It wins significantly at
  neither in real time, so the pre-registered "works at both levels" verdict is **not met**.

## 6. Holdouts (to be added: Phase 6)

## 7. Limitations

1. **Gross returns.** Chen–Zimmermann portfolios are before trading costs. The cost
   sensitivity is a stylised concentration charge, not measured costs.
2. **Deciles are not stocks.** Ten value-weighted deciles are a coarse stand-in for a stock-level
   dial; the CRSP test (`WRDS_PULL_SPEC.md`) is the real one.
3. **The linear model.** Most anomaly payoffs sit in the extreme deciles. The rule assumes
   expected return is linear in the normal score, which understates the top decile and
   overstates the middle.
4. **Overlapping calendars.** Post-publication windows overlap heavily after 2005, and the
   decline of anomalies after 2005 (Chen–Welch 2026) is partly a calendar effect, not only a
   publication effect. The design cannot separate them; the two-way clustering only gets the
   standard errors right.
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

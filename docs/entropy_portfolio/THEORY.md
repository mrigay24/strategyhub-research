# Theory: how much entropy should an investor give up?

*Paper 3, Phase 2. Written 13 Nov 2026, before any real-data result. Every number in the
tables below comes from `scripts/ep_lib.py` (`kz_scale`, `predicted_neff_ratio_closed`).*

## 0. Plain-language version

An equal-weight portfolio (1/N) spreads money as evenly as possible, so it has the most
**entropy** any portfolio can have: it carries no opinion about which stock is better.
Every time you tilt toward the stocks you think are better, you give up entropy. You end up
with fewer "effective" stocks (effective N = exp(entropy)).

How far should you tilt? Two things decide it:

1. **How good is your signal?** This is measured by its information coefficient (IC), the
   correlation between your score today and next month's returns.
2. **How sure are you that it is that good?** You only have T months of history to judge
   it. The right measure is the IC's **t-statistic**: the average IC divided by its
   standard error.

The algebra of estimation risk (Kan & Zhou 2007; Tu & Zhou 2011) gives a clean answer.
Act on a fraction **c = t²/(1 + t²)** of what the signal says. The remaining fraction,
1/(1 + t²), is your *ignorance*, and that part of the portfolio should stay at 1/N.
**Hold as much entropy as you have ignorance.**

Why does plain Markowitz fail where this works? With sample means, the investor estimates
**N** unknown means from T months. The ignorance term is then N/T, which is enormous for
100 stocks. A signal replaces N unknowns with **one** (how much the signal pays), so the
ignorance term falls to 1/T. That one change turns the 1/N puzzle (DeMiguel, Garlappi &
Uppal 2009) into a rule you can compute.

The theory gives a **number**. With N = 100 stocks, T = 36 months of IC history and a
signal with IC = 0.03, the optimal portfolio holds about 39–45 effective stocks. With
IC = 0, it holds all 100 equally. The data can check that number.

---

## 1. Set-up and notation

- N risky assets with monthly excess returns rₜ ∈ ℝᴺ.
- Weights w with 1′w = 1 (a fully invested risky portfolio, as in DGU's "fund of risky
  assets").
- The equal-weight portfolio is e = 1/N.
- Mean–variance utility: U(w) = E[w′r] − (γ/2) Var(w′r). The certainty-equivalent return
  (CEQ) is the sample analogue.

**Entropy and effective N.**
- For long-only w, H(w) = −Σ wᵢ ln wᵢ and N_eff = exp H(w) ∈ [1, N]. The maximum is at
  w = e (Jaynes 1957: maximum entropy = the distribution that assumes the least).
- The Rényi-2 version, N_eff,2 = 1/Σwᵢ², is defined for long-short weights too.
- Since 1′w = 1,

  Σwᵢ² = ‖w − e‖² + 1/N  (because e′(w − e) = (1/N)(1 − 1) = 0).    (1.1)

  So **a bound on Rényi-2 effective N is a bound on the Euclidean distance from 1/N.**
  This is the 2-norm constraint of DeMiguel, Garlappi, Nogales & Uppal (2009).
- For small tilts w = e + a with 1′a = 0, a second-order expansion gives

  H(e + a) = ln N − (N/2)‖a‖² + O(‖a‖³).    (1.2)

  Shannon and Rényi-2 entropy therefore agree near 1/N, and an entropy penalty is
  locally a quadratic (ridge / 2-norm) penalty on the distance from 1/N. **We state this
  plainly: entropy regularisation is not a new kind of shrinkage.** What can be new is the
  rule that says *how much* of it to apply.

## 2. Estimation risk with sample means (the DGU setting)

Assume rₜ ~ iid N(μ, Σ). Write θ² = μ′Σ⁻¹μ for the squared maximum Sharpe ratio. The
investor estimates μ̂ (the sample mean) and Σ̂ (the MLE covariance, divisor T) from T
months. Two facts:
- μ̂ ~ N(μ, Σ/T);
- TΣ̂ ~ Wishart_N(T − 1, Σ), independent of μ̂.

**Step 1, Wishart moments.** For W ~ W_N(n, Σ):
- E[W⁻¹] = Σ⁻¹/(n − N − 1);
- E[W⁻¹ΣW⁻¹] = (n − 1)Σ⁻¹ / ((n − N)(n − N − 1)(n − N − 3)).

Put n = T − 1. Then:
- E[Σ̂⁻¹] = k Σ⁻¹ with k = T/(T − N − 2);
- E[Σ̂⁻¹ΣΣ̂⁻¹] = h Σ⁻¹ with h = T²(T − 2)/((T − N − 1)(T − N − 2)(T − N − 4)).

**Step 2, utility of a scaled plug-in rule.** Let ŵ = (1/γ)Σ̂⁻¹μ̂ and consider cŵ. By
independence and E[μ̂μ̂′] = μμ′ + Σ/T:

  E[U(cŵ)] = (c/γ)·k θ² − (c²/2γ)·h (θ² + N/T).    (2.1)

**Step 3, optimise over c.**

  c\* = (k/h)·θ²/(θ² + N/T) = [(T−N−1)(T−N−4)/(T(T−2))] · θ²/(θ² + N/T).    (2.2)

This is Kan & Zhou's (2007) optimal scaling. Read it as **(finite-sample factor) ×
(signal share)**. The estimated mean vector's squared length splits into a true part θ²
and a noise part N/T, since E[μ̂′Σ⁻¹μ̂] = θ² + N/T. The investor should act on the true
share only.

**Step 4, mixing with 1/N (Tu & Zhou 2011).** For w(δ) = (1 − δ)e + δŵ:
- with the unbiased covariance (divisor T − N − 2), E[ŵ] = w\* = Σ⁻¹μ/γ;
- the δ that maximises E[U] is

  δ\* = π₁/(π₁ + π₂),  π₁ = (e − w\*)′Σ(e − w\*),  π₂ = E[(ŵ − w\*)′Σ(ŵ − w\*)].    (2.3)

  In words, δ\* is **bias² / (bias² + variance)**: how far 1/N is from the truth,
  against how noisy the estimate is.
- Expanding π₂ with Step 1 gives π₂ = [(c₁ − 1)θ² + c₁N/T]/γ², with
  c₁ = (T−2)(T−N−2)/((T−N−1)(T−N−4)). This is TZ's formula.
  (We derived it independently here because the TZ text we could read was garbled.)

**What this says for stocks.** The ignorance term is N/T. The table shows c\* for a
monthly Sharpe ratio θ = 0.2:

| N | T (months) | c\* |
|---|---|---|
| 11 | 120 | 0.243 |
| 24 | 120 | 0.103 |
| 100 | 120 | 0.001 |

With 100 stocks, the right amount of the plug-in Markowitz portfolio to hold is almost
zero, so the investor should stay at 1/N or minimum variance. **This is the prediction
behind H1.**

## 3. A signal turns N unknowns into one

Now the investor has a cross-sectional score zᵢₜ, converted to normal scores, so it has
mean 0 and variance 1 across stocks every month. Its information is described by the
monthly rank IC:
- ρₜ = corr(zₜ, rₜ₊₁) across stocks;
- mean ρ̄ and time-series variance σ²_IC.

Under Grinold's (1989) model the forecast is αᵢ = ρ̄·D·zᵢ, where D is the cross-sectional
standard deviation of returns.

**The unit tilt.** Moving weight (1/N)·zᵢ onto each stock earns

  fₜ₊₁ = (1/N) Σᵢ zᵢₜ rᵢ,ₜ₊₁ = ρₜ·Dₜ₊₁    (3.1)

(the cross-sectional covariance of score and return). Every signal portfolio near 1/N is
e + β·(z/N), whose return is R_e + β·f. **The only unknown the investor must estimate is
E[f] = ρ̄D, one number.** This is the Kan–Zhou problem with K = 1 "asset", the unit tilt
f, whose Sharpe ratio is θ_s = ρ̄/σ_IC. Equation (2.2) with N → 1 gives

  c\* = [(T−5)/T] · θ_s²/(θ_s² + 1/T) = [(T−5)/T] · t²/(1 + t²),  t = ρ̄√T/σ_IC.    (3.2)

**The knowledge share is t²/(1+t²), where t is the population t-statistic of the mean
IC. The ignorance share is 1/(1+t²).**

**Link to the fundamental law.** σ²_IC splits into two parts:
- true time variation, σ²_ρ;
- sampling noise, about 1/N when residuals are independent.

So θ_s² = ρ̄²/(σ²_ρ + 1/N).
- With σ²_ρ = 0 this is Grinold's IR² = IC²·N (breadth BR = N), and t² = T·N·IC².
- With σ²_ρ > 0 it is Qian & Hua's (2004) IR = mean(IC)/sd(IC), which is always smaller.

We pre-register the Qian–Hua form as primary because it is the Sharpe ratio Kan–Zhou's
algebra needs. The naive Grinold form is a secondary variant.

**Estimated version (what the rule uses in real time).**
- The sample t̂² is biased upward: E[t̂²] ≈ t² + 1.
- So we use the unbiased θ̃² = θ̂² − 1/T, which gives

  ĉ = [(T−5)/T] · max(0, 1 − 1/t̂²).    (3.3)

  This is the positive-part James–Stein factor. **Do not act on a signal whose IC
  t-statistic is below 1.** Above 1, act on 1 − 1/t̂² of it. For T = 36: t̂ = 1.5 gives
  ĉ = 0.48, t̂ = 2 gives 0.65, t̂ = 3 gives 0.77.

## 4. The entropy dial: the maximum-entropy tilt

Which long-only portfolio carries signal exposure m = Σwᵢzᵢ while staying as close to 1/N
(as high-entropy) as possible? By Jaynes (1957), maximising H(w) subject to Σwᵢzᵢ = m and
1′w = 1 gives the Gibbs family

  wᵢ(β) = exp(βzᵢ)/Σⱼ exp(βzⱼ),  β ≥ 0.    (4.1)

Equivalently, wᵢ(β) = argmax_{w ∈ simplex} β·z′w + H(w), the entropy-regularised
long-only problem.
- **Algorithm.** Mirror descent (exponentiated gradient) solves it in one step. The
  general solver `entropy_mv` reproduces the closed form to 1e-16 and passes a KKT check
  (`ep_tests.py`).
- **The dial.** β = 0 is 1/N; β → ∞ puts everything on the top-scored stock. For small β,
  wᵢ ≈ (1 + βzᵢ)/N, which is exactly the linear Grinold tilt of §3.

For normal scores and large N, three closed forms hold, and they are checked numerically
in `ep_tests.py`:
- m(β) = Σwᵢzᵢ = β;
- q(β) := Σwᵢ² − 1/N = (e^{β²} − 1)/N;
- N_eff(β)/N = exp(−β²/2).    (4.2)

The dial's **cost** is the idiosyncratic risk of concentration, D²q(β), which grows like
e^{β²}. Its **benefit** is signal exposure m(β), which grows like β.

## 5. The optimal entropy, and the number it predicts

Use the return model rᵢ,ₜ₊₁ = common + ρₜDzᵢ + εᵢ, with Var(εᵢ) ≈ D² across stocks. The
tilt's active return is R_a(β) = D[ρₜ m(β)] + Σ(wᵢ − 1/N)εᵢ. Its covariance with the 1/N
portfolio is m·cov(R_e, f), because the idiosyncratic part is orthogonal to 1/N.
Expected utility, relative to 1/N, is

  U(β) = m·μ_f − γ·m·σ_ef − (γ/2)[m²·D²σ²_ρ + D²·q(β)],    (5.1)

with μ_f = E[f] = ρ̄D and σ_ef = cov(R_e, f). Under estimation risk, μ_f is replaced by the
shrunk ĉ·μ̂_f (§3). The covariance terms are not shrunk: covariances are estimated far
more precisely than means (Chopra & Ziemba 1993).

**Prediction.** β\* = argmax U(β) and **N_eff\* = exp H(w(β\*))**. In real time, each
month uses the actual score vector z (`ep_lib.theory_beta`). Note that γ·σ_ef < 0, as for
a low-volatility tilt that lowers market risk, makes tilting worthwhile even with no
return information. That is minimum variance entering through covariances, not through
the IC.

**Closed form** (σ_ef = 0, normal scores, large N). From the first-order condition of
(5.1) with m = β:

  c·ρ̄ = γD·β·[σ²_ρ + e^{β²}/N],  N_eff\*/N = exp(−β\*²/2).    (5.2)

**Numbers** for N = 100, T = 36 and γD = 0.25 (γ = 2.5, the Black–Litterman standard;
D = 10% a month):

| IC (ρ̄) | Grinold (σ²_ρ = 0): c | β\* | **N_eff\*/N** | Qian–Hua (σ²_ρ = 0.01): c | β\* | **N_eff\*/N** |
|---|---|---|---|---|---|---|
| 0.00 | 0 | 0 | **1.00** | 0 | 0 | **1.00** |
| 0.01 | 0.265 | 0.67 | **0.80** | 0.153 | 0.29 | **0.96** |
| 0.02 | 0.590 | 1.18 | **0.50** | 0.419 | 0.96 | **0.63** |
| 0.03 | 0.764 | 1.38 | **0.39** | 0.618 | 1.26 | **0.45** |
| 0.05 | 0.900 | 1.56 | **0.30** | 0.818 | 1.51 | **0.32** |
| 0.08 | 0.958 | 1.70 | **0.24** | 0.920 | 1.68 | **0.25** |

(These c values use the population t of §3 without the (T−5)/T factor. The real-time rule
uses (3.3).)

**The thesis made exact.** Two properties follow from (5.2):
- β\* is increasing in c (the left side rises with c, the right side rises with β);
- for small β, β\* ≈ c·β°, where β° is the full-information tilt.

So the portfolio sits a fraction 1 − c = 1/(1+t²) of the way back from the
full-information portfolio toward 1/N. To second order, the entropy given up, ln N − H,
scales with c². "Hold as much entropy as you have ignorance" is a statement about the
**knowledge share c**, and it maps into effective N through (4.2).

## 6. What the theory predicts (the tests)

- **P1, no information means 1/N.** If the ex-ante IC t-statistic is ≤ 1, then N_eff\* = N.
  This applies to the "none" signal (a rolling historical mean) whenever its IC is
  noise.
- **P2, direction.** N_eff\* falls as the ex-ante IC (or its t) rises.
- **P3, amount.** The out-of-sample-optimal effective N on the dial is close to the
  predicted N_eff\*. This is tested against a block-bootstrap interval for the empirical
  optimum.
- **P4, calibration.** The theory says E[fₜ₊₁ | info] = ĉₜ·μ̂_f,t. Regress the realised
  unit-tilt return on the shrunk forecast (Mincer–Zarnowitz). The slope should be 1. An
  unshrunk forecast should give a slope near the average ĉ, i.e. below 1, because the raw
  plug-in is over-confident.
- **P5, the 1/N puzzle.** For N = 100 stocks, plug-in mean–variance from sample means
  should lose to 1/N out of sample, since c\* ≈ 0 by (2.2).

## 7. Assumptions, and where they could fail

1. **A stable IC over the 36-month window.** Momentum crashes break this. The
   σ²_ρ term absorbs part of it, but not regime shifts.
2. **Independent residuals.** Sector clustering raises the true cost of concentration
   above D²q(β). If so, the empirical optimum will sit at a *higher* N_eff than predicted.
   That is a known direction of failure, which we state in advance.
3. **The nonlinear map.** The shrinkage c is derived for a linear tilt and applied through
   the Gibbs map. This is exact for small β and an approximation otherwise. The simulation
   (Phase 4) measures the error.
4. **Utility vs Sharpe.** The theory optimises CEQ at γ = 2.5. A Sharpe-maximising
   investor behaves like γ = μ_e/σ_e², the Black–Litterman implied risk aversion of the
   1/N holder (about 2–3 for equity). CEQ is the primary criterion; the Sharpe ratio is
   reported alongside.
5. **Costs.** The theory ignores trading costs. Turnover rises as N_eff falls, so net of
   costs the optimum should sit at a slightly higher N_eff than predicted.

## References

See `LITERATURE.md` (Kan & Zhou 2007; Tu & Zhou 2011; DeMiguel, Garlappi & Uppal 2009;
DeMiguel, Garlappi, Nogales & Uppal 2009; Grinold 1989; Qian & Hua 2004; Jaynes 1957;
Chopra & Ziemba 1993; Jagannathan & Ma 2003).

## 8. What the simulation found (added 13 Nov 2026, before any real data)

The known-truth simulation (`results/entropy_portfolio/simulation.md`) checked two parts of
this theory separately.

1. **The structural part holds.** With the IC known, the predicted optimal effective N
   (Gibbs dial, idiosyncratic concentration cost D²q(β), signal-factor risk) is within
   one grid step of the true optimum for IC ≥ 0.02, with normal or fat-tailed returns.
2. **The linear Kan–Zhou shrinkage over-shrinks on the Gibbs dial.**
   - Acting on the full estimate (c = 1 whenever the mean IC > 0) beat the shrunk rule
     (c = t²/(1+t²)) at every IC > 0. Shrinkage helped only at IC = 0.
   - Reason: (3.2) assumes the portfolio is linear in the estimate. The dial is concave
     (cost ∝ e^{β²}), so it already damps estimation noise.
   - So "hold as much entropy as you have ignorance" holds, in this model, at the
     *threshold*: with no information, hold 1/N. It does not hold as a proportional rule.
3. **Consequences for the tests:**
   - **P3** (the amount) compares the ex-post optimum of the dial with the
     **full-information** prediction (c = 1, full-sample IC). An ex-post best fixed level is
     a full-information object.
   - **P4** (information matching) becomes a contest between real-time rules: the
     theory's κ = 1, the no-shrinkage plug-in and nested cross-validation. Data decide
     which is best.
   - **The theory is not changed after seeing real data.** These are the predictions as
     they stand when the pre-registration is committed.

## 9. Assumptions the referee asked us to state (added 14 Nov 2026)

6. **"N unknowns become one" is an assumption, not a theorem.** It holds if expected
   returns are proportional to the score (μ ∝ z). This is the same reduction as Grinold's
   α = IC·σ·z and Brandt, Santa-Clara & Valkanov's (2009) parametric portfolio policies.
   - The real-time rule also estimates σ²_ρ, σ_ef and D̄ from the same 36 months, and
     shrinks only the mean μ_f.
   - Chopra–Ziemba's ranking (means matter about 10× more than variances) does not
     justify leaving a 36-month *factor covariance* σ_ef unshrunk. In the 2021–2025
     holdout, that unshrunk term is what lost money.
7. **Riskless asset vs fully invested.**
   - Kan–Zhou's c\* and Tu–Zhou's δ\* are derived with a riskless asset.
   - Our baselines and the dial are fully invested (relative weights). That setting is the
     one in Kan, Wang & Zhou (2016), so c\* ≈ 0 for 100 stocks is a guide to the plug-in
     baseline's behaviour, not an exact prediction for it.
8. **Equation (5.1)** assumes homoskedastic, uncorrelated residuals and a linear E[r | z].
   For a low-volatility score, homoskedasticity fails by construction: low-score stocks
   are the volatile ones.
9. **What the slogan really says.**
   - For small tilts the entropy *given up* scales with c², not with the ignorance share
     1 − c.
   - "Hold as much entropy as you have ignorance" is therefore exact only for the
     *position*: the portfolio sits a fraction 1 − c of the way back to 1/N. In entropy
     units it is a monotone relationship, not a proportional one.
10. **Pearson vs Spearman.** Equation (3.1) is a Pearson covariance. The rule measures
    information with a Spearman (rank) IC, as the brief asked. With normal scores the two
    are close but not identical.

---

# Stage 2: one rule, two levels, and publication as a shock (added 28 Nov 2026)

*Sections 0–9 above are frozen (paper 3). Everything below was written before any
out-of-sample or post-publication return of stage 2 was read. The numbers come from
`scripts/ep2_calibrate.py`, which reads only each predictor's original-paper sample, and from
`scripts/ep2_power.py` (simulation). The one post hoc check (§13) uses paper 3's frozen saved
returns and is labelled.*

## 10. The rule in one formula

Take K assets with excess returns r, a score z with mean 0 and variance 1 across the assets, and
the maximum-entropy dial w(β) ∝ exp(βz) (§4). The unit tilt is f = z′r/K. Under the linear
model E[r_k] = μ̄ + b·z_k, we have b = E[f] and, **exactly** (not just for small β),

  E[w(β)′r] = μ̄ + b·m(β),  m(β) = w(β)′z.    (10.1)

The investor acts on c·b̂, where c is the knowledge share, and uses the **full** covariance Σ̂
of the K assets instead of paper 3's idiosyncratic approximation D²q(β) (§13 explains why):

- **within a strategy** (fully invested, long-only):

  β\* = argmax_β  c·b̂·m(β) − (γ/2)·w(β)′Σ̂w(β);    (10.2)

- **across strategies** (zero-cost long-short sleeves, free leverage):

  β\* = argmax_β  (μ̄ + c·b̂·m(β)) / √(w(β)′Σ̂w(β)).    (10.3)

(10.3) is (10.2) with leverage chosen optimally: the levered utility is SR²/2γ, so it ranks β by
the Sharpe ratio. The rule holds **N_eff\* = exp H(w(β\*))**. With no information (c·b̂ = 0) it
holds 1/N, unless tilting along z lowers variance (the minimum-variance channel of §5, now
through Σ̂). In the decile calibration that happens for 62% of predictors, but the median
zero-information level is still 0.99 of N.

**The knowledge share.** Paper 3's simulation found that on the concave dial the
James–Stein shrink c = 1 − 1/t² over-shrinks, and that acting on the full estimate wins (§8).
Stage 2 therefore uses c = 1 on the estimate, and puts the ignorance into the estimate itself,
through the **publication haircut** (§12). The James–Stein shrink is kept as a secondary rule.

## 11. The two levels

### 11.1 Within a strategy: the decile dial (a free pilot of the stock-level test)

- **Assets:** a predictor's ten value-weighted decile portfolios (Chen–Zimmermann,
  `PredictorAltPorts_DecilesVW`). Decile 10 is the long side.
- **Score:** z = standardised normal scores of 1…10, so z is fixed over time and each
  dial level is a constant mix of deciles.
- **Range:** N_eff/K runs from 1 (equal weight across deciles, about the equal-weighted
  universe) to 0.104 (almost everything in decile 10).
- **Ex-ante evidence:** the t-statistic of f over the original paper's sample. The decile f is
  almost the decile 10–1 spread.

The decile dial is a coarse version of the stock-level dial (K = 10 instead of about 500).
Each decile already holds about a tenth of the universe, so the effective number of *stocks* is
about N_eff,deciles × N/10. The CRSP version (`WRDS_PULL_SPEC.md`) replaces deciles with
stocks.

**In-sample calibration (169 predictors with ten deciles and at least 60 in-sample months):**

| | 10th pct | 25th | median | 75th | 90th |
|---|---|---|---|---|---|
| t of f, in-sample, VW deciles | 0.14 | 1.21 | **2.02** | 3.01 | 4.26 |
| t in the original paper (hand-collected) | 2.43 | 2.86 | **4.07** | 5.71 | 8.04 |
| predicted N_eff\*/K, believing the paper (c = 1, no haircut) | 0.10 | 0.11 | **0.31** | 0.65 | 1.00 |
| predicted N_eff\*/K after publication (haircut 0.58) | 0.17 | 0.34 | **0.67** | 0.93 | 1.00 |

Two facts here matter.
- **VW deciles carry much less evidence than the papers report.** The median t is 2.0
  against 4.1, with a Spearman correlation of 0.34 between them. The papers often used
  equal weights, extreme quantiles or microcaps. Value weighting is the investable version,
  so it is primary. Chen–Welch (2026) make the same point for non-micro stocks.
- **The direction is built in:** across predictors, Spearman(t, predicted N_eff\*) = −0.56.
  By evidence tercile, the median predicted N_eff\*/K is:

  | Evidence tercile | Median t | Before publication | After publication |
  |---|---|---|---|
  | Low | 0.70 | 0.75 | 0.95 |
  | Mid | 2.02 | 0.42 | 0.74 |
  | High | 3.67 | 0.17 | 0.51 |

### 11.2 Across strategies: predictors as assets

- **Assets at month t:** the long-short (VW decile 10 − 1) returns of every predictor published
  in a calendar year before t's year, with a complete 60-month history. This is the strategy
  set an investor could have known at t.
- **Score z_j,t:** the standardised normal score, across predictors, of each predictor's
  expanding-window t-statistic of its own past returns (all months to t − 1, at least 60). The
  secondary score is the published t-statistic.
- **The IC:** the cross-predictor link between past evidence and next-month return. This is
  cross-sectional factor momentum at the longest horizon (Gupta–Kelly 2019; Ehsani–Linnainmaa
  2022 study the time-series version).
- **Estimates:**
  - b̂ and its t come from f over the trailing 120 months;
  - μ̄ is the trailing 60-month mean of the equal-weight (1/N) sleeve;
  - Σ̂ is Ledoit–Wolf (2004) over the trailing 60 months, needed because K ≈ 100–170 > 60.
- **Rule:** (10.3) with c = c_JS(t̂) (primary, because at this level no publication haircut is
  applied to an already-published set) and c = 1 (secondary).

**One formula.** Both levels use (10.1) for the mean, the full covariance for the risk and the
Gibbs dial for the shape. What differs is only what the assets are and whether leverage is free.

## 12. Publication as a dated shock: the predicted change in N_eff\*

**Input, ex ante.** McLean & Pontiff (2016) find post-publication long-short returns about 58%
below in-sample. Of that, about 26 points is statistical bias (out-of-sample, pre-publication)
and about 32 is the publication effect. An investor who knows this, at the publication date,
scales the in-sample payoff estimate: b_post = (1 − d)·b̂_IS with **d = 0.58**. The 58% already
contains the selection bias, so no James–Stein shrink is added on top (that would count it
twice). The secondary rule uses d = 0.32 plus c_JS on the scaled t.

**Prediction, as a number.** Through (10.2), with each predictor's own in-sample Σ̂:

- the median predictor's optimal effective number of deciles rises from **0.31·K to 0.67·K**
  (about 3.1 to 6.7 deciles);
- the mean log change is **+0.54**, a factor of **1.72**. It is positive for 80% of predictors;
  the other 20% are already at or near 1/N, or are held by the variance channel;
- the predicted shift is largest for the high-evidence tercile (0.17 → 0.51, ×3.0) and smallest
  for the low tercile (0.75 → 0.95).

**The test turns the prediction around.** We do not ask whether N_eff rose (with ten deciles
and noisy optima, it nearly always moves). We ask **which haircut the post-publication data
reward**:

  d\* = argmax_d  (1/J) Σ_j CEQ_j,post( w_j(d) ) − CEQ_j,post(1/N),    (12.1)

where w_j(d) is predictor j's rule weight computed from its in-sample data with haircut d.
- **H-P1 (amount):** McLean–Pontiff's 0.58 lies inside the 90% two-way-clustered bootstrap
  interval for d\*.
- **H-P2 (direction):** the interval excludes 0. An investor who simply believes the paper
  (d = 0) holds too few bets after publication.

d\* is an *implied* de-concentration. It measures, in the investor's own units (how much of the
published payoff to believe), how far toward 1/N publication should move them. A d\* near 1
would say "after publication, ignore the signal and hold 1/N." That is Chen–Welch's reading of
post-2005 non-micro anomalies, and it is a live alternative.

## 13. Paper 3's blind spot: the concentration cost (post hoc check)

Paper 3's prediction priced concentration only through idiosyncratic risk, D²q(β), plus a
signal-risk term. A tilt that loads on sectors, size or volatility pays a factor cost that
grows with concentration and is missing from that formula. §7.2 predicted the direction: the
realised optimum would sit at a *higher* N_eff. It did, in 6 of 6 cases, by +0.28 of N on
average.

**Stage 2 removes the blind spot by construction:** (10.2) prices concentration with the full
covariance of the assets, so every factor loading of the tilt is charged.

**How much does that remove? (post hoc, `scripts/ep2_blindspot.py`, `blindspot_posthoc.json`).**
Using only paper 3's frozen saved returns:
1. We back out the dispersion D that reproduces each frozen prediction (all 6 reproduced).
2. We keep the theory's mean term, replace its variance by each dial level's *realised*
   variance, and re-predict.

| Case | Theory (grid) | Realised optimum | With realised variance |
|---|---|---|---|
| India none | 0.10 | 0.60 | 0.20 |
| India momentum | 0.10 | 0.20 | 0.20 |
| India low vol | 0.05 | 0.10 | 0.05 |
| US none | 0.20 | 0.40 | 0.70 |
| US momentum | 0.30 | 0.80 | 0.80 |
| US low vol | 0.30 | 0.70 | 0.20 |
| **Mean gap (realised − predicted)** | **+0.29** | | **+0.11** |

- At the most concentrated level the realised active variance was **4–14×** what the
  idiosyncratic formula assumed (1.3–1.4× for low volatility).
- Charging the real cost removes about **60% of the mean over-concentration gap** (+0.29 →
  +0.11). The mean absolute gap falls from 0.29 to 0.21.
- The rest is on the *mean* side: the low-volatility tilts earned less than the IC implied.

This is consistent with the referee's suspicion (sector and volatility loadings). It is post
hoc because it uses the evaluation window's covariances; stage 2's rule uses only pre-period
covariances.

## 14. Power, computed before the run (`scripts/ep2_power.py`, `power.json`)

**Calibration.** Paper 3's simulation used σ_ρ = 0.05; the data's IC noise was about 0.2
(REFEREE_RESPONSE §5). Stage 2 does not assume an IC noise at all:
- the within-level simulation draws each predictor's post-publication months from its own
  *measured* in-sample covariance (about 4× paper 3's noise in IC units);
- the actual number of post-publication months is used (median 228, total 40,567
  predictor-months);
- there is a shared market shock (correlation 0.9) and shared spread shocks (correlation 0.2 or
  0.4) across predictors in the same calendar month;
- inference is two-way clustered (month and predictor; Cameron–Gelbach–Miller);
- 200 replications per case.

**Within-strategy level** (truth: linear model with decay d = 0.58):

| Test | Power (spread ρ 0.2 / 0.4) | Status |
|---|---|---|
| W1: Spearman(ex-ante t, ex-post optimal level) < 0, p < 0.05 | 0.75 / 0.79 | **confirmatory** |
| W2: rule (d = 0.58) beats 1/N post-publication, CEQ, one-sided 5% | 0.94 / 0.87 | **confirmatory** |
| H-P2: d\* interval excludes 0 | d\* ≥ 0.25–0.35 in 95% of draws, ≤ 0.30 in 95% of draws under no decay → about 0.9 | **confirmatory** |
| H-P1: 0.58 inside the d\* interval | d\* has mean 0.55–0.57 with a 90% range of 0.25–0.80 under the truth | **confirmatory** (coverage, not power) |
| Pooled optimal level, post-publication | 0.70 [0.50, 0.90] under the truth; 0.30 [0.20, 0.50] with no decay | **confirmatory** (amount) |
| G(0.58) − G(0) > 0 as a point test | 0.42 / 0.27 | **descriptive** (power < 0.5) |

**Across-strategy level** (synthetic panel: K = 120 sleeves, 396 evaluation months,
calibrated to the in-sample long-short moments; A-R1 vs 1/N, one-sided JKM at 5%; 40 replications):

| True IC of past evidence | 0 | 0.01 | 0.02 | 0.03 | 0.05 |
|---|---|---|---|---|---|
| Power | 0.05 (size) | 0.15 | 0.63 | 0.95 | 1.00 |

**Which IC to expect.** If past evidence knew each predictor's true post-publication mean
exactly, the IC would be about 0.067. That is the in-sample dispersion of true long-short means
(net of sampling noise) × 0.42, divided by the long-short volatility. McLean–Pontiff report that
decay is larger for predictors with stronger in-sample results, and Chen–Welch find
post-2005 anomalies nearly flat. So we take one third of that, **IC = 0.02**, as the ex-ante
central value: power 0.63, so A1 is confirmatory. **If the true IC is 0.01, power is 0.15, and a
null on A1 says little.** That caveat is part of the pre-registration.

**US time holdout.** We do not add one. The publication test lives on post-publication months.
Removing, say, 2016–2025 would remove 49% of them (all of them for the 5 predictors published
in 2015–2016), and the simulation shows the within tests are only moderately powered as it is. The
holdout is geographic (JKP non-US markets, India separately), as the brief prefers.

**Correction to §12 (28 Nov 2026, after the referee report).** "A d\* near 1 would say: after
publication, ignore the signal and hold 1/N" is wrong as written. At d = 1 the rule's payoff
term is zero, so (10.2) picks the *minimum-variance point of the dial*. That point tilts along the
score whenever the score lines up with lower risk (62% of predictors in the calibration), so it is
not 1/N. In the US data that no-signal point carries most of the rule's gain over 1/N
(NOTE_2 §3).

# Response to the referee report on NOTE_2 (paper 3, stage 2)

*28 Nov 2026. Each point lists what changed and where. The new statistics come from
`scripts/ep2_run.py` (re-run) and are in `results/entropy_portfolio_2/us/summary.json` under
`M1_*`, `M3_*`, `A2`, `A1_cost`, `W2_boot_*`. Deviations D4–D6 are logged in
`PREREGISTRATION_2.md` §9.*

## Major

1. **M1: the no-signal gain. Accepted.**
   - Added d = 1 vs 1/N: +0.020%/month, z 1.29.
   - Added d = 0.6 vs d = 1: +0.007%/month, z 0.67.
   - NOTE §1 and §3, PROPOSAL and MEETING_BRIEF now say that the evidence adds about 0.7 bp.
   - THEORY §12 has a dated correction: d = 1 is the minimum-variance point of the dial, not
     1/N.
   - In the holdout the evidence part is significant (z 3.1–4.0), so this point is US-specific.
2. **M2: A2 reversed. Accepted, fixed (D5).**
   - US A2 now **fails**: best level 0.6, predicted 0.79 [0.72, 0.86].
   - The §7 classification is now "amount right only within strategies".
3. **M3: publication vs calendar time. Accepted.**
   - Four checks added, labelled not pre-registered:
     - 85% of post-publication months are 2005 or later;
     - d\* before publication is 0.40 [0.00, 0.85];
     - in the same calendar month, the published-minus-unpublished haircut value is
       −0.028%/month (NW t −1.03);
     - d\* for the 13 predictors published from 2014 on is 0.25.
   - NOTE §1 now says the shift is not identified as a publication effect.
   - The circularity of the 0.58 input (156 of 169 predictors published by 2013) is stated.
   - The geographic holdout adds that outside the US the best haircut is 0.
4. **M4: the interval includes 1; "the paper" mislabels the base. Accepted.**
   - "The paper" is replaced by "the value-weighted in-sample estimate" throughout NOTE §1 and
     PROPOSAL.
   - The 11% of d\* draws at 1 is reported.
   - The §7 outcome is classified explicitly.
5. **M5: the cost claim. Accepted.** The text now says "after costs no rule beats 1/N; R-pub and
   R-pub32JS are not significantly worse."

## Minor

| # | Point | Response |
|---|---|---|
| 1 | Across power units not comparable | Accepted; NOTE §4 says the observed IC does not imply higher power |
| 2 | "IC t", c = 0 in 24% of months, the 2010–2018 switch | Accepted; NOTE §4 rewritten ("all but two months from 2010 to 2018") |
| 3 | Interpolated grid intervals | Accepted; grid-point quantiles. W3 draw distribution reported (0.9: 42%, 0.8: 38%, 0.7: 13%) |
| 4 | A1_cost benchmark gross | Fixed: net vs net (p unchanged, 0.12). Drift-adjusted turnover not done; stated |
| 5 | SPA, PBO and W2-Sharpe weight months equally | Stated in the W2 Sharpe and SPA rows; not re-clustered |
| 6 | W2 narrow only under CGM | Accepted; the bootstrap share ≤ 0 (10%) is reported |
| 7 | One-sided LW for A1 | Added (0.16) |
| 8 | W4 favours grid benchmarks | Caveat added to the W4 row |
| 9 | OP W3 fail omitted from §1 | Added to §1 |
| 10 | PROPOSAL Fig. 3 wording; "everything pre-registered" | Fixed; deviations are referenced |
| 11 | `avail[ti]` and the 2026 predictor set | Accepted as a mild look-ahead; listed in limitations below |
| 12 | Bootstrap centring | Negligible in differences, as the referee says; noted here |

**Added limitation (minor 11).** Across-strategy eligibility requires a return in the
evaluation month, and the predictor set is the 2026 Chen–Zimmermann release. Both are mild
look-ahead, and they would favour neither 1/N nor the rule in particular.

## Headline numbers that changed (old → new)

| Item | Before the referee | After |
|---|---|---|
| A1 Sharpe, US | 0.254 vs 0.195 | 0.253 vs 0.194 (rounding error corrected) |
| A2, US | pass (interval [0.195, 0.9]) | **fail** (best 0.6; predicted 0.79 [0.72, 0.86]) |
| Value of the evidence, US within | "+2.7 bp over 1/N" | +2.7 bp, of which **+0.7 bp (z 0.67)** uses the signal |
| Costs | "R-pub is the only rule that does not lose" | "no rule beats 1/N; R-pub and R-pub32JS not significantly worse" |
| Publication claim | "publication makes you de-concentrate by about the predicted amount" | "the post-publication haircut matches in size, but publication is not identified against calendar time" |
| Base of the haircut | "worth a quarter of what its paper says" | "a quarter of the value-weighted in-sample estimate" |
| §7 classification | "works at both levels: not met" | "amount right only within strategies" |

# Referee report: NOTE_2 ("How many bets should you make?"), US run

*Anonymous referee, 28 Nov 2026. I checked the note against `PREREGISTRATION_2.md`, `THEORY.md` §10–14,
`scripts/ep2_lib.py`, `ep2_run.py`, `ep2_power.py`, and the json outputs. I also re-ran `run_within` (VW)
with the panels kept, to compute the contrasts below. The script is in my scratchpad, not the repo.*

**Recommendation: major revision.** The engineering is careful. The pigeonhole bootstrap, the CGM
two-way SE, the CEQ contributions, the windows and the across-level timing are implemented
correctly as far as I can verify, and most numbers match the json. But one pre-registered test (A2)
is run the wrong way round, and its verdict flips. The headline "acting on the haircut evidence
beats 1/N" is mostly a signal-free variance effect. And the publication interpretation is not
identified against calendar time. §1 and PROPOSAL_2 say more than the evidence supports.

## Major

**M1. Most of R-pub's gain over 1/N needs no signal (changes a number).**
`ep2_run.py:140` builds `Wd` with `rule_within((1-d)·b̂)`. At d = 1 that is b = 0, so the rule picks
the minimum-variance point on the β ≥ 0 dial (`ep2_lib.py:141–147`). That point is *not* 1/N: it
tilts for 62% of predictors. From `HP.G_by_d_pct`, G(1.0) − G(1/N) = **+0.0205%/month** (my rerun:
z = 1.29). R-pub − G(d = 1) = **+0.0069%/month, z = 0.62** (31% of bootstrap draws ≤ 0). So about
three quarters of the +2.7 bp comes from the variance channel, and the part that uses the evidence
is about 0.7 bp and insignificant. The LW Sharpe "pass" is likely the same channel.
*Fix:* add "d = 1 (no signal)" to the variant table. Report G(0.58) − G(1) as the value of the
evidence. Rewrite NOTE:28–32, PROPOSAL:57–59 and THEORY:464–467, which says d\* near 1 means "hold 1/N".
It does not; it means "hold the minimum-variance dial point".

**M2. A2 is implemented in reverse of the pre-registration, and it fails as written (changes a
verdict).** PREREGISTRATION_2:48–49 says the ex-post best fixed level must lie inside the
block-bootstrap interval *around the mean predicted A-R1 level*. `ep2_run.py:361–377` instead
bootstraps the ex-post best level, then checks whether the predicted level (0.8) lies inside it.
Done as registered (12-month blocks, same seed, `across_monthly.csv`), the interval for the mean
ne_R1 is **[0.72, 0.86]**, and the best fixed level, 0.6, is outside. **A2 fails.** Then
"gets the amount right at both levels" (NOTE:167–169; table at NOTE:134) is not met either. The
§7 outcome is "amount right only within strategies".
*Fix:* recode A2, or log a deviation, and report both versions. Correct NOTE §4, §5 and PROPOSAL.

**M3. "Publication" is not separated from calendar time, from out-of-sample bias, or from the
source of the 0.58 (wording, and new numbers needed).**
- 85.5% of post-publication predictor-months fall in 2005 or later, against 43% of pre-publication
  out-of-sample months (my rerun).
- Half the pooled shift (0.4 → 0.6) happens *before* publication.
- 156 of the 169 predictors were published by 2013, so they overlap McLean–Pontiff's sample. The
  0.58 is therefore not ex-ante for most post-publication months, and H-P1 is partly circular.

NOTE:18 ("Publication makes you de-concentrate") and PROPOSAL:42 ("using only information
available at publication") overstate this. Limitation 4 (NOTE:182–185) says the design "cannot
separate them", but the panel can.
*Fix:*
- Estimate d\* on the pre-publication window too, and report d\*_post − d\*_pre.
- Add a month-fixed-effect contrast: in the same calendar month, compare predictors that are past
  publication with those that are not.
- Re-run H-P1 on post-2013 months, or on the 13 predictors published from 2014 on.

**M4. The d\* interval does not rule out the pre-named alternative (wording only).** The interval
[0.40, 1.00] includes 1. In the bootstrap, 10.7% of the d\* draws sit at 1.0. W2 failed. That matches
the registered "1/N wins after publication" pattern (PREREGISTRATION_2:170–171), which NOTE never
mentions. "By about the predicted amount" (NOTE:18) and "worth about a quarter of what its paper
says" (NOTE:50) also mislabel the base. The haircut applies to Chen–Zimmermann's VW in-sample b̂
(median t 2.0), not to the paper's number (median t 4.1). R-believe likewise does not "take the
paper at its word" (NOTE:31, PROPOSAL:59).
*Fix:* classify the results against §7 explicitly, and say "in-sample VW estimate" wherever the
text now says "the paper".

**M5. The cost claim is false (changes a number).** NOTE:105–107 says the rules other than R-pub
are "significantly negative" after costs. But `W2_cost.R-pub32JS` = −0.021, z = −1.33, which is not
significant. R-pub itself is −1.4 bp, so it does lose on the point estimate. "The only one that does
not lose" (NOTE:107, PROPOSAL:60–61) is wrong.
*Fix:* "after the cost charge no rule beats 1/N; R-pub and R-pub32JS are not significantly worse."

## Minor

1. **Across power is miscalibrated (wording only).** `ep2_power.py:141–184` gives the rule the
   *true* latent score and iid noise. The simulated monthly IC sd is about 1/√K ≈ 0.10; the
   observed IC sd is 0.147. The observed IC of 0.041 lies above the 0.03 at which the simulation
   claims power 0.95 (mean z 3.5), yet the realised JKM z is 1.20. "Twice the pre-registered central
   value" (NOTE:47) therefore suggests a power the design did not have. Say the IC units are not
   comparable.
2. **NOTE:148–153 (wording only).** The "IC t-statistic of about 1.9" is `mean_t_f`, the t of f, not
   of the IC. James–Stein gives c = 0 in only 24.4% of months. The other 12.6% of the months at 1/N
   come from the Sharpe objective peaking at β = 0. R1 sits at 1/N in *every* month from 2010 to 2018
   and then returns to about 0.7. That is a shrinkage switch, not gradual de-concentration, so
   "consistent with the publication story at the second level" (NOTE:145–146) is too strong.
3. **A2 interval "[0.195, 0.9]" (NOTE:134; `A2.ci90`) (changes a number).** 0.195 is a linearly
   interpolated quantile between grid points, and it looks like the 1/N Sharpe (0.195). Use
   `method="lower"`/`"higher"` here and in W3. For W3, 15% of draws are ≤ 0.7 and 4.5% are at 1/N.
   Report the draw distribution so "at the edge" is clear.
4. **`ep2_run.py:358` (changes a number).** `A1_cost` tests net R1 against *gross* 1/N, so its
   p-values and CI are against the wrong benchmark. Pass the net 1/N series. Turnover (`:330–334`)
   is also not adjusted for drift.
5. **`ep2_run.py:239–244` (changes a number).** SPA, PBO and the W2 Sharpe test use the month
   average across active predictors. That weights 1974 months, which have few predictors, like 2020
   months with about 160, and it ignores predictor clustering. This is inconsistent with
   PREREGISTRATION_2 §4 ("two-way for every within-level pooled statistic") and explains why the SPA
   p (0.014) is far stronger than W2's p (0.052). State this, or cluster.
6. **W2 "narrow miss" (wording only).** The registered CGM z gives p = 0.052. The pigeonhole
   bootstrap SD is 0.0221 against a CGM SE of 0.0169, and 10.4% of draws are ≤ 0. Report both; the
   miss is narrow only under CGM.
7. **A1, LW test (wording only).** The pre-registration specifies a one-sided LW test, but the note
   reports two-sided p = 0.32 (one-sided ≈ 0.16).
8. **W4 (wording only).** The ex-post optimum lives on the 11-point grid, and 1/N is a grid point, so
   the 1/N and constant benchmarks gain mechanically. Add this caveat.
9. **Selective use of the OP secondary (wording only).** §1 cites OP for d\* but omits that OP fails
   W3 (best 0.8 [0.6, 0.9] vs predicted 0.5).
10. **PROPOSAL Fig. 3 text (wording only).** "Sorted by how strong their evidence was in the original
    paper" is wrong: the sort is by the VW in-sample t, which has Spearman 0.34 with the paper's t.
    "Reward concentration (best near 7 of 10)" is mild and has no interval. "Everything here is
    pre-registered" should mention D1–D3 and the A2 issue.
11. **`ep2_run.py:290` (small effect).** Eligibility requires `avail[ti]`, which conditions on the
    predictor having a return in the evaluation month. The predictor universe is also a 2026
    selection. Note both as mild look-ahead.
12. **`ep2_run.py:99` (negligible).** The CEQ variance term is centred on the full-window mean, so
    bootstrap draws do not re-centre. The effect cancels almost exactly in differences; one
    sentence suffices.

**Checked and correct:** the window boundaries (no predictor has SampleEndYear ≥ Year); the f
history excludes the current month; the trailing 120-month f; LW Σ over 60 months; the H-P1/H-P2
logic; the W3 logic; the W1 permutation p; and the NOTE/json matches for W2, W1, W3, W4, HP,
before/after, the terciles, A1, A3 and the sub-periods.

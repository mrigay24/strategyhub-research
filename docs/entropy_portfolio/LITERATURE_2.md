# Paper 3, stage 2: novelty check ("How many bets should you make?")

*Phase 0, 28 Nov 2026. Each item was checked against a catalogue or primary source (publisher
page, RePEc/IDEAS/EconPapers, NBER, the authors' own PDF or arXiv HTML). "Catalogue" means the
bibliographic record was confirmed but the full text was not re-read this session. Paper 3's
own list (`LITERATURE.md`, 28 rows) still applies and is not repeated.*

## 1. The items the brief named

| # | Citation | Status | What it does, and what it does not |
|---|---|---|---|
| 1 | McLean, R. D. & Pontiff, J. (2016). Does academic research destroy stock return predictability? *Journal of Finance* 71(1), 5–32. | Verified (authors' PDF, catalogue) | 97 predictors. Returns are 26% lower out of sample and 58% lower after publication; the publication-informed-trading effect is about 32–35% after netting out statistical bias. After publication, anomaly portfolios **co-move more with other published anomalies** and less with unpublished ones. **No portfolio-construction implication is derived or tested.** We use the decay as an ex-ante input (Phase 2) and the rise in co-movement as a stated cost. |
| 2 | Harvey, C., Liu, Y. & Zhu, H. (2016). … and the cross-section of expected returns. *Review of Financial Studies* 29(1), 5–68. | Catalogue | Multiple-testing hurdle: a new factor needs t > 3.0. A hurdle for *admission*, not a rule for *how much to hold* of an admitted factor. |
| 3 | Kozak, S., Nagel, S. & Santosh, S. (2020). Shrinking the cross-section. *Journal of Financial Economics* 135(2), 271–292. | Verified (EconPapers) | Bayesian SDF with a prior that shrinks low-variance principal components; a few PCs of many characteristics price the cross-section. Shrinkage of SDF *coefficients*, chosen by cross-validation; no mapping from a signal's evidence to an effective number of bets, no publication test. |
| 4 | Feng, G., Giglio, S. & Xiu, D. (2020). Taming the factor zoo: a test of new factors. *Journal of Finance* 75(3), 1327–1370. | Verified (IDEAS) | Double-selection LASSO test of whether a new factor adds pricing information. Selection, not sizing. |
| 5 | DeMiguel, V., Martín-Utrera, A., Nogales, F. & Uppal, R. (2020). A transaction-cost perspective on the multitude of firm characteristics. *Review of Financial Studies* 33(5), 2180–2222. | Verified (EconPapers) | Parametric portfolio over characteristics: with trading costs, about 15 characteristics are jointly significant instead of about 6, because rebalancing trades net across characteristics. A cost argument for holding *more* characteristics; it does not tie the number to evidence or to publication. |
| 6 | Jensen, T. I., Kelly, B. & Pedersen, L. H. (2023). Is there a replication crisis in finance? *Journal of Finance* 78(5), 2465–2518. | Verified (publisher PDF record) | Hierarchical Bayesian model of factor alphas with publication bias and multiple testing; most factors replicate; 153 factors, 93 countries; data at jkpfactors.com. Shrinks *alphas*, not portfolio concentration. Their data are our replication source. |
| 7 | Chen, A. & Zimmermann, T. (2022). Open source cross-sectional asset pricing. *Critical Finance Review* 11(2), 207–264. | Verified (publisher) | Reproduces about 200 predictors; 98% of the clearly significant ones replicate with t > 1.96. Data and `SignalDoc.csv` (publication year, original sample) are our primary source. |
| 8 | Gupta, T. & Kelly, B. (2019). Factor momentum everywhere. *Journal of Portfolio Management* 45(3), 13–36. | Verified (AQR-hosted PDF) | A factor's own past return predicts its next return (time-series factor momentum), across 65 factors. This is the "IC" of the across-strategy level: past evidence predicting future strategy return. |
| 9 | Ehsani, S. & Linnainmaa, J. (2022). Factor momentum and the momentum factor. *Journal of Finance* 77(3), 1877–1919. | Verified (EconPapers) | Factor returns are positively autocorrelated; stock momentum aggregates it. Same use as item 8. |
| 10 | Haddad, V., Kozak, S. & Santosh, S. (2020). Factor timing. *Review of Financial Studies* 33(5), 1980–2018. | Verified (IDEAS). IDEAS lists Van Nieuwerburgh as a fourth author; the NBER WP has three. We cite the journal record. | Times the dominant PCs of anomaly returns with their book-to-market spreads. Timing the *level* of exposure; not the breadth of the portfolio. |

## 2. The closest work we found beyond the list

| # | Citation | Status | Why it is close, and why it is not the same |
|---|---|---|---|
| 11 | Chen, A. & Welch, I. (2026). What useful alphas? arXiv 2607.06502 (draft 24 Aug 2026). | Verified (arXiv HTML read; PDF not machine-readable) | About 200 Chen–Zimmermann anomalies; after 2005, in non-micro stocks, the median return falls to about 7 bp/month (median t ≈ 0.45). An Efron-type shrinkage r × [1 − 1/Var(t)] cuts the best survivor from 66 to about 6 bp. **This is the same James–Stein form as paper 3's ĉ = 1 − 1/t̂², applied across anomalies.** It does not form portfolios across anomalies or map the shrinkage to a number of bets. **It is a strong prior for our publication test:** after publication, the across-strategy rule should move almost all the way to 1/N. |
| 12 | Feng, H., Huang, D., Wang, J. & Zhang, Z. (2026). When and why naïve diversification works: a simple diagnostic strategy. arXiv 2607.11054. | Verified (arXiv abstract and HTML in part) | Equal weights are optimal when the ones vector is an eigenvector of the forecast-error covariance; an adaptive blend of optimal and 1/N weights for combining 13 Goyal–Welch forecasts. A covariance-structure diagnostic, not an evidence-to-breadth rule; not cross-sectional; no publication test. |
| 13 | Lassance, N., Vanderveken, R. & Vrins, F. (2026). Optimal portfolio size under parameter uncertainty. *JFQA* 61(5). | Paper 3 row 25 | The optimal **number of assets** from T and the assets' Sharpe ratios under sample-mean estimation. Our rule replaces the N unknown means with one signal payoff, so the ignorance term is 1/T, not N/T; and we add the publication shock. Closest analytic relative. |
| 14 | Novy-Marx, R. (2016). Testing strategies based on multiple signals. NBER WP 21329. | Verified (NBER PDF) | Critical t-statistics for equal- vs signal-weighted combinations of many signals under data mining. A multiple-testing result on combinations, not a sizing rule. |
| 15 | DeMiguel, V., Martín-Utrera, A. & Uppal, R. (2024+). What alleviates crowding in factor investing? / Can competition increase profits in factor investing? CEPR DP16527; *Management Science* (forthcoming, doi 10.1287/mnsc.2022.02684). | Verified (CEPR/IDEAS); final publication status unconfirmed | Competition in one factor erodes it; trading across *different* factors relieves crowding (capacity +45%). Supports "de-concentrate once a strategy is known", as an equilibrium-cost story. It does not derive the amount from the strategy's evidence. |
| 16 | Falck, A., Rej, A. & Thesmar, D. (2022). When do systematic strategies decay? *Quantitative Finance* (arXiv 2105.01380). | Catalogue (arXiv) | Predicts which strategies decay after publication (crowding, in-sample overfitting). Decay *size*, not portfolio breadth. Useful as a cross-check on which predictors should de-concentrate more. |
| 18 | Jacobs, H. & Müller, S. (2020). Anomalies across the globe: once public, no longer existent? *Journal of Financial Economics* 135(1), 213–230. | Standard citation, not re-checked this session | Post-publication decay is a US phenomenon; in 38 other markets returns do not reliably fall after US publication. **This matters for the geographic holdout:** the publication shock may not transmit abroad, so the international publication test is reported, not counted as a confirmation. |
| 17 | Chen, A. & Velikov, M. (2023). Zeroing in on the expected returns of anomalies. *JFQA* 58(3), 968–1004. | Catalogue | Net of costs and post-publication, anomaly returns are small; combinations by ML retain a little. Costs matter for our across-strategy cost assumption. |

**On 1/N across factors or strategies.** We found practitioner pieces and replications saying that
equal weights across factors or characteristics are hard to beat out of sample (for example
DeMiguel et al. cited in Alpha Architect, 2023), and timing papers saying conditional weights can
beat it. We found no paper that predicts, from each strategy's evidence, *how far* from 1/N across
strategies an investor should sit.

## 3. Verdict on the two stop conditions

1. **A rule mapping a signal's evidence to the number of bets held.** Not found. The nearest
   objects are Lassance–Vanderveken–Vrins (optimal number of assets from Sharpe ratios and T,
   without a signal), Chen–Welch (evidence-based shrinkage of anomaly returns, without
   portfolios) and Kozak–Nagel–Santosh (shrinkage of SDF coefficients chosen by
   cross-validation). Paper 3 already narrowed its claim after the referee to the Gibbs-dial
   mapping; Brandt–Santa-Clara–Valkanov (2009) remain the source of the "N unknowns become one"
   reduction.
2. **A test of post-publication de-concentration.** Not found. McLean–Pontiff, Chen–Welch,
   Falck–Rej–Thesmar and Jacobs–Müller measure the *decay* of returns; DeMiguel–Martín-Utrera–
   Uppal model *crowding*. None turns the decay into a predicted change in how many
   strategies (or stocks within a strategy) to hold, and none tests that prediction.

**No stop.** Phase 1 proceeds.

## 4. The gap, in one paragraph

The factor-zoo literature tells an investor which predictors replicate (Chen–Zimmermann; Jensen,
Kelly and Pedersen), how much their returns decay after publication (McLean–Pontiff; Chen–Welch)
and how to shrink their estimated payoffs (Kozak–Nagel–Santosh; Chen–Welch), while the 1/N
literature tells the same investor that estimated portfolios rarely beat equal weights (DeMiguel,
Garlappi and Uppal; Lassance et al.). Nobody joins the two: there is no rule that takes a
strategy's evidence, a t-statistic, and returns *how many bets to make* (how many stocks inside
the strategy, how many strategies inside the fund), and no test of the rule's sharpest
implication, that a dated publication, by lowering expected payoff, should make the investor
measurably more diversified by a predictable amount. The contribution would be one formula,
c = t²/(1+t²) mapped through the maximum-entropy (Gibbs) dial, applied at both levels and tested
on about 200 published predictors with publication as an outside, dated shock, with a geographic
holdout. The honest prior from Chen–Welch is that after 2005 most published US anomalies carry
little information for non-micro portfolios, so the rule's main prediction there is "move close to
1/N", and the test is whether the predicted *amount* of the move matches.

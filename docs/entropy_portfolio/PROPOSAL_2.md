# How many bets should you make? Evidence, publication, and the number of positions to hold

*Research proposal, 28 Nov 2026. Undergraduate project seeking faculty supervision and WRDS
access. The tests are pre-registered (deviations
are logged in `PREREGISTRATION_2.md` §9) and the results are reproducible from a public repository (one command per step; see `NOTE_2.md` §8).*

## The question, for anyone

Every investor who uses a signal faces the same two choices:
- **Inside a strategy:** with a good signal, hold the top 30 stocks or the top 300?
- **Across strategies:** in a fund, put most of the money in the best-looking strategy, or
  spread it over all of them?

Textbook optimisation says concentrate on what looks best. Twenty years of evidence says that
spreading money equally (the "1/N" portfolio) is very hard to beat, because what looks best is
mostly noise (DeMiguel, Garlappi & Uppal 2009).

**Our rule sits between the two:** act on as much of a signal as your evidence supports, and
keep the rest spread out. A signal with strong evidence earns concentration; a signal with
weak evidence earns equal weight. The rule turns "this backtest has a t-statistic of 2.5" into
"hold about this many positions". It uses the same formula for stocks inside a strategy and for
strategies inside a fund.

**Why now: a natural experiment.** When an academic paper publishes a return predictor, the
predictor's returns fall by about half (McLean & Pontiff 2016). Publication is a dated, outside
shock to how much a signal is worth. If the rule is right, investors should spread out by a
*predictable amount* the day a paper appears. We can check that across the whole published
"factor zoo".

## What we found (US, 169 published predictors, data to December 2025)

![How many bets?](fig3_how_many_bets.png)

**Figure 3. How many bets?**
- Each line is a group of published predictors, sorted by how strong their evidence was in a
  value-weighted rebuild of each paper's own sample. That evidence is about half as strong as the
  papers report.
- Moving right means holding fewer, more concentrated positions (10 = all ten deciles equally,
  1 = only the top decile).
- Diamonds: the number of positions the rule predicted using only the paper's sample and a 58%
  haircut. Circles: the number that worked best after publication.
- Strong-evidence predictors reward some concentration; weak-evidence predictors reward equal
  weight. The predictions are slightly too concentrated.

![Before vs after publication](fig4_before_after_publication.png)

**Figure 4. Before vs after publication.** Pooled over all predictors:
- the best number of positions was **4 of 10** in the papers' own samples, **6** after the
  sample but before publication, and **8** after publication;
- the rule predicted **3** if you act on the unhaircut estimate and **7** after the 58% decay
  McLean–Pontiff measured.

**In numbers (pre-registered unless marked):**
- **The size of the post-publication haircut matches.** The decay haircut that
  post-publication returns reward most is **75% (90% interval 40–100%)**. The literature's 58%
  is inside it; zero decay is outside it. The interval also reaches 100%, "ignore the signal".
- **But publication is not identified as the cause** (checked after a referee report). 85% of
  post-publication months are after 2005, when anomalies weakened everywhere, and half the shift
  happens before publication. Within the same calendar month, published predictors do not reward
  the haircut more than unpublished ones (t = −1.0).
- **The extra bets earn little.** After publication the haircut rule beats equal weight by
  2.7 basis points a month (one-sided p = 0.052, a narrow miss). Most of that, 2.0 bp, comes
  from a low-risk tilt that uses no signal; the evidence adds about 0.7 bp (z = 0.7). After a
  stylised trading-cost charge no rule beats equal weight.
- **Across strategies, past evidence predicts, but the rule does not win.**
  - A fund of published strategies tilted toward the strongest track records has a monthly
    cross-sectional information coefficient of 0.04 (t = 5.1).
  - Every fixed tilt beat equal weight (Sharpe 0.23–0.27 vs 0.19).
  - The real-time rule spent long stretches at equal weight. Its win is not significant
    (p = 0.12) and its predicted number of bets is off.
- **Outside the US (pre-registered holdout, 129 factors, Jensen–Kelly–Pedersen data) the
  evidence pays.** Signals did not decay after US publication (best haircut 0). There, stronger
  evidence meant a more concentrated best portfolio, factor by factor (p = 0.0001), and the
  evidence-tilted fund of strategies beat equal weight (Sharpe 0.48 vs 0.38 a month, p = 0.002).
  The predicted amount was too diversified.
- **What failed in the US.** Predictor by predictor, stronger evidence does not reliably mean a more
  concentrated best portfolio. Only the grouped picture (Figure 3) shows the pattern.

## Why this is new

- The factor-zoo literature says which predictors replicate (Chen & Zimmermann 2022; Jensen,
  Kelly & Pedersen 2023), how much they decay (McLean & Pontiff 2016; Chen & Welch 2026) and
  how to shrink their payoffs (Kozak, Nagel & Santosh 2020).
- The 1/N literature says estimated portfolios rarely beat equal weights (DeMiguel et al. 2009;
  Kan & Zhou 2007; Lassance, Vanderveken & Vrins 2026).
- We found no paper that maps a strategy's evidence to the *number of bets*, and none that tests
  whether publication should make investors measurably more diversified (`LITERATURE_2.md`).
- The method, in short:
  - the maximum-entropy (Gibbs) family as the dial between concentration and 1/N;
  - Kan–Zhou estimation-risk algebra with one unknown instead of N;
  - McLean–Pontiff's decay as an ex-ante input;
  - pre-registration, power computed before the run, and two-way clustered inference;
  - one-command reproducibility.

## What a semester would add

1. **Separating publication from calendar time.** A staggered design with month fixed effects:
   compare, in the same month, predictors just published with those not yet published. The
   present data say the shift is not yet identified.
2. **The stock-level test (needs CRSP through WRDS).** Ten decile portfolios are a coarse stand-in
   for stocks. The real question is "30 stocks or 300?". The pull is specified table by table in
   `WRDS_PULL_SPEC.md` (CRSP CIZ monthly file with delisting returns, S&P 500 membership,
   Compustat annual, the link table; under 1 GB, one sitting). The analysis script
   (`scripts/ep2_stocklevel.py`) is tested on French portfolios first, so it runs the day the
   files land.
3. **Real trading costs.** The present returns are gross. Stock-level data give measured
   turnover and spreads, which decide whether concentration survives costs.
4. **Why the US and the rest of the world differ.** The holdout says the rule works where
   signals keep their information. A semester could test whether the US difference is
   publication-driven trading (short interest, institutional ownership around publication) or
   a common post-2005 decline.
5. **Supervision.**
   - The question has a clean answer either way. Learning whether "size by haircut evidence"
     survives stock-level costs is useful to the multi-strategy and factor-fund industry.
   - What I need is a finance faculty member to tell me where the argument is weak before a
     referee does.

**The ask:** WRDS access under a faculty sponsor, and an hour a month of supervision for one
semester.

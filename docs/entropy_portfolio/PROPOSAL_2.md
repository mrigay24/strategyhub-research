# How many bets should you make? Evidence, publication, and the number of positions to hold

*Research proposal, 28 Nov 2026. Undergraduate project seeking faculty supervision and WRDS
access. Everything here is pre-registered and
reproducible from a public repository (one command per step; see `NOTE_2.md` §8).*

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
- Each line is a group of published predictors, sorted by how strong their evidence was in the
  original paper.
- Moving right means holding fewer, more concentrated positions (10 = all ten deciles equally,
  1 = only the top decile).
- Diamonds: the number of positions the rule predicted, using only information available at
  publication. Circles: the number that actually worked best afterwards.
- Strong-evidence predictors reward concentration (best near 7 of 10); weak-evidence predictors
  reward equal weight. The predictions land on the flat top of each curve, slightly too
  concentrated.

![Before vs after publication](fig4_before_after_publication.png)

**Figure 4. Before vs after publication.** Pooled over all predictors:
- the best number of positions was **4 of 10** in the papers' own samples, **6** after the
  sample but before publication, and **8** after publication;
- the rule predicted **3** if you believe the paper and **7** after the 58% decay McLean–Pontiff
  measured.

**In numbers (all pre-registered tests):**
- **The publication shift matches.** The decay haircut that post-publication returns reward
  most is **75% (90% interval 40–100%)**. The literature's 58% is inside it; zero decay is
  outside it.
- **Haircut evidence beats believed evidence.** After publication, sizing by the haircut evidence
  beats equal weight by 2.7 basis points a month in certainty-equivalent terms (one-sided
  p = 0.052, a narrow miss) and on Sharpe ratio (p = 0.001). Sizing by the paper's own numbers
  earns nothing. After a stylised trading-cost charge, nothing beats equal weight; the haircut
  rule is the only one that does not lose.
- **Across strategies, past evidence predicts.** A fund of published strategies, tilted toward
  the ones with the strongest track record, has a monthly cross-sectional information
  coefficient of 0.04 (t = 5.1). Every fixed tilt beat equal weight (Sharpe 0.23–0.27 vs 0.19).
  But the real-time rule shrank too hard and its win is not significant (p = 0.12).
- **What failed.** Predictor by predictor, stronger evidence does not reliably mean a more
  concentrated best portfolio. The noise is too large; only the grouped picture (Figure 3)
  shows the pattern.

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

1. **The stock-level test (needs CRSP through WRDS).** Ten decile portfolios are a coarse stand-in
   for stocks. The real question is "30 stocks or 300?". The pull is specified table by table in
   `WRDS_PULL_SPEC.md` (CRSP CIZ monthly file with delisting returns, S&P 500 membership,
   Compustat annual, the link table; under 1 GB, one sitting). The analysis script
   (`scripts/ep2_stocklevel.py`) is tested on French portfolios first, so it runs the day the
   files land.
2. **Real trading costs.** The present returns are gross. Stock-level data give measured
   turnover and spreads, which decide whether concentration survives costs.
3. **The geographic holdout.** The same design in non-US markets (Jensen–Kelly–Pedersen data;
   India separately) has been chosen in advance and runs once. Publication decay is weaker abroad
   (Jacobs & Müller 2020), which makes it a sharp test of whether the shift is about information
   or about US trading.
4. **Supervision.**
   - The question has a clean answer either way. Learning whether "size by haircut evidence"
     survives stock-level costs is useful to the multi-strategy and factor-fund industry.
   - What I need is a finance faculty member to tell me where the argument is weak before a
     referee does.

**The ask:** WRDS access under a faculty sponsor, and an hour a month of supervision for one
semester.

# Meeting brief: "How many bets should you make?"

*One page, 28 Nov 2026. Details in `PROPOSAL_2.md` and `NOTE_2.md`.*

## The idea (three sentences)

An investor should act on as much of a signal as the evidence supports and keep the rest spread
equally, so a strategy's t-statistic maps to a number of positions to hold. The same formula
covers stocks inside a strategy and strategies inside a fund. Academic publication cuts a
signal's value by about half, so the rule predicts by how much investors should de-concentrate
when a paper appears, and that is testable across the whole published factor zoo.

## The strongest honest result

Across 169 published US predictors (Chen–Zimmermann, to Dec 2025), pre-registered:
- the best number of decile bets rose from 4 of 10 in the papers' own samples to 8 of 10 after
  publication, against a predicted 3 → 7;
- the decay haircut the post-publication data reward is **0.75 (90% interval 0.40–1.00)**.
  McLean–Pontiff's 0.58 is inside it; zero is outside it.

## What is still unknown

- **Per predictor**, stronger evidence does not reliably mean a more concentrated best portfolio
  (Spearman +0.01). Only the grouped picture shows it.
- **The gains are small and gross of costs.** After publication the haircut rule beats equal
  weight by 2.7 bp/month (p = 0.052) and loses that gain under a stylised cost charge.
- **Across strategies**, past evidence predicts returns (IC 0.04, t = 5.1), but the real-time
  rule's Sharpe gain is not significant (p = 0.12).
- **Stocks, not deciles:** the real "30 or 300 stocks" test needs CRSP.
- **Non-US markets:** the holdout is pre-registered and not yet run.

## The ask

WRDS access under a faculty sponsor for the CRSP stock-level test (the pull is specified in
`WRDS_PULL_SPEC.md`, under 1 GB), and an hour a month of supervision for one semester.

# Meeting brief: "How many bets should you make?"

*One page, 28 Nov 2026, revised after a referee report. Details in `PROPOSAL_2.md` and
`NOTE_2.md`.*

## The idea (three sentences)

An investor should act on as much of a signal as the evidence supports and keep the rest spread
equally, so a strategy's t-statistic maps to a number of positions to hold. The same formula
covers stocks inside a strategy and strategies inside a fund. Academic publication cuts a
signal's value by about half, so the rule predicts how far investors should de-concentrate when
a paper appears, and that can be tested across the whole published factor zoo.

## The strongest honest result

Across 169 published US predictors (Chen–Zimmermann, to Dec 2025), pre-registered:
- the best number of decile bets rose from 4 of 10 in the papers' own samples to 8 of 10 after
  publication, against a predicted 3 → 7;
- the decay haircut the post-publication data reward is **0.75 (90% interval 0.40–1.00)**.
  McLean–Pontiff's 0.58 is inside it and zero is outside it.

**Outside the US** (pre-registered holdout, 129 factors), signals did not decay after US
publication. There, stronger evidence meant fewer, bigger bets factor by factor (p = 0.0001), and
the evidence-tilted fund of strategies beat equal weight (Sharpe 0.48 vs 0.38 a month,
p = 0.002).

## What is still unknown

- **Cause.** Publication is not separated from calendar time. 85% of post-publication months
  are after 2005, and in the same month published predictors do not reward the haircut more
  than unpublished ones (t = −1.0).
- **Value.** The haircut rule beats equal weight by 2.7 bp/month (p = 0.052), but only 0.7 bp of
  that uses the signal. After a stylised cost charge no rule wins.
- **Per predictor.** Stronger evidence does not reliably mean a more concentrated best
  portfolio (Spearman +0.01).
- **Across strategies.** Past evidence predicts returns (IC 0.04, t = 5.1), but the real-time
  rule neither wins (p = 0.12) nor gets the number of bets right.
- **Stocks, not deciles.** The real "30 or 300 stocks" test needs CRSP.

## The ask

WRDS access under a faculty sponsor for the CRSP stock-level test (the pull is specified in
`WRDS_PULL_SPEC.md`, under 1 GB, and the script is ready), and an hour a month of supervision for
one semester.

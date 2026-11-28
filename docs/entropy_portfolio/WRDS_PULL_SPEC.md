# WRDS pull spec: the stock-level test (paper 3, stage 2)

*Written 28 Nov 2026 for one sitting on WRDS under Kelley's subscription. Everything below is
for the later stock-level version of the within-strategy test. The free data (Chen–Zimmermann
deciles, JKP factors) cover the pilot. Raw WRDS files must never be committed: the repo is public
and the WRDS licence forbids redistribution. Save them to `data_raw/wrds/` (git-ignored).*

## 0. Which CRSP format

**Use the CIZ format (CRSP "v2", Flat File Format 2.0).** WRDS is retiring the legacy SIZ tables
(`crsp.msf`, `crsp.msedelist`, `crsp.msenames`). The Chen–Zimmermann October 2026 release has
already moved to CIZ, and its release notes say the switch moves long-short returns little
(R² > 98% against the previous vintage for 75% of predictors). Two CIZ facts matter:

1. **Delisting returns are already inside `mthret`.** No separate merge with a delisting file is
   needed. `crsp.stkdelists` is still pulled, to audit missing delisting returns.
2. **`crsp.stksecurityinfohist` has no active row after a stock's last trading day.** Joining the
   share-type filters at month-end silently drops the months that carry delisting returns. Join on
   min(month-end, `securityenddt`) instead (Tidy Finance PR #316 documents this bug).

Table names below come from the WRDS CIZ documentation as described by Tidy Finance and the WRDS
CIZtoSIZ macro page. **Check each name in the WRDS data dictionary before running.** In particular,
check whether the S&P 500 list is `crsp.msp500list_v2` or sits in an index library
(`crsp_a_indexes`).

## 1. Tables and variables

| # | Table (CIZ) | Variables | Filter | Dates | Expected size |
|---|---|---|---|---|---|
| 1 | `crsp.msf_v2` (monthly stock file) | `permno, permco, mthcaldt, mthret, mthretx, mthprc, shrout, mthcap, mthvol, primaryexch, securitytype, securitysubtype, sharetype, usincflg, issuertype, conditionaltype, tradingstatusflg, siccd` | `sharetype='NS'`, `securitytype='EQTY'`, `securitysubtype='COM'`, `usincflg='Y'`, `issuertype in ('ACOR','CORP')` (the legacy `shrcd in (10,11)`); `primaryexch in ('N','A','Q')` (legacy `exchcd 1–3`) | 1926-01 to the latest month | about 5M rows unfiltered, about 3.6M after filters; about 400 MB as CSV, about 80 MB as parquet |
| 2 | `crsp.stksecurityinfohist` | `permno, secinfostartdt, secinfoenddt, securitybegdt, securityenddt, sharetype, securitytype, securitysubtype, usincflg, issuertype, primaryexch, siccd, ticker, issuernm` | none (needed to apply the filters correctly, §0.2) | all | about 100k rows, < 20 MB |
| 3 | `crsp.stkdelists` | `permno, delistingdt, delactiontype, delstatustype, delreasontype, delret, delpaymenttype` | none | all | about 35k rows, < 5 MB |
| 4 | S&P 500 membership: `crsp.msp500list_v2` (or the legacy `crsp.msp500list`, columns `permno, start, ending`) | `permno, mbrstartdt, mbrenddt` | none | all | about 2,000 rows |
| 5 | `comp.funda` (Compustat annual) | `gvkey, datadate, fyear, fyr, at, ceq, seq, pstk, pstkrv, pstkl, txditc, txdb, itcb, lt, sale, revt, cogs, xsga, xint, dp, ib, ni, oancf, capx, che, act, lct, dlc, dltt, invt, rect, ppegt, ppent, xrd, emp, csho, prcc_f, dvc, dvt, sich` | `indfmt='INDL'`, `datafmt='STD'`, `popsrc='D'`, `consol='C'` | 1950 to latest | about 600k rows; about 250 MB CSV, 40 MB parquet |
| 6 | `crsp.ccmxpf_lnkhist` (CRSP–Compustat link) | `gvkey, lpermno, lpermco, linktype, linkprim, linkdt, linkenddt` | `linktype in ('LU','LC')`, `linkprim in ('P','C')`; treat a missing `linkenddt` as today | all | about 35k rows |
| 7 (optional) | `ff.factors_monthly` | `date, mktrf, smb, hml, rmw, cma, umd, rf` | none | 1926 to latest | about 1,200 rows |

The total is under 1 GB as CSV. Pull in this order: 6, 4, 2, 3, 1, 5, 7. The small tables go
first so a timeout costs only the big pulls.

## 2. The queries (WRDS Python package or SAS Studio)

```sql
-- 1. Monthly stock file, CIZ, common US stocks on NYSE/AMEX/NASDAQ.
-- Run unfiltered first if allowed; the filter join is done locally (§0.2).
SELECT permno, permco, mthcaldt, mthret, mthretx, mthprc, shrout, mthcap, mthvol,
       primaryexch, securitytype, securitysubtype, sharetype, usincflg, issuertype, siccd
FROM crsp.msf_v2
WHERE mthcaldt >= '1926-01-01';

-- 2–4.
SELECT * FROM crsp.stksecurityinfohist;
SELECT * FROM crsp.stkdelists;
SELECT * FROM crsp.msp500list_v2;      -- check the name first (§0)

-- 5. Compustat annual, standard screen.
SELECT gvkey, datadate, fyear, fyr, at, ceq, seq, pstk, pstkrv, pstkl, txditc, txdb, itcb, lt,
       sale, revt, cogs, xsga, xint, dp, ib, ni, oancf, capx, che, act, lct, dlc, dltt, invt,
       rect, ppegt, ppent, xrd, emp, csho, prcc_f, dvc, dvt, sich
FROM comp.funda
WHERE indfmt='INDL' AND datafmt='STD' AND popsrc='D' AND consol='C' AND datadate >= '1950-01-01';

-- 6. Link table.
SELECT gvkey, lpermno, lpermco, linktype, linkprim, linkdt, linkenddt
FROM crsp.ccmxpf_lnkhist
WHERE linktype IN ('LU','LC') AND linkprim IN ('P','C');
```

Save each result as parquet: `data_raw/wrds/{msf_v2,stksecurityinfohist,stkdelists,sp500,funda,ccm}.parquet`.
Record the pull date, the row count and the SHA-256 of each file in `results/entropy_portfolio_2/DATA.md`
(row counts and hashes only, never the data).

## 3. What the stock-level script does with them

`scripts/ep2_stocklevel.py` (Phase 6) reads exactly these six files.
- It builds characteristics with the standard six-month accounting lag (fiscal year-end t, used
  from June of t+1), the Fama–French book equity definition, and the share-type filters joined as
  in §0.2.
- It forms each predictor's Gibbs dial over individual stocks: within the S&P 500 at each date
  (point in time, delisted names included) and within all NYSE/AMEX/NASDAQ common stocks above the
  NYSE 20th size percentile.
- It reports the realised-optimal effective N against the predicted N_eff\* by evidence level.

The script is tested before the pull on French portfolios, which stand in for stocks with the same
column layout, so it runs the day the files land.

## 4. Checks to run in the WRDS session itself (5 minutes)

1. `SELECT COUNT(*), MIN(mthcaldt), MAX(mthcaldt) FROM crsp.msf_v2` gives about 5M rows, from
   1925-12 to the latest month.
2. Lehman (LEH), Bear Stearns (BSC), Fannie Mae (FNM) and Freddie Mac (FRE) are in the S&P 500
   list with end dates in 2008. Their absence was paper 3's US survivorship flaw.
3. The share of months with a missing `mthret` in a stock's last month is small (about 1–2%).
   Report it.

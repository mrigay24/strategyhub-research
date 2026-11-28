"""Paper 3 stage 2: the stock-level version of the within-strategy test (CRSP-ready).

The engine takes any panel of next-month returns R (months x assets) and scores Z known at the
previous month-end, builds the maximum-entropy (Gibbs) dial over the assets each month at fixed
effective-N levels, and applies the same rule as the decile pilot (THEORY 10.2), with the
covariance term measured as each level's realised in-sample variance:
    U(L; d) = (1 - d) * b_hat * mean m_L  -  gamma/2 * Var(x_L),   b_hat = mean of f = z'r/N.
For each predictor it reports the in-sample evidence t, the rule's level for each haircut d,
the post-publication CEQ by level, and the pooled implied haircut d* (as in THEORY 12.1).

Three ways to run it:
  --french    Fama-French 100 size x book-to-market portfolios stand in for stocks.
              Signals: momentum 12-2 (from returns), book-to-market and size (from the file).
              This tests the engine on real data before any WRDS file exists.
  --selftest  Builds small synthetic files with the exact WRDS/CIZ column layout of
              docs/entropy_portfolio/WRDS_PULL_SPEC.md and runs the CRSP loader end to end.
  --crsp DIR  The real run: DIR holds msf_v2, stksecurityinfohist, sp500, funda and ccm parquet
              files (see the pull spec). Universes: point-in-time S&P 500, and NYSE/AMEX/NASDAQ
              common stocks above the NYSE 20th size percentile.
Writes results/entropy_portfolio_2/stocklevel_<mode>/summary.json.
"""
from __future__ import annotations

import argparse
import io
import json
import math
import os
import tempfile
import zipfile
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
import pandas as pd

import ep2_lib as E

LEVELS = np.array([1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.15, 0.1, 0.05])
D_GRID = np.round(np.arange(0.0, 1.0001, 0.05), 2)
GRID = np.linspace(0.0, 8.0, 401)
# predictor -> (SignalDoc acronym, sign so that high score = high expected return)
SIGNALS = {"mom12_2": ("Mom12m", 1), "bm": ("BM", 1), "size": ("Size", -1),
           "vol36": ("RealizedVol", -1), "gp": ("GP", 1), "asset_growth": ("AssetGrowth", -1)}


# ============================================================== engine
def dial_panel(R: pd.DataFrame, Z: pd.DataFrame, levels=LEVELS):
    """Level returns x (T x nL), mean score exposure m (T x nL), tilt return f (T), N (T)."""
    R, Z = R.align(Z, join="inner")
    T = len(R)
    x = np.full((T, len(levels)), np.nan)
    m = np.full((T, len(levels)), np.nan)
    f = np.full(T, np.nan)
    n = np.zeros(T, int)
    Rv, Zv = R.values, Z.values
    for t in range(T):
        ok = np.isfinite(Rv[t]) & np.isfinite(Zv[t])
        if ok.sum() < 20:
            continue
        z = E.std_scores(Zv[t, ok])
        r = Rv[t, ok]
        W, mm, ne = E.dial(z, GRID)
        idx = [0 if lv >= 1 else int(np.argmin(np.abs(ne - lv))) for lv in levels]
        Wl = W[idx]
        x[t], m[t], f[t], n[t] = Wl @ r, Wl @ z, z @ r / len(z), ok.sum()
    return pd.DataFrame(x, R.index, levels), pd.DataFrame(m, R.index, levels), \
        pd.Series(f, R.index), pd.Series(n, R.index)


def ceq(x: np.ndarray, gamma=E.GAMMA) -> np.ndarray:
    return x.mean(0) - 0.5 * gamma * x.var(0)


def rule_level(x_is, m_is, f_is, d, gamma=E.GAMMA) -> int:
    U = (1 - d) * f_is.mean() * m_is.mean(0) - 0.5 * gamma * x_is.var(0)
    return int(np.argmax(U))


def run_predictor(name, R, Z, sd_row, rf=None):
    x, m, f, n = dial_panel(R, Z)
    if rf is not None:
        x = x.sub(rf.reindex(x.index).fillna(0), axis=0)
    ok = x.notna().all(1)
    x, m, f, n = x[ok], m[ok], f[ok], n[ok]
    a = pd.Period(f"{int(sd_row.SampleStartYear)}-01", "M")
    b = pd.Period(f"{int(sd_row.SampleEndYear)}-12", "M")
    pe = pd.Period(f"{int(sd_row.Year)}-12", "M")
    ins = (x.index >= a) & (x.index <= b)
    post = x.index > pe
    if ins.sum() < 36 or post.sum() < 36:
        return None
    xi, mi, fi = x.values[ins], m.values[ins], f.values[ins]
    xp = x.values[post]
    lv_d = [rule_level(xi, mi, fi, d) for d in D_GRID]
    ce_post = ceq(xp)
    return dict(
        signal=name, n_assets_median=float(n.median()), T_is=int(ins.sum()),
        T_post=int(post.sum()), t_is=E.tstat(fi), b_is_pct=float(fi.mean() * 100),
        level_rule_pub=float(LEVELS[lv_d[list(D_GRID).index(0.6)]]),
        level_rule_believe=float(LEVELS[lv_d[0]]),
        level_opt_post=float(LEVELS[int(np.argmax(ce_post))]),
        level_opt_is=float(LEVELS[int(np.argmax(ceq(xi)))]),
        ceq_post_gain_by_level_pct=((ce_post - ce_post[0]) * 100).tolist(),
        gain_by_d_pct=[float((ce_post[k] - ce_post[0]) * 100) for k in lv_d],
        _xp=xp, _lv_d=lv_d, _post_index=x.index[post])


def pooled_dstar(results, B=999, seed=E.SEED):
    """Predictor-equal-weighted implied haircut with a common 12-month-block bootstrap."""
    G = np.mean([r["gain_by_d_pct"] for r in results], 0)
    dstar = float(D_GRID[int(np.argmax(G))])
    months = sorted(set().union(*[set(r["_post_index"]) for r in results]))
    blocks = {p: i // 12 for i, p in enumerate(months)}
    nb = max(blocks.values()) + 1
    rng = np.random.default_rng(seed)
    ds = []
    for _ in range(B):
        w = np.bincount(rng.integers(0, nb, nb), minlength=nb).astype(float)
        gs = []
        for r in results:
            wt = np.array([w[blocks[p]] for p in r["_post_index"]])
            if wt.sum() == 0:
                continue
            X = r["_xp"]
            mu = (wt[:, None] * X).sum(0) / wt.sum()
            var = (wt[:, None] * (X - mu) ** 2).sum(0) / wt.sum()
            ce = mu - 0.5 * E.GAMMA * var
            gs.append([ce[k] - ce[0] for k in r["_lv_d"]])
        ds.append(D_GRID[int(np.argmax(np.mean(gs, 0)))])
    return dict(G_by_d_pct=dict(zip(map(str, D_GRID), G.tolist())), dstar=dstar,
                ci90=[float(np.quantile(ds, 0.05)), float(np.quantile(ds, 0.95))])


# ============================================================== French test data
def ff_sections(fn):
    z = zipfile.ZipFile(fn)
    lines = z.read(z.namelist()[0]).decode("latin1").splitlines()
    secs, cur, title = {}, None, ""
    for line in lines:
        parts = [p.strip() for p in line.split(",")]
        if parts[0] == "" and len(parts) > 2:
            cur = []
            secs[title.strip()] = (parts[1:], cur)
        elif cur is not None and parts[0].isdigit() and len(parts[0]) == 6:
            cur.append([parts[0]] + parts[1:])
        elif line.strip():
            title = (title + " " + line) if cur is None else line
            cur = None
    out = {}
    for t, (cols, rows) in secs.items():
        df = pd.DataFrame([r[1:] for r in rows], index=[r[0] for r in rows], columns=cols)
        df = df.apply(pd.to_numeric, errors="coerce").mask(lambda v: v <= -99.99)
        df.index = pd.PeriodIndex([f"{i[:4]}-{i[4:]}" for i in df.index], freq="M")
        out[t] = df
    return out


def french_panels():
    s = ff_sections(E.RAW / "ff" / "100_Portfolios_10x10_CSV.zip")
    key = lambda k: next(t for t in s if k in t)   # noqa: E731
    R = s[key("Average Value Weighted Returns -- Monthly")] / 100
    cap = s[key("Average Market Cap")]
    bm = s[key("BE(Fiscal Year t-1) / ME(Dec t-1)")]
    mom = (1 + R).rolling(11).apply(np.prod, raw=True).shift(1) - 1   # months t-12..t-2
    Z = {"mom12_2": mom, "size": -np.log(cap), "bm": bm}
    # scores known at end of t-1 predict month t
    return R, {k: v.shift(1) for k, v in Z.items()}


# ============================================================== CRSP loader
def load_crsp(d: Path):
    msf = pd.read_parquet(d / "msf_v2.parquet")
    info = pd.read_parquet(d / "stksecurityinfohist.parquet")
    sp = pd.read_parquet(d / "sp500.parquet")
    msf["mthcaldt"] = pd.to_datetime(msf.mthcaldt)
    for c in ("secinfostartdt", "secinfoenddt", "securityenddt"):
        info[c] = pd.to_datetime(info[c])
    # join security info on min(month-end, securityenddt) so delisting months survive (spec §0.2)
    m = msf.merge(info, on="permno", suffixes=("", "_i"))
    asof = np.minimum(m.mthcaldt.values, m.securityenddt.fillna(pd.Timestamp("2100-01-01")).values)
    m = m[(m.secinfostartdt.values <= asof) & (asof <= m.secinfoenddt.fillna(pd.Timestamp("2100-01-01")).values)]
    m = m[(m.sharetype_i == "NS") & (m.securitytype_i == "EQTY") & (m.securitysubtype_i == "COM")
          & (m.usincflg_i == "Y") & m.issuertype_i.isin(["ACOR", "CORP"])
          & m.primaryexch_i.isin(["N", "A", "Q"])]
    m["p"] = m.mthcaldt.dt.to_period("M")
    m = m.drop_duplicates(["permno", "p"])
    R = m.pivot(index="p", columns="permno", values="mthret").sort_index()
    cap = m.pivot(index="p", columns="permno", values="mthcap").sort_index()
    nyse = m.pivot(index="p", columns="permno", values="primaryexch_i").sort_index() == "N"
    # universes, known at t-1
    cut = cap.where(nyse).quantile(0.2, axis=1)
    big = cap.ge(cut, axis=0).shift(1).fillna(False)
    sp["start"] = pd.to_datetime(sp.filter(regex="start").iloc[:, 0]).dt.to_period("M")
    sp["end"] = pd.to_datetime(sp.filter(regex="end").iloc[:, 0]).dt.to_period("M")
    inspx = pd.DataFrame(False, index=R.index, columns=R.columns)
    for _, row in sp.iterrows():
        if row.permno in inspx.columns:
            inspx.loc[(inspx.index >= row.start) & (inspx.index <= row.end), row.permno] = True
    inspx = inspx.shift(1).fillna(False)
    return R, cap, big, inspx


def crsp_signals(R, cap, d: Path):
    Z = {"mom12_2": (1 + R).rolling(11, min_periods=11).apply(np.prod, raw=True).shift(1) - 1,
         "size": np.log(cap) * -1, "vol36": -R.rolling(36, min_periods=24).std()}
    fa = pd.read_parquet(d / "funda.parquet")
    ccm = pd.read_parquet(d / "ccm.parquet")
    fa["datadate"] = pd.to_datetime(fa.datadate)
    pref = fa.pstkrv.fillna(fa.pstkl).fillna(fa.pstk).fillna(0)
    se = fa["seq"].fillna(fa["ceq"] + fa["pstk"].fillna(0)).fillna(fa["at"] - fa["lt"])
    fa["be"] = se + fa.txditc.fillna(0) - pref
    fa["gp"] = (fa["revt"] - fa["cogs"]) / fa["at"]
    fa = fa.sort_values(["gvkey", "datadate"])
    fa["ag"] = -(fa["at"] / fa.groupby("gvkey")["at"].shift(1) - 1)
    ccm["linkdt"] = pd.to_datetime(ccm.linkdt)
    ccm["linkenddt"] = pd.to_datetime(ccm.linkenddt).fillna(pd.Timestamp("2100-01-01"))
    x = fa.merge(ccm, on="gvkey")
    x = x[(x.datadate >= x.linkdt) & (x.datadate <= x.linkenddt)]
    # available from June of the year after the fiscal year end (six-month-plus lag)
    x["avail"] = pd.PeriodIndex((x.datadate.dt.year + 1).astype(str) + "-06", freq="M")
    for col, key in (("gp", "gp"), ("ag", "asset_growth"), ("be", "be")):
        p = x.dropna(subset=[col]).drop_duplicates(["lpermno", "avail"], keep="last") \
             .pivot(index="avail", columns="lpermno", values=col)
        p = p.reindex(R.index.union(p.index)).ffill(limit=11).reindex(R.index)
        Z[key] = p.reindex(columns=R.columns)
    Z["bm"] = (Z.pop("be") / cap.shift(1)).where(lambda v: v > 0)
    return {k: v.shift(1) if k in ("gp", "asset_growth", "bm") else v for k, v in Z.items()}


def selftest_files(d: Path, n=80, seed=1):
    """Synthetic files in the WRDS CIZ layout (random data) to exercise the loader."""
    rng = np.random.default_rng(seed)
    months = pd.date_range("1985-01-31", "2025-12-31", freq="M")
    rows = []
    for i in range(n):
        pm = 10000 + i
        cap0 = rng.lognormal(7, 1.5)
        rets = rng.normal(0.01, 0.1, len(months))
        caps = cap0 * np.cumprod(1 + rets)
        for t, dt in enumerate(months):
            rows.append(dict(permno=pm, permco=pm, mthcaldt=dt, mthret=rets[t], mthretx=rets[t],
                             mthprc=10.0, shrout=1.0, mthcap=caps[t], mthvol=1.0,
                             primaryexch="N" if i % 2 else "Q", securitytype="EQTY",
                             securitysubtype="COM", sharetype="NS", usincflg="Y",
                             issuertype="CORP", siccd=1000))
    pd.DataFrame(rows).to_parquet(d / "msf_v2.parquet")
    pd.DataFrame(dict(permno=10000 + np.arange(n), secinfostartdt=pd.Timestamp("1980-01-01"),
                      secinfoenddt=pd.Timestamp("2099-12-31"), securitybegdt=pd.Timestamp("1980-01-01"),
                      securityenddt=pd.NaT, sharetype="NS", securitytype="EQTY",
                      securitysubtype="COM", usincflg="Y", issuertype="CORP",
                      primaryexch=["N" if i % 2 else "Q" for i in range(n)], siccd=1000)
                 ).to_parquet(d / "stksecurityinfohist.parquet")
    pd.DataFrame(dict(permno=10000 + np.arange(0, n, 2), mbrstartdt=pd.Timestamp("1980-01-01"),
                      mbrenddt=pd.Timestamp("2099-12-31"))).to_parquet(d / "sp500.parquet")
    fr = []
    for i in range(n):
        at = rng.lognormal(6, 1)
        for y in range(1984, 2025):
            at *= 1 + rng.normal(0.05, 0.1)
            fr.append(dict(gvkey=f"{i:06d}", datadate=pd.Timestamp(f"{y}-12-31"), fyear=y, at=at,
                           ceq=0.4 * at, seq=0.4 * at, pstk=0.0, pstkrv=0.0, pstkl=0.0,
                           txditc=0.0, lt=0.6 * at, revt=0.8 * at, cogs=0.5 * at * rng.uniform(0.5, 1.2)))
    pd.DataFrame(fr).to_parquet(d / "funda.parquet")
    pd.DataFrame(dict(gvkey=[f"{i:06d}" for i in range(n)], lpermno=10000 + np.arange(n),
                      lpermco=10000 + np.arange(n), linktype="LU", linkprim="P",
                      linkdt=pd.Timestamp("1980-01-01"), linkenddt=pd.NaT)).to_parquet(d / "ccm.parquet")


# ============================================================== main
def summarise(results):
    pub = np.log([r["level_rule_pub"] for r in results])
    opt = np.log([r["level_opt_post"] for r in results])
    return dict(n_predictors=len(results), dstar=pooled_dstar(results),
                mean_abs_log_err_rule=float(np.mean(np.abs(opt - pub))),
                mean_abs_log_err_1N=float(np.mean(np.abs(opt))))


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--french", action="store_true")
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--crsp", type=Path)
    a = ap.parse_args()
    sd = E.signaldoc()
    rf = E.ff_rf()
    out = {}
    if a.french:
        mode = "french"
        R, Z = french_panels()
        res = [run_predictor(k, R, Z[k], sd.loc[SIGNALS[k][0]], rf) for k in Z]
        out["universe:FF100"] = res
    else:
        if a.selftest:
            mode = "selftest"
            tmp = Path(tempfile.mkdtemp())
            selftest_files(tmp)
            d = tmp
        else:
            mode, d = "crsp", a.crsp
        R, cap, big, inspx = load_crsp(d)
        Z = crsp_signals(R, cap, d)
        for uname, mask in (("sp500", inspx), ("nyse20", big)):
            out[f"universe:{uname}"] = [run_predictor(k, R.where(mask), Z[k].where(mask),
                                                      sd.loc[SIGNALS[k][0]], rf) for k in Z]
    summ = {}
    for u, res in out.items():
        res = [r for r in res if r is not None]
        summ[u] = dict(predictors=[{k: v for k, v in r.items() if not k.startswith("_")}
                                   for r in res],
                       pooled=summarise(res) if res else None)
    od = E.ROOT / "results" / "entropy_portfolio_2" / f"stocklevel_{mode}"
    od.mkdir(parents=True, exist_ok=True)
    (od / "summary.json").write_text(json.dumps(summ, indent=1, default=float))
    for u, s in summ.items():
        print(u, json.dumps({k: v for k, v in (s["pooled"] or {}).items()})[:400])
        for r in s["predictors"]:
            print("  ", r["signal"], "t_is %.2f" % r["t_is"], "pub", r["level_rule_pub"],
                  "believe", r["level_rule_believe"], "opt_post", r["level_opt_post"],
                  "opt_is", r["level_opt_is"], "N", r["n_assets_median"])


if __name__ == "__main__":
    main()

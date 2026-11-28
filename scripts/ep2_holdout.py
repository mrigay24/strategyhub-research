"""Paper 3 stage 2, Phase 6: the pre-registered geographic holdout (PREREGISTRATION_2 §5), run once.

Markets: JKP world ex-US (primary holdout), developed, emerging; India separately.
- Within a strategy: each JKP factor's three capped-VW tercile portfolios (K = 3), oriented so the
  last tercile is the long side (JKP `direction`). The rule, haircut grid, pooled tests and
  two-way clustered inference are those of ep2_run.run_within, on the K = 3 dial.
  Windows: in-sample = JKP `in-sample period`; publication = year in JKP `cite` (US publication);
  post-publication = (year + 1)-01 to the end of the data.
- Across strategies: JKP long-short factors as sleeves, run through ep2_run.run_across unchanged
  (eligibility by US publication year; score = own past t; c_JS; Ledoit-Wolf; Sharpe objective).
Writes results/entropy_portfolio_2/holdout_<market>/summary.json.
"""
from __future__ import annotations

import io
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
import pandas as pd
from scipy import stats

import ep2_lib as E
import ep2_run as RUN
import ep_lib as L

K3 = 3
Z3 = E.std_scores(np.arange(K3))
LEVELS3 = np.array([1.0, 0.95, 0.9, 0.85, 0.8, 0.7, 0.6, 0.5, 0.45, 0.4, 0.36])
MARKETS = ["world_ex_us", "developed", "emerging", "ind"]
MIN_IS = 36


def factor_details() -> pd.DataFrame:
    z = zipfile.ZipFile(E.RAW / "jkp" / "factor_details.xlsx")
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    ss = ["".join(t.text or "" for t in si.iter("{%s}t" % ns["m"]))
          for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns)]
    rows = []
    for r in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter("{%s}row" % ns["m"]):
        cells = {}
        for c in r.findall("m:c", ns):
            col = re.match(r"[A-Z]+", c.get("r")).group(0)
            v = c.find("m:v", ns)
            if v is None:
                continue
            cells[col] = ss[int(v.text)] if c.get("t") == "s" else v.text
        rows.append(cells)
    hdr = rows[0]
    df = pd.DataFrame([{hdr[k]: v for k, v in r.items() if k in hdr} for r in rows[1:]])
    df["year"] = pd.to_numeric(df["cite"].str.extract(r"(\d{4})")[0], errors="coerce")
    per = df["in-sample period"].astype(str).str.extract(r"(\d{4})\D+(\d{4})")
    df["is_start"] = pd.to_numeric(per[0], errors="coerce")
    df["is_end"] = pd.to_numeric(per[1], errors="coerce")
    df["t_paper"] = pd.to_numeric(df["t-stat"], errors="coerce").abs()   # JKP signs t by direction (D4)
    df["direction"] = pd.to_numeric(df["direction"], errors="coerce")
    df = df.dropna(subset=["abr_jkp", "year", "is_start", "is_end"])
    return df.drop_duplicates("abr_jkp").set_index("abr_jkp")


def jkp_terciles(market: str, fd: pd.DataFrame) -> dict[str, pd.DataFrame]:
    z = zipfile.ZipFile(E.RAW / "jkp" / f"{market}_portfolios_monthly_vw_cap.zip")
    d = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), usecols=["name", "pf", "date", "ret"])
    d["p"] = pd.to_datetime(d.date).dt.to_period("M")
    rf = E.ff_rf()
    out = {}
    for s, g in d.groupby("name"):
        if s not in fd.index:
            continue
        w = g.pivot_table(index="p", columns="pf", values="ret").sort_index()
        if w.shape[1] != 3:
            continue
        w = w[[1.0, 2.0, 3.0]] if fd.loc[s, "direction"] >= 0 else w[[3.0, 2.0, 1.0]]
        w.columns = range(3)
        w = w.dropna().sub(rf.reindex(w.dropna().index), axis=0).dropna()
        out[s] = w
    return out


def run_within3(market, fd, od):
    decs = jkp_terciles(market, fd)
    months = pd.period_range("1926-01", "2025-12", freq="M")
    pos = {p: i for i, p in enumerate(months)}
    W, m, ne = E.dial(Z3)
    Wl = np.array([W[0] if lv >= 1 else W[int(np.argmin(np.abs(ne - lv)))] for lv in LEVELS3])
    D = RUN.D_GRID
    vn = ["R-pub", "R-believe", "R-JS", "1/N", "top"] + [f"lvl:{x}" for x in LEVELS3] + \
         [f"d:{x}" for x in D]
    vix = {v: i for i, v in enumerate(vn)}
    names, per, rec = [], [], []
    for s, dec in decs.items():
        r = fd.loc[s]
        a, b = pd.Period(f"{int(r.is_start)}-01", "M"), pd.Period(f"{int(r.is_end)}-12", "M")
        pe = pd.Period(f"{int(r.year)}-12", "M")
        Ris = dec.loc[(dec.index >= a) & (dec.index <= b)]
        Rpo = dec.loc[dec.index > pe]
        rec.append(dict(signal=s, T_is=len(Ris), T_post=len(Rpo)))
        if len(Ris) < MIN_IS or len(Rpo) < MIN_IS:
            continue
        names.append((s, Ris, Rpo, dec.loc[(dec.index > b) & (dec.index <= pe)]))
    post = RUN.Panel(months, len(names), len(vn))
    ins = RUN.Panel(months, len(names), len(vn))
    for j, (s, Ris, Rpo, Rpre) in enumerate(names):
        mu, S = E.moments(Ris.values)
        f = E.unit_tilt(Ris.values, Z3)
        bh, t = f.mean(), E.tstat(f)
        def rw(bb, c=1.0):
            Wd, md, ned = E.dial(Z3)
            U = c * bb * md - 0.5 * E.GAMMA * np.einsum("gi,ij,gj->g", Wd, S, Wd)
            return Wd[int(np.argmax(U))]
        rules = {"R-pub": rw((1 - E.MP_HAIRCUT) * bh), "R-believe": rw(bh),
                 "R-JS": rw(bh, E.c_js(t)), "1/N": Wl[0], "top": W[-1]}
        Wd = [rw((1 - d) * bh) for d in D]
        for pn, win in ((ins, Ris), (post, Rpo)):
            ti = np.array([pos[p] for p in win.index])
            pn.mask[ti, j] = True
            Rw = win.values
            for k, w in rules.items():
                RUN.fill(pn, vix[k], ti, j, Rw @ w)
            for k, lv in enumerate(LEVELS3):
                RUN.fill(pn, vix[f"lvl:{lv}"], ti, j, Rw @ Wl[k])
            for k, d in enumerate(D):
                RUN.fill(pn, vix[f"d:{d}"], ti, j, Rw @ Wd[k])
        mp, Sp = E.moments(Rpo.values)
        cel = E.ceq_curve(Wl, mp, Sp)
        per.append(dict(signal=s, t_is=t, ne_pub=E.neff_ratio(rules["R-pub"]),
                        ne_believe=E.neff_ratio(rules["R-believe"]),
                        ne_opt_post=float(LEVELS3[int(np.argmax(cel))])))
    res = dict(n_factors=len(names), coverage=pd.DataFrame(rec).describe().to_dict())
    if len(names) < 10:
        res["note"] = "fewer than 10 factors with 36 in-sample and 36 post-publication months"
        return res
    for pn in (post, ins):
        pn.finalize()
    per = pd.DataFrame(per).set_index("signal")
    per.to_csv(od / "within_per_factor.csv", float_format="%.6g")
    i1 = vix["1/N"]
    Gp, bt = post.G(), post.boot()
    for k in ("R-pub", "R-believe", "R-JS", "top"):
        g, se = post.twoway(vix[k], i1)
        dist = bt[:, vix[k]] - bt[:, i1]
        res[f"W2_{k}"] = dict(gain_pct=g * 100, z=g / se, p_one_sided=float(stats.norm.sf(g / se)),
                              ci90_pct=[RUN.q(dist, .05) * 100, RUN.q(dist, .95) * 100])
    rs = stats.spearmanr(per.t_is, per.ne_opt_post)[0]
    rng = np.random.default_rng(E.SEED)
    perm = np.array([stats.spearmanr(rng.permutation(per.t_is.values), per.ne_opt_post)[0]
                     for _ in range(9999)])
    res["W1"] = dict(spearman=float(rs), p_one_sided=float((np.sum(perm <= rs) + 1) / 10000))
    li = [vix[f"lvl:{x}"] for x in LEVELS3]
    am = LEVELS3[np.argmax(bt[:, li] - bt[:, [i1]], axis=1)]
    pm = float(per.ne_pub.median())
    pl = float(LEVELS3[int(np.argmin(np.abs(LEVELS3 - pm)))])
    cw = RUN.qg(am)
    res["W3"] = dict(pooled_opt_level=float(LEVELS3[int(np.argmax(Gp[li] - Gp[i1]))]),
                     ci90=cw, predicted_median_ne=pm,
                     predicted_level=pl, inside=bool(cw[0] <= pl <= cw[1]))
    di = [vix[f"d:{x}"] for x in D]
    ds = D[np.argmax(bt[:, di], axis=1)]
    res["HP"] = dict(G_by_d_pct=dict(zip(map(str, D), ((Gp[di] - Gp[i1]) * 100).tolist())),
                     dstar=float(D[int(np.argmax(Gp[di]))]), ci90=RUN.qg(ds),
                     HP1_058_inside=bool(RUN.qg(ds)[0] <= 0.58 <= RUN.qg(ds)[1]),
                     HP2_excludes_0=bool(RUN.qg(ds)[0] > 0),
                     share_draws_at_1=float(np.mean(ds == 1.0)))
    for nm, (a_, b_) in {"no_signal_d1_vs_1N": ("d:1.0", "1/N"),
                         "evidence_d060_vs_d1": ("d:0.6", "d:1.0")}.items():
        g, se = post.twoway(vix[a_], vix[b_])
        res[f"M1_{nm}"] = dict(gain_pct=g * 100, z=g / se)
    Gi = ins.G()
    res["before_after"] = dict(in_sample_opt_level=float(LEVELS3[int(np.argmax(Gi[li] - Gi[i1]))]),
                               post_pub_opt_level=res["W3"]["pooled_opt_level"],
                               median_pred_believe=float(per.ne_believe.median()),
                               median_pred_pub=pm)
    res["post_factor_months"] = int(post.mask.sum())
    return res


def run_across_jkp(market, fd, od):
    ls = E.jkp_factors(market)
    keep = [c for c in ls.columns if c in fd.index]
    ls = ls[keep]
    fake_decs = {s: pd.DataFrame({0: 0.0, 9: ls[s]}).dropna() for s in keep}
    fake_sd = pd.DataFrame({"Year": fd.loc[keep, "year"].astype(int),
                            "T-Stat": fd.loc[keep, "t_paper"]}, index=keep)
    old_d, old_s = E.cz_deciles, E.signaldoc
    E.cz_deciles, E.signaldoc = (lambda w="VW": fake_decs), (lambda: fake_sd)
    try:
        out = {}
        RUN.run_across("VW", out, od)
    finally:
        E.cz_deciles, E.signaldoc = old_d, old_s
    return out["across"]


def main():
    fd = factor_details()
    markets = sys.argv[1:] or MARKETS
    for mk in markets:
        od = E.ROOT / "results" / "entropy_portfolio_2" / f"holdout_{mk}"
        od.mkdir(parents=True, exist_ok=True)
        out = dict(market=mk, commit=os.popen("git rev-parse HEAD").read().strip(),
                   n_factor_details=len(fd))
        out["within"] = run_within3(mk, fd, od)
        (od / "summary.json").write_text(json.dumps(RUN.jsonable(out), indent=1, default=str))
        try:
            out["across"] = run_across_jkp(mk, fd, od)
        except Exception as e:                       # report, do not hide
            out["across"] = dict(error=repr(e))
        (od / "summary.json").write_text(json.dumps(RUN.jsonable(out), indent=1, default=str))
        print(mk, "done", flush=True)


if __name__ == "__main__":
    main()

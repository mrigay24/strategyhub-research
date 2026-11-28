"""Paper 3 stage 2, Phase 2: in-sample calibration and the theory's predicted numbers.

Reads ONLY each predictor's original-paper sample (SampleStartYear-01 .. SampleEndYear-12)
from the Chen-Zimmermann VW deciles. Nothing after a predictor's sample end is read here, except
the COUNT of months available after publication (needed for power), never their returns.

Writes results/entropy_portfolio_2/calibration.json and calibration.csv.
"""
from __future__ import annotations

import json
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
import pandas as pd

import ep2_lib as E

OUT = E.ROOT / "results" / "entropy_portfolio_2"


def in_sample(dec: pd.DataFrame, sd_row) -> pd.DataFrame:
    a = pd.Period(f"{int(sd_row.SampleStartYear)}-01", "M")
    b = pd.Period(f"{int(sd_row.SampleEndYear)}-12", "M")
    return dec.loc[(dec.index >= a) & (dec.index <= b)]


def main():
    sd = E.signaldoc()
    decs = E.cz_deciles("VW")
    rows = []
    for s, dec in decs.items():
        if s not in sd.index:
            continue
        r = sd.loc[s]
        ins = in_sample(dec, r)
        if len(ins) < 60:
            continue
        R = ins.values
        f = E.unit_tilt(R, E.Z_DEC)
        t = E.tstat(f)
        b = f.mean()
        mu, S = E.moments(R)
        _, ne_pre, _ = E.rule_within(E.Z_DEC, b, S, c=1.0)
        _, ne_post, _ = E.rule_within(E.Z_DEC, (1 - E.MP_HAIRCUT) * b, S, c=1.0)
        _, ne_js, _ = E.rule_within(E.Z_DEC, b, S, c=E.c_js(t))
        _, ne_post_js, _ = E.rule_within(E.Z_DEC, (1 - E.MP_PUB_ONLY) * b, S,
                                         c=E.c_js((1 - E.MP_PUB_ONLY) * t))
        _, ne_zero, _ = E.rule_within(E.Z_DEC, 0.0, S, c=1.0)
        # in-sample realised optimum (mechanically tied to the estimate; descriptive only)
        W, m, ne = E.dial(E.Z_DEC)
        ce = E.ceq_curve(W, mu, S)
        ne_is_opt = float(ne[int(np.argmax(ce))])
        pub_end = pd.Period(f"{int(r.Year)}-12", "M")
        n_post = int((dec.index > pub_end).sum())          # count only
        n_oos_prepub = int(((dec.index > ins.index.max()) & (dec.index <= pub_end)).sum())
        # residual structure: share of decile variance explained by the 1/N (common) portfolio
        e = R.mean(1)
        resid_var = float(np.mean([np.var(R[:, k] - np.polyfit(e, R[:, k], 1)[0] * e)
                                   for k in range(10)]))
        rows.append(dict(signal=s, year=int(r.Year), start=str(ins.index.min()),
                         end=str(ins.index.max()), T_is=len(ins), t_is=t,
                         t_paper=float(r["T-Stat"]) if pd.notna(r["T-Stat"]) else np.nan,
                         b_is_pct=b * 100, ls_mean_pct=float((R[:, 9] - R[:, 0]).mean() * 100),
                         f_sd_pct=float(f.std(ddof=1) * 100),
                         ne_pre=ne_pre, ne_post=ne_post, ne_js=ne_js, ne_post_js=ne_post_js,
                         ne_zero_info=ne_zero, ne_is_opt=ne_is_opt,
                         n_post=n_post, n_oos_prepub=n_oos_prepub,
                         resid_sd_pct=np.sqrt(resid_var) * 100,
                         cat=r["Cat.Data"]))
    df = pd.DataFrame(rows).set_index("signal")
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "calibration.csv", float_format="%.6g")

    def q(x):
        return {k: float(v) for k, v in x.quantile([0.1, 0.25, 0.5, 0.75, 0.9]).items()}

    lr = np.log(df.ne_post / df.ne_pre)
    summ = dict(
        n_predictors=len(df),
        t_is=q(df.t_is), t_paper=q(df.t_paper.dropna()),
        corr_t_is_t_paper=float(df[["t_is", "t_paper"]].corr(method="spearman").iloc[0, 1]),
        T_is=q(df.T_is), n_post=q(df.n_post), total_post_predictor_months=int(df.n_post.sum()),
        ne_pre=q(df.ne_pre), ne_post=q(df.ne_post), ne_js=q(df.ne_js),
        ne_post_js=q(df.ne_post_js), ne_zero_info=q(df.ne_zero_info),
        share_ne_zero_info_eq_1=float((df.ne_zero_info > 0.999).mean()),
        log_shift_pub=q(lr), mean_log_shift_pub=float(lr.mean()),
        share_shift_positive=float((lr > 1e-9).mean()),
        b_is_pct=q(df.b_is_pct), f_sd_pct=q(df.f_sd_pct), resid_sd_pct=q(df.resid_sd_pct),
        spearman_t_vs_ne_pre=float(df[["t_is", "ne_pre"]].corr(method="spearman").iloc[0, 1]),
        spearman_t_vs_ne_post=float(df[["t_is", "ne_post"]].corr(method="spearman").iloc[0, 1]),
    )
    # by evidence tercile
    df["tert"] = pd.qcut(df.t_is, 3, labels=["low", "mid", "high"])
    summ["by_tercile"] = {
        str(k): dict(n=int(len(g)), t_median=float(g.t_is.median()),
                     ne_pre_median=float(g.ne_pre.median()),
                     ne_post_median=float(g.ne_post.median()))
        for k, g in df.groupby("tert")}
    (OUT / "calibration.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()

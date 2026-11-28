"""Paper 3 stage 2, Phase 2 (POST HOC): does a factor-residual concentration cost remove paper 3's
over-concentration bias?

Paper 3's prediction used the idiosyncratic cost D^2 q(beta) + m^2 D^2 sigma_rho^2 (THEORY eq. 5.1).
The realised optimum sat at a higher N_eff in 6 of 6 cases (mean gap +0.28 of N). Here, using
only paper 3's frozen saved monthly returns (results/entropy_portfolio/real/*_returns.csv) and
its frozen summary (summary.json), we:
  1. back out the cross-sectional dispersion D that reproduces each frozen prediction;
  2. replace the theory's variance term by the REALISED variance of each dial level
     (which contains every sector / factor / volatility loading of the tilt), keeping the
     theory's mean term;
  3. re-predict the optimal level and compare it with the realised optimum.
This is labelled post hoc: it uses the evaluation window's own covariances.
Writes results/entropy_portfolio_2/blindspot_posthoc.json.
"""
from __future__ import annotations

import json
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
import pandas as pd
from scipy import optimize

import ep_lib as L

ROOT = __import__("pathlib").Path(__file__).resolve().parents[1]
P3 = ROOT / "results" / "entropy_portfolio" / "real"
OUT = ROOT / "results" / "entropy_portfolio_2"
GAMMA, NU = 2.5, 100
LEVELS = [1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1, 0.05]
BG = np.linspace(0.0, 6.0, 1201)


def dial100():
    z = L.normal_scores(np.arange(NU))
    A = BG[:, None] * z[None, :]
    A -= A.max(1, keepdims=True)
    W = np.exp(A)
    W /= W.sum(1, keepdims=True)
    m = W @ z
    q = (W ** 2).sum(1) - 1 / NU
    H = -(np.where(W > 0, W * np.log(W), 0)).sum(1)
    return m, q, np.exp(H) / NU


def theory_ne(D, ic, ic_sd, cov_ef, m, q, ne):
    mu = ic * D if ic > 0 else 0.0
    v = D * D * max(ic_sd ** 2 - 1 / (NU - 1), 0.0)
    U = m * mu - GAMMA * m * cov_ef - 0.5 * GAMMA * (m * m * v + D * D * q)
    j = int(np.argmax(U))
    return float(ne[j]) if U[j] > 0 else 1.0


def main():
    m, q, ne = dial100()
    lv_idx = [int(np.argmin(np.abs(ne - lv))) if lv < 1 else 0 for lv in LEVELS]
    summ = json.loads((P3 / "summary.json").read_text())
    out = []
    for mkt in ("india", "us"):
        R = pd.read_csv(P3 / f"{mkt}_returns.csv", header=[0, 1], index_col=0)
        R = R.iloc[1:] if not np.isfinite(pd.to_numeric(R.iloc[0, 0], errors="coerce")) else R
        R = R.apply(pd.to_numeric, errors="coerce").dropna(how="all")
        for sig in ("none", "mom", "lowvol"):
            h = summ[mkt]["H3"][sig]
            ic, sd, ce, pred = h["eval_ic_mean"], h["eval_ic_sd"], h["eval_cov_ef"], h["full_info_pred"]
            # 1. D reproducing the frozen prediction (search a plausible range, 2%-30%/month)
            Ds = np.linspace(0.02, 0.30, 561)
            fit = np.array([theory_ne(D, ic, sd, ce, m, q, ne) for D in Ds])
            k = int(np.argmin(np.abs(fit - pred)))
            D = float(Ds[k])
            # 2. realised variance of each level, theory mean term
            cols = [f"{sig}:L{lv:.2f}" for lv in LEVELS]
            X = np.column_stack([R[(c, "gross")].values for c in cols])
            x1n = R[("1/N", "gross")].values
            ok = np.isfinite(X).all(1) & np.isfinite(x1n)
            X, x1n = X[ok], x1n[ok]
            dvar = X.var(0) - x1n.var()
            mu = ic * D if ic > 0 else 0.0
            mL = np.array([m[i] for i in lv_idx])
            qL = np.array([q[i] for i in lv_idx])
            U_h = mL * mu - 0.5 * GAMMA * dvar
            U_t = mL * mu - GAMMA * mL * ce - 0.5 * GAMMA * (
                mL * mL * D * D * max(sd ** 2 - 1 / (NU - 1), 0) + D * D * qL)
            ce_real = X.mean(0) - 0.5 * GAMMA * X.var(0)
            # variance the theory assumed for each level vs realised
            v_th = 2 * mL * ce + mL * mL * D * D * max(sd ** 2 - 1 / (NU - 1), 0) + D * D * qL
            out.append(dict(
                case=f"{mkt}:{sig}", D_backed_out=D, frozen_pred=pred,
                pred_reproduced=float(fit[k]),
                theory_grid_pred=LEVELS[int(np.argmax(U_t))],
                hybrid_pred=LEVELS[int(np.argmax(U_h))] if U_h.max() > 0 else 1.0,
                realised_argmax=LEVELS[int(np.argmax(ce_real))],
                frozen_argmax=h["argmax_gross"],
                var_ratio_real_over_theory_at_L0_30=float(dvar[LEVELS.index(0.3)] /
                                                          v_th[LEVELS.index(0.3)]),
                var_ratio_at_L0_10=float(dvar[LEVELS.index(0.1)] / v_th[LEVELS.index(0.1)]),
            ))
    gaps_t = [o["realised_argmax"] - o["theory_grid_pred"] for o in out]
    gaps_h = [o["realised_argmax"] - o["hybrid_pred"] for o in out]
    res = dict(cases=out, mean_gap_theory=float(np.mean(gaps_t)),
               mean_gap_hybrid=float(np.mean(gaps_h)),
               mean_abs_gap_theory=float(np.mean(np.abs(gaps_t))),
               mean_abs_gap_hybrid=float(np.mean(np.abs(gaps_h))),
               label="POST HOC: uses the evaluation window's realised covariances")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "blindspot_posthoc.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()

"""Paper 3 stage 2, Phase 2: power of each planned test, by simulation, before any result.

Within-strategy level (CZ deciles). Truth: each predictor's post-publication decile means are
    mu_post = mean(mu_is) + (1 - d_true) * b_is * z      (linear model, McLean-Pontiff decay)
with covariance Sigma_is (the in-sample estimate, i.e. the measured noise, not paper 3's).
Months are calendar months 1974-2025; each predictor uses its own post-publication months
(counts from calibration.csv). Shocks share a common component across predictors with
correlation: market (equal-weight) shock rho_m = 0.9, residual (spread) shocks rho in {0.2, 0.4},
so the month clustering is real but spreads are not near-identical across predictors.

Across-strategy level. Synthetic panel calibrated to the CZ in-sample LS moments:
K strategies, evidence z (persistent), true IC of z for next-month LS returns in
{0, 0.01, 0.02, 0.03, 0.05}; rule vs 1/N with the JKM test. In-sample LS moments only.

Writes results/entropy_portfolio_2/power.json.
"""
from __future__ import annotations

import json
import math
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
import pandas as pd
from scipy import stats

import ep2_lib as E
import ep_lib as L

OUT = E.ROOT / "results" / "entropy_portfolio_2"
D_GRID = np.round(np.arange(0.0, 1.0001, 0.05), 2)
LEVELS = np.array([1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.15, 0.11])


def twoway_se(U: np.ndarray, mask: np.ndarray) -> tuple[float, float]:
    """Predictor-equal-weighted panel mean of U (T x J, NaN outside windows) and its
    Cameron-Gelbach-Miller two-way (month, predictor) clustered standard error."""
    n = mask.sum(0)
    J = (n > 0).sum()
    om = np.where(n > 0, 1.0 / (J * np.maximum(n, 1)), 0.0)
    Uz = np.where(mask, U, 0.0)
    G = float((Uz * om).sum())
    e = np.where(mask, U - G, 0.0) * om
    v_pred = float((e.sum(0) ** 2).sum())
    v_month = float((e.sum(1) ** 2).sum())
    v_het = float((e ** 2).sum())
    v = max(v_pred + v_month - v_het, max(v_pred, v_month))
    return G, math.sqrt(v)


def within_setup():
    cal = pd.read_csv(OUT / "calibration.csv", index_col=0)
    sd = E.signaldoc()
    decs = E.cz_deciles("VW")
    preds = []
    for s in cal.index:
        r = sd.loc[s]
        dec = decs[s]
        a = pd.Period(f"{int(r.SampleStartYear)}-01", "M")
        b = pd.Period(f"{int(r.SampleEndYear)}-12", "M")
        R = dec.loc[(dec.index >= a) & (dec.index <= b)].values
        mu, S = E.moments(R)
        f = E.unit_tilt(R, E.Z_DEC)
        bh = f.mean()
        W_d = np.array([E.rule_within(E.Z_DEC, (1 - d) * bh, S, c=1.0)[2] for d in D_GRID])
        e = R.mean(1)
        ve = e.var()
        beta = ((R - mu) * (e - e.mean())[:, None]).mean(0) / ve
        Psi = S - ve * np.outer(beta, beta)
        ev, V = np.linalg.eigh((Psi + Psi.T) / 2)
        Ph = V * np.sqrt(np.clip(ev, 0, None))
        preds.append(dict(s=s, mu=mu, S=S, b=bh, t=E.tstat(f), W_d=W_d,
                          beta=beta, sde=math.sqrt(ve), Ph=Ph,
                          n_post=int(cal.loc[s, "n_post"]), year=int(r.Year)))
    return preds


def within_power(preds, d_true, rho, reps, rng, rho_m=0.9):
    T0 = pd.Period("1974-01", "M")
    T = (pd.Period("2025-12", "M") - T0).n + 1
    Wl = E.level_weights(E.Z_DEC, LEVELS)
    res = dict(dstar=[], dir_z=[], vs1n_z=[], spearman_p=[], pooled_level=[])
    tvec = np.array([p["t"] for p in preds])
    for _ in range(reps):
        u = rng.standard_normal((T, 10))
        mk = rng.standard_normal(T)
        U_d = np.full((len(D_GRID), T, len(preds)), np.nan)
        U_l = np.full((len(LEVELS), T, len(preds)), np.nan)
        ne_opt = []
        for j, p in enumerate(preds):
            n = p["n_post"]
            t0 = T - n
            mu_true = p["mu"].mean() + (1 - d_true) * p["b"] * E.Z_DEC
            ee = p["sde"] * (math.sqrt(rho_m) * mk[t0:]
                             + math.sqrt(1 - rho_m) * rng.standard_normal(n))
            xi = math.sqrt(rho) * u[t0:] + math.sqrt(1 - rho) * rng.standard_normal((n, 10))
            R = mu_true + ee[:, None] * p["beta"][None, :] + xi @ p["Ph"].T
            for arr, Wm in ((U_d, p["W_d"]), (U_l, Wl)):
                x = R @ Wm.T                                   # n x G
                arr[:, t0:, j] = (x - 0.5 * E.GAMMA * (x - x.mean(0)) ** 2).T
            ce = U_l[:, t0:, j].mean(1)
            ne_opt.append(LEVELS[int(np.argmax(ce))])
        mask = ~np.isnan(U_d[0])
        G = np.array([twoway_se(U_d[k], mask)[0] for k in range(len(D_GRID))])
        Gl = np.array([twoway_se(U_l[k] - U_l[0], mask)[0] for k in range(len(LEVELS))])
        k58 = int(np.where(D_GRID == 0.6)[0][0])  # grid point nearest 0.58
        g1, s1 = twoway_se(U_d[k58] - U_d[0], mask)
        Wbase = np.where(mask, U_l[0], np.nan)
        g2, s2 = twoway_se(U_d[k58] - Wbase, mask)
        res["dstar"].append(float(D_GRID[int(np.argmax(G))]))
        res["dir_z"].append(g1 / s1)
        res["vs1n_z"].append(g2 / s2)
        rs, ps = stats.spearmanr(tvec, ne_opt) if np.std(ne_opt) > 0 else (0.0, 1.0)
        res["spearman_p"].append(float(ps) if rs < 0 else 1.0)
        res["pooled_level"].append(float(LEVELS[int(np.argmax(Gl))]))
    ds = np.array(res["dstar"])
    out = dict(
        d_true=d_true, rho=rho, reps=reps,
        dstar_mean=float(ds.mean()), dstar_q05=float(np.quantile(ds, 0.05)),
        dstar_q95=float(np.quantile(ds, 0.95)),
        power_direction_haircut_beats_none=float(np.mean(np.array(res["dir_z"]) > 1.645)),
        power_rule_beats_1N=float(np.mean(np.array(res["vs1n_z"]) > 1.645)),
        mean_z_rule_vs_1N=float(np.mean(res["vs1n_z"])),
        power_spearman_direction=float(np.mean(np.array(res["spearman_p"]) < 0.05)),
        pooled_level_q05=float(np.quantile(res["pooled_level"], 0.05)),
        pooled_level_median=float(np.median(res["pooled_level"])),
        pooled_level_q95=float(np.quantile(res["pooled_level"], 0.95)),
    )
    return out


# ------------------------------------------------------------------ across-strategy level
def across_calibration():
    """In-sample-only LS moments of the CZ VW decile spreads."""
    cal = pd.read_csv(OUT / "calibration.csv", index_col=0)
    return dict(ls_mean=float(cal.ls_mean_pct.median() / 100),
                ls_sd=float(cal.f_sd_pct.median() / 100 * 3.0))   # LS sd ≈ 3x unit-tilt sd


def across_power(ic, reps, rng, K=120, T=396, T_f=120, T_s=60, grid=None):
    """Synthetic: r_jt = mubar + ic * sd_x * z_j,t-1 + g_t + e_jt. Rule vs 1/N, JKM test."""
    cal = across_calibration()
    sd_x = cal["ls_sd"]
    mubar = cal["ls_mean"] * 0.5                 # post-publication average (haircut ≈ 0.5)
    sd_g = 0.3 * sd_x                            # common strategy factor
    sd_e = math.sqrt(sd_x ** 2 - sd_g ** 2)
    if grid is None:
        grid = np.linspace(0, 6, 121)
    zs, pw = [], []
    Tt = T + T_f + 1
    for _ in range(reps):
        # persistent evidence: AR(1) in latent score, rho 0.98
        x = np.zeros((Tt, K))
        x[0] = rng.standard_normal(K)
        for t in range(1, Tt):
            x[t] = 0.98 * x[t - 1] + math.sqrt(1 - 0.98 ** 2) * rng.standard_normal(K)
        Z = np.apply_along_axis(E.std_scores, 1, x)
        g = sd_g * rng.standard_normal(Tt)
        R = np.empty((Tt, K))
        R[0] = mubar + g[0] + sd_e * rng.standard_normal(K)
        R[1:] = mubar + ic * sd_x * Z[:-1] + g[1:, None] + sd_e * rng.standard_normal((Tt - 1, K))
        f = (Z[:-1] * R[1:]).mean(1)              # f[t-1] is the tilt return at t
        r_rule, r_ew = [], []
        for t in range(T_f + 1, Tt):
            fw = f[t - 1 - T_f:t - 1]
            th = E.tstat(fw)
            c = E.c_js(th)
            S, _ = L.lw_identity(R[t - T_s:t])
            z = Z[t - 1]
            A = grid[:, None] * z[None, :]
            A -= A.max(1, keepdims=True)
            Wg = np.exp(A)
            Wg /= Wg.sum(1, keepdims=True)
            m = Wg @ z
            var = np.einsum("gi,ij,gj->g", Wg, S, Wg)
            mb = R[t - T_s:t].mean()
            sr = (mb + c * fw.mean() * m) / np.sqrt(var)
            j = int(np.argmax(sr)) if sr.max() > 0 else 0
            r_rule.append(Wg[j] @ R[t])
            r_ew.append(R[t].mean())
        zz, p = L.jkm_test(np.array(r_rule), np.array(r_ew))
        zs.append(zz)
        pw.append(zz > 1.645)
    return dict(ic=ic, reps=reps, K=K, T_eval=T, power_one_sided=float(np.mean(pw)),
                mean_jkm_z=float(np.mean(zs)))


def main():
    rng = np.random.default_rng(E.SEED)
    preds = within_setup()
    out = dict(within=[], across=[], notes=[])
    for d_true in (0.58, 0.0):
        for rho in (0.2, 0.4):
            r = within_power(preds, d_true, rho, reps=200, rng=rng)
            out["within"].append(r)
            print(json.dumps(r), flush=True)
    for ic in (0.0, 0.01, 0.02, 0.03, 0.05):
        r = across_power(ic, reps=40, rng=rng)
        out["across"].append(r)
        print(json.dumps(r), flush=True)
    out["notes"] = [
        "within: 0.58 is evaluated at the 0.60 grid point (grid step 0.05).",
        "power_direction_haircut_beats_none: one-sided z>1.645 for G(0.60)-G(0), two-way clustered.",
        "power under d_true=0.0 of the direction test is its size (should be <= 0.05).",
        "spearman: share of reps with negative Spearman(t_is, ex-post optimal level) and p<0.05.",
        "across: 40 reps per IC; IC is the true cross-sectional slope in sd units of LS returns.",
    ]
    (OUT / "power.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

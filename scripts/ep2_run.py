"""Paper 3 stage 2, Phase 4: the pre-registered US run (PREREGISTRATION_2.md).

Within-strategy level (CZ VW deciles) incl. the publication test, then the across-strategy level.
Usage:  ~/.venvs/strategyhub/bin/python scripts/ep2_run.py [--weight VW|OP] [--skip-across]
Writes results/entropy_portfolio_2/us[_OP]/summary.json, curves.json and monthly series csv.
"""
from __future__ import annotations

import argparse
import json
import math
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
import pandas as pd
from scipy import stats

import ep2_lib as E
import ep_lib as L

LEVELS = np.array([1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.15, 0.11])
D_GRID = np.round(np.arange(0.0, 1.0001, 0.05), 2)
RULES = ["R-pub", "R-believe", "R-JS", "R-pub32JS", "top", "1/N"]
B_BOOT = 999
COST_MAX = 0.001


# ============================================================== panel helpers
class Panel:
    """Utility contributions u[v, t, j] on a calendar grid with a mask; block sums for the
    pigeonhole bootstrap (predictors x 12-month calendar blocks)."""

    def __init__(self, months: pd.PeriodIndex, J: int, V: int):
        self.months = months
        self.T, self.J, self.V = len(months), J, V
        self.U = np.zeros((V, self.T, J))
        self.X = np.zeros((V, self.T, J))
        self.mask = np.zeros((self.T, J), bool)

    def finalize(self):
        nb = math.ceil(self.T / 12)
        self.nb = nb
        idx = np.arange(self.T) // 12
        self.S = np.zeros((self.V, nb, self.J))
        self.C = np.zeros((nb, self.J))
        for b in range(nb):
            sl = idx == b
            self.S[:, b] = (self.U[:, sl] * self.mask[sl][None]).sum(1)
            self.C[b] = self.mask[sl].sum(0)

    def G(self, w_b=None, w_j=None):
        """Predictor-equal-weighted mean of u for every variant (vector length V)."""
        w_b = np.ones(self.nb) if w_b is None else w_b
        w_j = np.ones(self.J) if w_j is None else w_j
        num = np.einsum("b,vbj->vj", w_b, self.S)
        den = w_b @ self.C
        ok = (den > 0) & (w_j > 0)
        return (num[:, ok] / den[ok] * w_j[ok]).sum(1) / w_j[ok].sum()

    def boot(self, B=B_BOOT, seed=E.SEED):
        rng = np.random.default_rng(seed)
        out = np.empty((B, self.V))
        for i in range(B):
            w_b = np.bincount(rng.integers(0, self.nb, self.nb), minlength=self.nb).astype(float)
            w_j = np.bincount(rng.integers(0, self.J, self.J), minlength=self.J).astype(float)
            out[i] = self.G(w_b, w_j)
        return out

    def twoway(self, a: int, b: int):
        """CGM two-way clustered SE of G[a] - G[b]."""
        D = self.U[a] - self.U[b]
        n = self.mask.sum(0)
        J = (n > 0).sum()
        om = np.where(n > 0, 1.0 / (J * np.maximum(n, 1)), 0.0)
        g = float((np.where(self.mask, D, 0) * om).sum())
        e = np.where(self.mask, D - g, 0.0) * om
        vp, vm, vh = (e.sum(0) ** 2).sum(), (e.sum(1) ** 2).sum(), (e ** 2).sum()
        v = max(vp + vm - vh, max(vp, vm))
        return g, math.sqrt(v)

    def avg_series(self, v):
        """Cross-predictor mean return per month (for Sharpe tests), months with >=1 active."""
        m = self.mask
        k = m.sum(1)
        ok = k > 0
        return (np.where(m, self.X[v], 0).sum(1)[ok] / k[ok]), ok

    def avg_u(self, v):
        m = self.mask
        k = m.sum(1)
        ok = k > 0
        return np.where(m, self.U[v], 0).sum(1)[ok] / k[ok]


def fill(panel, vi, t_idx, j, X, cost=0.0):
    x = X - cost
    panel.X[vi, t_idx, j] = x
    panel.U[vi, t_idx, j] = x - 0.5 * E.GAMMA * (x - x.mean()) ** 2


def q(a, p):
    return float(np.quantile(a, p))


def qg(a, lo=0.05, hi=0.95):
    """Interval of a grid-valued statistic that stays on grid points (referee minor 3)."""
    return [float(np.quantile(a, lo, method="lower")), float(np.quantile(a, hi, method="higher"))]


# ============================================================== within level
def run_within(weight: str, out: dict, series_dir):
    sd = E.signaldoc()
    cal = pd.read_csv(E.ROOT / "results" / "entropy_portfolio_2" / "calibration.csv", index_col=0)
    decs = E.cz_deciles(weight)
    names = [s for s in cal.index if s in decs]
    months = pd.period_range("1926-01", "2025-12", freq="M")
    pos = {p: i for i, p in enumerate(months)}
    Wl = E.level_weights(E.Z_DEC, LEVELS)
    ne_l = np.array([E.neff_ratio(w) for w in Wl])
    W_top = E.dial(E.Z_DEC)[0][-1]
    vnames = ([f"rule:{r}" for r in RULES] + [f"lvl:{lv}" for lv in LEVELS]
              + [f"d:{d}" for d in D_GRID] + [f"cost:{r}" for r in RULES])
    vix = {v: i for i, v in enumerate(vnames)}
    post = Panel(months, len(names), len(vnames))
    pre = Panel(months, len(names), len(vnames))
    ins = Panel(months, len(names), len(vnames))
    per = []
    for j, s in enumerate(names):
        r = sd.loc[s]
        dec = decs[s]
        a = pd.Period(f"{int(r.SampleStartYear)}-01", "M")
        b = pd.Period(f"{int(r.SampleEndYear)}-12", "M")
        pe = pd.Period(f"{int(r.Year)}-12", "M")
        Ris = dec.loc[(dec.index >= a) & (dec.index <= b)]
        mu, S = E.moments(Ris.values)
        f = E.unit_tilt(Ris.values, E.Z_DEC)
        bh, t = f.mean(), E.tstat(f)
        rw = {"R-pub": E.rule_within(E.Z_DEC, (1 - E.MP_HAIRCUT) * bh, S)[2],
              "R-believe": E.rule_within(E.Z_DEC, bh, S)[2],
              "R-JS": E.rule_within(E.Z_DEC, bh, S, c=E.c_js(t))[2],
              "R-pub32JS": E.rule_within(E.Z_DEC, (1 - E.MP_PUB_ONLY) * bh, S,
                                         c=E.c_js((1 - E.MP_PUB_ONLY) * t))[2],
              "top": W_top, "1/N": Wl[0]}
        Wd = np.array([E.rule_within(E.Z_DEC, (1 - d) * bh, S)[2] for d in D_GRID])
        for pn, win in ((ins, Ris), (pre, dec.loc[(dec.index > b) & (dec.index <= pe)]),
                        (post, dec.loc[dec.index > pe])):
            if len(win) == 0:
                continue
            ti = np.array([pos[p] for p in win.index])
            Rw = win.values
            pn.mask[ti, j] = True
            for rn, w in rw.items():
                fill(pn, vix[f"rule:{rn}"], ti, j, Rw @ w)
                cst = COST_MAX * (1 - E.neff_ratio(w)) / (1 - 0.104)
                fill(pn, vix[f"cost:{rn}"], ti, j, Rw @ w, cst)
            for k, lv in enumerate(LEVELS):
                fill(pn, vix[f"lvl:{lv}"], ti, j, Rw @ Wl[k])
            for k, d in enumerate(D_GRID):
                fill(pn, vix[f"d:{d}"], ti, j, Rw @ Wd[k])
        Rp = dec.loc[dec.index > pe].values
        mu_p, S_p = E.moments(Rp)
        ce_lv = E.ceq_curve(Wl, mu_p, S_p)
        per.append(dict(signal=s, t_is=t, year=int(r.Year), n_post=len(Rp),
                        ne_pub=E.neff_ratio(rw["R-pub"]), ne_believe=E.neff_ratio(rw["R-believe"]),
                        ne_opt_post=float(LEVELS[int(np.argmax(ce_lv))]),
                        ceq_gain_pub_pct=float((E.ceq_curve(rw["R-pub"][None], mu_p, S_p)[0]
                                                - ce_lv[0]) * 100)))
    for pn in (post, pre, ins):
        pn.finalize()
    per = pd.DataFrame(per).set_index("signal")
    per.to_csv(series_dir / "within_per_predictor.csv", float_format="%.6g")

    i1n = vix["rule:1/N"]
    res = {}
    # ---------- W2 (value), TOST, Sharpe tests
    Gp = post.G()
    bt = post.boot()
    def gain(v):
        i = vix[v]
        g, se = post.twoway(i, i1n)
        dist = bt[:, i] - bt[:, i1n]
        return dict(gain_pct=g * 100, se_pct=se * 100, z=g / se,
                    p_one_sided=float(stats.norm.sf(g / se)),
                    ci90_pct=[q(dist, 0.05) * 100, q(dist, 0.95) * 100])
    res["W2"] = {r: gain(f"rule:{r}") for r in RULES if r != "1/N"}
    res["W2_cost"] = {r: gain(f"cost:{r}") for r in RULES if r != "1/N"}
    ci = res["W2"]["R-pub"]["ci90_pct"]
    res["W2_TOST_equivalent_within_0.05pct"] = bool(ci[0] > -0.05 and ci[1] < 0.05)
    xr, _ = post.avg_series(vix["rule:R-pub"])
    xe, _ = post.avg_series(i1n)
    lw = L.lw_sharpe_test(xr, xe)
    res["W2_sharpe"] = dict(sr_rule=L.sharpe(xr), sr_1N=L.sharpe(xe),
                            jkm_p=L.jkm_test(xr, xe)[1], lw_sr_diff=lw[0], lw_p=lw[2])
    # ---------- W1 direction
    rs = stats.spearmanr(per.t_is, per.ne_opt_post)[0]
    rng = np.random.default_rng(E.SEED)
    perm = np.array([stats.spearmanr(rng.permutation(per.t_is.values), per.ne_opt_post)[0]
                     for _ in range(9999)])
    res["W1"] = dict(spearman=float(rs), p_one_sided=float((np.sum(perm <= rs) + 1) / 10000))
    # ---------- W3 pooled amount
    lv_idx = [vix[f"lvl:{lv}"] for lv in LEVELS]
    def pooled(pn, G, B):
        gl = G[lv_idx] - G[i1n]
        am = LEVELS[int(np.argmax(gl))]
        ams = LEVELS[np.argmax(B[:, lv_idx] - B[:, [i1n]], axis=1)] if B is not None else None
        return gl, am, ams
    gl_post, am_post, ams_post = pooled(post, Gp, bt)
    pred_med = float(per.ne_pub.median())
    pred_lv = float(LEVELS[int(np.argmin(np.abs(LEVELS - pred_med)))])
    ci_w3 = qg(ams_post)
    res["W3"] = dict(pooled_opt_level=float(am_post), ci90=ci_w3,
                     predicted_median_ne=pred_med, predicted_level=pred_lv,
                     inside=bool(ci_w3[0] <= pred_lv <= ci_w3[1]),
                     draw_distribution={str(lv): float(np.mean(ams_post == lv)) for lv in LEVELS})
    # ---------- W4 continuous loss
    lo = np.log(per.ne_opt_post)
    losses = {"R-pub": np.abs(lo - np.log(per.ne_pub)), "1/N": np.abs(lo),
              "R-believe": np.abs(lo - np.log(per.ne_believe)),
              "constant": np.abs(lo - math.log(pred_med))}
    bb = rng.integers(0, len(per), (B_BOOT, len(per)))
    res["W4"] = {k: dict(mean_abs_log_err=float(v.mean()),
                         diff_vs_Rpub_ci90=[q((v.values[bb] - losses["R-pub"].values[bb]).mean(1), .05),
                                            q((v.values[bb] - losses["R-pub"].values[bb]).mean(1), .95)])
                 for k, v in losses.items()}
    # ---------- publication: d*
    d_idx = [vix[f"d:{d}"] for d in D_GRID]
    Gd = Gp[d_idx] - Gp[i1n]
    dstar = float(D_GRID[int(np.argmax(Gd))])
    dstars = D_GRID[np.argmax(bt[:, d_idx], axis=1)]
    ci_d = qg(dstars)
    res["HP"] = dict(G_by_d_pct=dict(zip(map(str, D_GRID), (Gd * 100).tolist())), dstar=dstar,
                     ci90=ci_d, HP1_058_inside=bool(ci_d[0] <= 0.58 <= ci_d[1]),
                     HP2_excludes_0=bool(ci_d[0] > 0), share_draws_at_1=float(np.mean(dstars == 1.0)))
    # ---------- referee M1: value of the evidence = G(d=0.6) - G(d=1), d=1 = no-signal
    # minimum-variance point of the dial (not 1/N)
    for nm, (a_, b_) in {"no_signal_d1_vs_1N": ("d:1.0", "rule:1/N"),
                         "evidence_d060_vs_d1": ("d:0.6", "d:1.0")}.items():
        g, se = post.twoway(vix[a_], vix[b_])
        dist = bt[:, vix[a_]] - bt[:, vix[b_]]
        res[f"M1_{nm}"] = dict(gain_pct=g * 100, z=g / se, p_one_sided=float(stats.norm.sf(g / se)),
                               ci90_pct=[q(dist, .05) * 100, q(dist, .95) * 100],
                               share_draws_le0=float(np.mean(dist <= 0)))
    res["W2_boot_share_le0"] = float(np.mean(bt[:, vix["rule:R-pub"]] - bt[:, i1n] <= 0))
    res["W2_boot_sd_pct"] = float(np.std(bt[:, vix["rule:R-pub"]] - bt[:, i1n]) * 100)
    # ---------- referee M3: d* before publication; same-month publication contrast
    bpre = pre.boot()
    Gpre = pre.G()
    dpre = D_GRID[np.argmax(bpre[:, d_idx], axis=1)]
    res["M3_dstar_prepub_oos"] = dict(dstar=float(D_GRID[int(np.argmax(Gpre[d_idx]))]), ci90=qg(dpre))
    pm_ = post.mask.sum(1) > 0
    qm_ = pre.mask.sum(1) > 0
    both = pm_ & qm_
    hv = post.U[vix["d:0.6"]] - post.U[vix["d:0.0"]]
    hq = pre.U[vix["d:0.6"]] - pre.U[vix["d:0.0"]]
    diff = (np.where(post.mask, hv, 0).sum(1)[both] / post.mask.sum(1)[both]
            - np.where(pre.mask, hq, 0).sum(1)[both] / pre.mask.sum(1)[both])
    b_, se_ = L.newey_west_ols(diff, np.ones((len(diff), 1)), lags=12)
    res["M3_same_month_contrast"] = dict(
        what="mean over calendar months with both groups of [post-publication predictors' "
             "u(d=0.6)-u(d=0)] minus [pre-publication out-of-sample predictors' same]",
        months=int(both.sum()), mean_pct=float(b_[0] * 100), nw_t=float(b_[0] / se_[0]))
    late = np.array([r_ >= 2014 for r_ in per.year.values])
    if late.sum() >= 5:
        wj = late.astype(float)
        Gl_ = post.G(None, wj)
        res["M3_published_2014plus"] = dict(n=int(late.sum()),
                                            dstar=float(D_GRID[int(np.argmax(Gl_[d_idx]))]))
    post_months = np.array([p_.year for p_ in months])[:, None] * np.ones((1, post.J))
    res["M3_share_post_months_2005plus"] = float((post.mask & (post_months >= 2005)).sum()
                                                  / post.mask.sum())
    g, se = post.twoway(vix["d:0.6"], vix["d:0.0"])
    res["HP3"] = dict(G060_minus_G0_pct=g * 100, z=g / se)
    # ---------- before / after pooled curves
    gl_ins, am_ins, _ = pooled(ins, ins.G(), None)
    gl_pre, am_pre, _ = pooled(pre, pre.G(), None)
    res["before_after"] = dict(in_sample_opt_level=float(am_ins), pre_pub_oos_opt_level=float(am_pre),
                               post_pub_opt_level=float(am_post),
                               median_pred_believe=float(per.ne_believe.median()),
                               median_pred_pub=pred_med)
    res["pre_pub_oos_gain_Rpub_pct"] = float((pre.G()[vix["rule:R-pub"]] - pre.G()[i1n]) * 100)
    # ---------- SPA and PBO (post)
    dmat = np.column_stack([post.avg_u(vix[f"rule:{r}"]) - post.avg_u(i1n)
                            for r in RULES if r != "1/N"])
    res["SPA"] = L.spa_test(dmat)
    Rm = np.column_stack([post.avg_series(vix[v])[0] for v in vnames
                          if v.startswith("lvl:") or (v.startswith("rule:") and v != "rule:1/N")])
    res["PBO"] = L.pbo_cscv(Rm)
    res["n_predictors"] = len(names)
    res["post_predictor_months"] = int(post.mask.sum())
    curves = dict(levels=LEVELS.tolist(), ne_levels=ne_l.tolist(),
                  post_gain_pct=(gl_post * 100).tolist(), insample_gain_pct=(gl_ins * 100).tolist(),
                  prepub_gain_pct=(gl_pre * 100).tolist(),
                  post_gain_ci90_pct=[[q(bt[:, i] - bt[:, i1n], .05) * 100,
                                       q(bt[:, i] - bt[:, i1n], .95) * 100] for i in lv_idx])
    # by evidence tercile (Figure 1)
    per["tert"] = pd.qcut(per.t_is, 3, labels=["low", "mid", "high"])
    curves["tercile"] = {}
    for tname, g_ in per.groupby("tert"):
        wj = np.isin(np.array(names), g_.index).astype(float)
        Gt = post.G(None, wj)
        curves["tercile"][str(tname)] = dict(
            n=int(len(g_)), t_median=float(g_.t_is.median()),
            post_gain_pct=((Gt[lv_idx] - Gt[i1n]) * 100).tolist(),
            pred_median_ne_pub=float(g_.ne_pub.median()),
            pred_median_ne_believe=float(g_.ne_believe.median()),
            opt_level=float(LEVELS[int(np.argmax(Gt[lv_idx] - Gt[i1n]))]))
    out["within"] = res
    out["curves"] = curves


# ============================================================== across level
def run_across(weight: str, out: dict, series_dir):
    sd = E.signaldoc()
    decs = E.cz_deciles(weight)
    names = [s for s in decs if s in sd.index]
    LS = pd.DataFrame({s: decs[s][9] - decs[s][0] for s in names}).sort_index()
    months = LS.index
    pub = sd.loc[names, "Year"].astype(int).values
    tpub = sd.loc[names, "T-Stat"].astype(float)
    tpub = tpub.fillna(tpub.median()).values
    A = LS.values
    T, K = A.shape
    avail = np.isfinite(A)
    csum = np.nancumsum(np.nan_to_num(A), 0)
    csq = np.nancumsum(np.nan_to_num(A) ** 2, 0)
    cnt = np.cumsum(avail, 0)
    rows, f_hist, f_hist_p, levret = [], [], [], []
    w_prev = {}
    grid = E.BETA_GRID[::4]
    for ti in range(61, T):
        p = months[ti]
        win = slice(ti - 60, ti)
        elig = (pub < p.year) & avail[win].all(0) & avail[ti]
        n = cnt[ti - 1]
        if elig.sum() < 5:
            f_hist.append(np.nan); f_hist_p.append(np.nan)
            continue
        mean = csum[ti - 1] / np.maximum(n, 1)
        var = csq[ti - 1] / np.maximum(n, 1) - mean ** 2
        tst = mean / np.sqrt(np.maximum(var, 1e-12) / np.maximum(n, 1))
        idx = np.where(elig)[0]
        z = E.std_scores(tst[idx])
        zp = E.std_scores(tpub[idx])
        r = A[ti, idx]
        f_hist.append(float(z @ r / len(z)))
        f_hist_p.append(float(zp @ r / len(zp)))
        fh = np.array(f_hist[-121:-1])
        fhp = np.array(f_hist_p[-121:-1])
        if len(idx) < 20 or np.isnan(fh).any() or len(fh) < 120:
            continue
        Rw = A[win][:, idx]
        S, _ = L.lw_identity(Rw)
        mubar = float(Rw.mean())
        W, m, ne = E.dial(z, grid)
        var_g = np.einsum("gi,ij,gj->g", W, S, W)
        def pick(bh, c, Wm=W, mm=m, vv=var_g, nee=ne):
            sr = (mubar + c * bh * mm) / np.sqrt(vv)
            j = int(np.argmax(sr))
            return (Wm[0], 1.0) if sr[j] <= 0 else (Wm[j], float(nee[j]))
        w1, ne1 = pick(fh.mean(), E.c_js(E.tstat(fh)))
        w2, ne2 = pick(fh.mean(), 1.0 if fh.mean() > 0 else 0.0)
        Wp, mp_, nep = E.dial(zp, grid)
        vp = np.einsum("gi,ij,gj->g", Wp, S, Wp)
        w3, ne3 = pick(fhp.mean(), E.c_js(E.tstat(fhp)), Wp, mp_, vp, nep)
        wl = E.level_weights(z, LEVELS)
        rec = dict(month=str(p), K=len(idx), ew=float(r.mean()), R1=float(w1 @ r),
                   R2=float(w2 @ r), pubT=float(w3 @ r), ne_R1=ne1, ne_R2=ne2, ne_pubT=ne3,
                   c_R1=E.c_js(E.tstat(fh)), t_f=E.tstat(fh),
                   ic=float(stats.spearmanr(z, r)[0]))
        for k, lv in enumerate(LEVELS):
            rec[f"L{lv}"] = float(wl[k] @ r)
        names_i = [names[i] for i in idx]
        for key, w in (("R1", w1), ("ew", np.full(len(idx), 1 / len(idx)))):
            prev = w_prev.get(key, {})
            cur = dict(zip(names_i, w))
            rec[f"to_{key}"] = sum(abs(cur.get(k_, 0) - prev.get(k_, 0)) for k_ in set(cur) | set(prev))
            w_prev[key] = cur
        rows.append(rec)
    df = pd.DataFrame(rows).set_index("month")
    df.to_csv(series_dir / "across_monthly.csv", float_format="%.6g")
    res = dict(start=df.index[0], end=df.index[-1], months=len(df),
               K_mean=float(df.K.mean()), K_first=int(df.K.iloc[0]), K_last=int(df.K.iloc[-1]))
    ew = df.ew.values
    def sr_test(x):
        x = np.asarray(x)
        diff_boot = []
        rng = np.random.default_rng(E.SEED)
        Tn = len(x)
        for _ in range(B_BOOT):
            st = rng.integers(0, Tn, math.ceil(Tn / 12))
            ii = np.concatenate([(np.arange(s_, s_ + 12) % Tn) for s_ in st])[:Tn]
            diff_boot.append(L.sharpe(x[ii]) - L.sharpe(ew[ii]))
        lw = L.lw_sharpe_test(x, ew)
        return dict(sr=L.sharpe(x), sr_1N=L.sharpe(ew), sr_diff=L.sharpe(x) - L.sharpe(ew),
                    jkm_z=L.jkm_test(x, ew)[0], jkm_p_two=L.jkm_test(x, ew)[1],
                    jkm_p_one=float(stats.norm.sf(L.jkm_test(x, ew)[0])),
                    lw_p_two=lw[2],
                    lw_p_one=float(lw[2] / 2 if lw[0] > 0 else 1 - lw[2] / 2),
                    ci90=[q(diff_boot, 0.05), q(diff_boot, 0.95)],
                    tost_equiv_0_03=bool(q(diff_boot, 0.05) > -0.03 and q(diff_boot, 0.95) < 0.03))
    res["A1"] = {k: sr_test(df[k].values) for k in ("R1", "R2", "pubT")}
    ew_gross = ew
    ew = ew_gross - 0.001 * df.to_ew.values          # referee minor 4: net benchmark
    res["A1_cost"] = sr_test(df.R1.values - 0.001 * df.to_R1.values) | dict(
        sr_1N_net=L.sharpe(ew))
    ew = ew_gross
    # A2: ex-post best fixed level
    srl = np.array([L.sharpe(df[f"L{lv}"].values) for lv in LEVELS])
    rng = np.random.default_rng(E.SEED)
    Tn = len(df)
    Lm = df[[f"L{lv}" for lv in LEVELS]].values
    ams = []
    for _ in range(B_BOOT):
        st = rng.integers(0, Tn, math.ceil(Tn / 12))
        ii = np.concatenate([(np.arange(s_, s_ + 12) % Tn) for s_ in st])[:Tn]
        X = Lm[ii]
        ams.append(LEVELS[int(np.argmax(X.mean(0) / X.std(0, ddof=1)))])
    pred = float(df.ne_R1.mean())
    pred_lv = float(LEVELS[int(np.argmin(np.abs(LEVELS - pred)))])
    # A2 AS REGISTERED (referee M2): interval around the mean predicted level (12-month blocks);
    # pass if the ex-post best fixed level lies inside it.
    rng = np.random.default_rng(E.SEED)
    nev = df.ne_R1.values
    pm = []
    for _ in range(B_BOOT):
        st = rng.integers(0, Tn, math.ceil(Tn / 12))
        ii = np.concatenate([(np.arange(s_, s_ + 12) % Tn) for s_ in st])[:Tn]
        pm.append(nev[ii].mean())
    best = float(LEVELS[int(np.argmax(srl))])
    ci_pred = [q(pm, 0.05), q(pm, 0.95)]
    res["A2"] = dict(sr_by_level=dict(zip(map(str, LEVELS), srl.tolist())), best_level=best,
                     mean_pred_ne_R1=pred, ci90_mean_pred=ci_pred,
                     inside=bool(ci_pred[0] <= best <= ci_pred[1]),
                     share_months_R1_at_1N=float((df.ne_R1 > 0.999).mean()),
                     share_months_c_zero=float((df.c_R1 <= 0).mean()),
                     reverse_version=dict(ci90_best_level=qg(np.array(ams)), predicted_level=pred_lv,
                                          inside=bool(qg(np.array(ams))[0] <= pred_lv
                                                      <= qg(np.array(ams))[1])))
    ic = df.ic.values
    nw = L.newey_west_ols(ic, np.ones((len(ic), 1)), lags=12)
    res["A3"] = dict(mean_ic=float(ic.mean()), nw=[float(np.ravel(v)[0]) for v in nw[:2]]
                     if isinstance(nw, tuple) else nw, mean_c_R1=float(df.c_R1.mean()),
                     mean_t_f=float(df.t_f.mean()))
    vol = ew.std()
    dmat = np.column_stack([df[k].values * vol / df[k].std() - ew for k in ("R1", "R2", "pubT")])
    spa = L.spa_test(dmat)
    res["SPA"] = list(spa) if isinstance(spa, tuple) else spa
    res["PBO"] = L.pbo_cscv(np.column_stack([Lm, df[["R1", "R2", "pubT"]].values]))
    # sub-period (descriptive): before / after 2005
    for nm, sl in (("to2004", df.index < "2005-01"), ("from2005", df.index >= "2005-01")):
        if sl.sum() > 24:
            res[f"sub_{nm}"] = dict(sr_R1=L.sharpe(df.R1[sl]), sr_1N=L.sharpe(df.ew[sl]),
                                    mean_ne_R1=float(df.ne_R1[sl].mean()), months=int(sl.sum()))
    out["across"] = res


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weight", default="VW")
    ap.add_argument("--skip-across", action="store_true")
    a = ap.parse_args()
    d = E.ROOT / "results" / "entropy_portfolio_2" / ("us" if a.weight == "VW" else f"us_{a.weight}")
    d.mkdir(parents=True, exist_ok=True)
    out = dict(weight=a.weight, commit=os.popen("git rev-parse HEAD").read().strip())
    run_within(a.weight, out, d)
    print("within done", flush=True)
    (d / "summary.json").write_text(json.dumps(jsonable(out), indent=1, default=str))
    if not a.skip_across:
        run_across(a.weight, out, d)
        print("across done", flush=True)
    (d / "summary.json").write_text(json.dumps(jsonable(out), indent=1, default=str))


if __name__ == "__main__":
    main()

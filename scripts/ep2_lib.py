"""Paper 3 stage 2 shared library: one evidence-matched diversification rule at two levels.

The rule (THEORY.md §10–§12):
    assets k = 1..K with excess returns r, a score z (mean 0, variance 1 across assets),
    the maximum-entropy (Gibbs) dial w(beta) ∝ exp(beta z), the unit tilt f = z'r / K.
    Under the linear model E[r_k] = mubar + b z_k we have b = E[f] and
    E[w(beta)'r] = mubar + b m(beta), m(beta) = w(beta)'z.
    The investor acts on c * b_hat, with c the knowledge share, and picks
        within a strategy (fully invested, long-only):  beta* = argmax  c b m - (gamma/2) w'S w
        across strategies (zero-cost, free leverage):    beta* = argmax (mubar + c b m) / sqrt(w'S w)
    and holds N_eff* = exp(H(w(beta*))).
    The second objective is the first with leverage chosen optimally (utility SR^2 / 2 gamma).

Data loaders read the git-ignored raw files written by ep2_download.py.
Reuses ep_lib (paper 3) for normal scores, Ledoit-Wolf, Sharpe tests, SPA and PBO.
"""
from __future__ import annotations

import io
import math
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

import ep_lib as L

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data_raw" / "entropy_portfolio_2"
SEED = 20261128
GAMMA = 2.5                      # within-strategy risk aversion (paper 3, Black-Litterman)
BETA_GRID = np.linspace(0.0, 8.0, 1601)
MP_HAIRCUT = 0.58                # McLean-Pontiff (2016): post-publication vs in-sample decline
MP_PUB_ONLY = 0.32               # their publication effect net of statistical bias
K_DEC = 10


def std_scores(x: np.ndarray) -> np.ndarray:
    """Normal scores rescaled to mean 0, variance 1 (population) across assets."""
    z = L.normal_scores(np.asarray(x, float))
    return (z - z.mean()) / z.std()


Z_DEC = std_scores(np.arange(K_DEC))   # decile 10 is the long side in CZ files


# ============================================================================ data
def signaldoc() -> pd.DataFrame:
    sd = pd.read_csv(RAW / "cz" / "SignalDoc.csv")
    sd = sd[sd["Cat.Signal"] == "Predictor"].set_index("Acronym")
    return sd[["Year", "SampleStartYear", "SampleEndYear", "T-Stat", "Return", "Sign",
               "Cat.Data", "Cat.Economic", "Stock Weight", "LS Quantile", "Journal"]]


def ff_rf() -> pd.Series:
    """Monthly risk-free rate (decimal), PeriodIndex."""
    z = zipfile.ZipFile(RAW / "ff" / "F-F_Research_Data_Factors_CSV.zip")
    txt = z.read(z.namelist()[0]).decode("latin1").splitlines()
    rows = []
    for line in txt:
        parts = [p.strip() for p in line.split(",")]
        if len(parts) >= 5 and len(parts[0]) == 6 and parts[0].isdigit():
            rows.append((parts[0], float(parts[4])))
        elif rows and (len(parts) < 2 or not parts[0].isdigit()):
            break
    s = pd.Series({pd.Period(f"{a[:4]}-{a[4:]}", "M"): v / 100 for a, v in rows})
    return s.sort_index()


def cz_deciles(weight: str = "VW") -> dict[str, pd.DataFrame]:
    """Decile EXCESS returns (decimal) per predictor: DataFrame index Period('M'), cols 0..9."""
    fn = {"VW": "PredictorAltPorts_DecilesVW.parquet",
          "OP": "PredictorAltPorts_Deciles.parquet"}[weight]
    d = pd.read_parquet(RAW / "cz" / fn, columns=["signalname", "port", "date", "ret"])
    d = d[d.port != "LS"]
    d["p"] = pd.to_datetime(d.date).dt.to_period("M")
    rf = ff_rf()
    out = {}
    for s, g in d.groupby("signalname"):
        w = g.pivot_table(index="p", columns="port", values="ret").sort_index() / 100.0
        cols = [f"{k:02d}" for k in range(1, 11)]
        if not set(cols) <= set(w.columns):
            continue                      # few-valued signal without ten deciles
        w = w[cols]
        w.columns = range(10)
        w = w.dropna(how="any")
        w = w.sub(rf.reindex(w.index), axis=0).dropna()
        out[s] = w
    return out


def jkp_factors(region: str) -> pd.DataFrame:
    """JKP monthly capped-VW long-short factor returns (decimal), wide: Period x factor."""
    fn = RAW / "jkp" / f"{region}_all_factors_monthly_vw_cap.zip"
    z = zipfile.ZipFile(fn)
    d = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), usecols=["name", "date", "ret"])
    d["p"] = pd.to_datetime(d.date).dt.to_period("M")
    return d.pivot_table(index="p", columns="name", values="ret").sort_index()


# ============================================================================ the dial
def dial(z: np.ndarray, grid: np.ndarray = BETA_GRID):
    """Gibbs weights on a beta grid. Returns W (G x K), m (G), ne (G, N_eff / K)."""
    A = grid[:, None] * z[None, :]
    A = A - A.max(1, keepdims=True)
    W = np.exp(A)
    W /= W.sum(1, keepdims=True)
    m = W @ z
    with np.errstate(divide="ignore", invalid="ignore"):
        H = -(np.where(W > 0, W * np.log(W), 0.0)).sum(1)
    return W, m, np.exp(H) / len(z)


def level_weights(z: np.ndarray, levels) -> np.ndarray:
    """Gibbs weights at fixed N_eff/K levels (1 = 1/N). Returns (len(levels), K)."""
    W, m, ne = dial(z)
    out = []
    for lv in levels:
        if lv >= 1.0:
            out.append(np.full(len(z), 1.0 / len(z)))
            continue
        j = int(np.argmin(np.abs(ne - lv)))
        out.append(W[j])
    return np.array(out)


def tstat(x: np.ndarray) -> float:
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) < 3 or x.std(ddof=1) == 0:
        return 0.0
    return float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x))))


def c_js(t: float) -> float:
    """Positive-part James-Stein knowledge share (THEORY eq. 3.3, large T)."""
    return 0.0 if t <= 1.0 else 1.0 - 1.0 / (t * t)


def rule_within(z, b_hat, S, c=1.0, gamma=GAMMA):
    """Within-strategy rule: argmax_beta c b m(beta) - gamma/2 w'Sw. Returns (beta, ne, W row)."""
    W, m, ne = dial(z)
    var = np.einsum("gi,ij,gj->g", W, S, W)
    U = c * b_hat * m - 0.5 * gamma * var
    j = int(np.argmax(U))
    return float(BETA_GRID[j]), float(ne[j]), W[j]


def rule_across(z, mubar, b_hat, S, c=1.0):
    """Across-strategy rule: argmax_beta (mubar + c b m) / sqrt(w'Sw); 1/N if no positive SR."""
    W, m, ne = dial(z)
    var = np.einsum("gi,ij,gj->g", W, S, W)
    sr = (mubar + c * b_hat * m) / np.sqrt(np.maximum(var, 1e-18))
    j = int(np.argmax(sr))
    if not np.isfinite(sr[j]) or sr[j] <= 0:
        return 0.0, 1.0, W[0]
    return float(BETA_GRID[j]), float(ne[j]), W[j]


def ceq_curve(W: np.ndarray, mu: np.ndarray, S: np.ndarray, gamma=GAMMA) -> np.ndarray:
    """Realised CEQ (per month) of constant-mix weights W (G x K) from window moments."""
    return W @ mu - 0.5 * gamma * np.einsum("gi,ij,gj->g", W, S, W)


def moments(R: np.ndarray):
    """Sample mean and MLE covariance (CEQ convention, paper 3)."""
    mu = R.mean(0)
    X = R - mu
    return mu, X.T @ X / len(R)


def unit_tilt(R: np.ndarray, z: np.ndarray) -> np.ndarray:
    return R @ z / len(z)


def neff_ratio(w) -> float:
    return L.neff_shannon(w) / len(w)

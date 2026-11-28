"""Paper 3 stage 2: traceability. Every headline number in NOTE_2, PROPOSAL_2 and MEETING_BRIEF
is recomputed from results/entropy_portfolio_2/ and checked against the text.

Each check: (document, literal text that must appear, value from the results, how it is printed).
A check passes when the printed value occurs inside the literal text AND the text occurs in the
document. Run:  ~/.venvs/strategyhub/bin/python scripts/ep2_traceability.py
Writes results/entropy_portfolio_2/traceability.json; exit code 1 if any check fails.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results" / "entropy_portfolio_2"
DOC = ROOT / "docs" / "entropy_portfolio"


def load():
    us = json.loads((RES / "us" / "summary.json").read_text())
    op = json.loads((RES / "us_OP" / "summary.json").read_text())
    cal = json.loads((RES / "calibration.json").read_text())
    pw = json.loads((RES / "power.json").read_text())
    bs = json.loads((RES / "blindspot_posthoc.json").read_text())
    return us, op, cal, pw, bs


def _r(x, k):
    """Conventional half-up rounding (binary floats like 0.745 otherwise round down);
    negative numbers are printed with the typographic minus used in the documents."""
    from decimal import Decimal, ROUND_HALF_UP
    q = Decimal(repr(float(x) + (1e-12 if x >= 0 else -1e-12))).quantize(
        Decimal(1).scaleb(-k), rounding=ROUND_HALF_UP)
    return f"{q:.{k}f}".replace("-", "−")


def f2(x):
    return _r(x, 2)


def f3(x):
    return _r(x, 3)


def bp1(x):          # %/month -> bp/month, one decimal
    return _r(x * 100, 1)


def checks(us, op, cal, pw, bs):
    w, a, c = us["within"], us["across"], us["curves"]
    wo = op["within"]
    hp = w["HP"]
    out = []

    def add(doc, text, val, fmt):
        out.append((doc, text, val, fmt))
    N, P, M, T = "NOTE_2.md", "PROPOSAL_2.md", "MEETING_BRIEF.md", "THEORY.md"
    # ---- publication shift
    for d in (N, M):
        add(d, f"{hp['dstar']:.2f}", hp["dstar"], f2)
    add(P, "**75% (90% interval 40–100%)**", hp["dstar"] * 100, lambda v: f"{v:.0f}")
    add(P, "**75% (90% interval 40–100%)**", hp["ci90"][0] * 100, lambda v: f"{v:.0f}")
    add(N, "0.75 (90% interval 0.40–1.00)", hp["ci90"][0], f2)
    add(N, "0.75 (90% interval 0.40–1.00)", hp["ci90"][1], f2)
    add(N, "(0.75, interval 0.50–0.85)", wo["HP"]["ci90"][0], f2)
    add(N, "(0.75, interval 0.50–0.85)", wo["HP"]["ci90"][1], f2)
    add(N, "z = 1.72", w["HP3"]["z"], f2)
    # before/after levels
    ba = w["before_after"]
    add(N, "0.4 of N in the papers' own samples", ba["in_sample_opt_level"], lambda v: f"{v:.1f}")
    add(N, "0.6 after the samples but before publication", ba["pre_pub_oos_opt_level"],
        lambda v: f"{v:.1f}")
    add(N, "0.8 after publication", ba["post_pub_opt_level"], lambda v: f"{v:.1f}")
    add(N, "0.31 believing the paper and 0.67 after", ba["median_pred_believe"], f2)
    add(N, "0.31 believing the paper and 0.67 after", ba["median_pred_pub"], f2)
    add(P, "**4 of 10** in the papers' own samples", ba["in_sample_opt_level"] * 10,
        lambda v: f"{v:.0f}")
    add(P, "**8** after publication", ba["post_pub_opt_level"] * 10, lambda v: f"{v:.0f}")
    add(P, "**3** if you believe the paper", ba["median_pred_believe"] * 10, lambda v: f"{v:.0f}")
    add(P, "**7** after the 58% decay", ba["median_pred_pub"] * 10, lambda v: f"{v:.0f}")
    # ---- W2
    r = w["W2"]["R-pub"]
    add(N, "+2.7 bp a month", r["gain_pct"], bp1)
    add(P, "2.7 basis points a month", r["gain_pct"], bp1)
    add(M, "2.7 bp/month", r["gain_pct"], bp1)
    add(N, "(z = 1.63, one-sided p = 0.052", r["z"], f2)
    add(N, "(z = 1.63, one-sided p = 0.052", r["p_one_sided"], f3)
    add(P, "p = 0.052", r["p_one_sided"], f3)
    add(N, "Ledoit–Wolf p = 0.001", w["W2_sharpe"]["lw_p"], f3)
    add(N, "−0.1 bp", w["W2"]["R-believe"]["gain_pct"], bp1)
    add(N, "+0.039%/month, z = 1.88", wo["W2"]["R-pub"]["z"], f2)
    add(N, "0.157 vs 0.146 monthly", w["W2_sharpe"]["sr_rule"], f3)
    add(N, "0.157 vs 0.146 monthly", w["W2_sharpe"]["sr_1N"], f3)
    add(N, "R-pub is −0.014", w["W2_cost"]["R-pub"]["gain_pct"], f3)
    add(N, "+0.086%/month", w["pre_pub_oos_gain_Rpub_pct"], f3)
    # ---- W1, W3, W4
    add(N, "Spearman correlation is +0.01", w["W1"]["spearman"], f2)
    add(N, "+0.012, p = 0.56", w["W1"]["p_one_sided"], f2)
    add(N, "best 0.8 [0.7, 0.9]; predicted 0.67", w["W3"]["predicted_median_ne"], f2)
    add(N, "mean absolute log error (0.71)", w["W4"]["R-pub"]["mean_abs_log_err"], f2)
    add(N, "\"always 1/N\" (0.65)", w["W4"]["1/N"]["mean_abs_log_err"], f2)
    add(N, "\"one constant level\" (0.63)", w["W4"]["constant"]["mean_abs_log_err"], f2)
    add(N, "believing the paper (1.00)", w["W4"]["R-believe"]["mean_abs_log_err"], f2)
    add(N, "consistent p = 0.014", w["SPA"]["p_consistent"], f3)
    add(N, "| 0.49 |", w["PBO"][0] if isinstance(w["PBO"], list) else w["PBO"]["pbo"], f2)
    # ---- across
    a1 = a["A1"]["R1"]
    add(N, "0.254 vs 0.195 monthly", a1["sr"], f3)
    add(N, "0.254 vs 0.195 monthly", a1["sr_1N"], f3)
    add(N, "one-sided JKM p = 0.12", a1["jkm_p_one"], f2)
    add(P, "(p = 0.12)", a1["jkm_p_one"], f2)
    add(N, "0.041, NW t = 5.1", a["A3"]["mean_ic"], f3)
    add(N, "0.041, NW t = 5.1", a["A3"]["nw"][0] / a["A3"]["nw"][1], lambda v: f"{v:.1f}")
    add(N, "1/N in 37% of months", a["A2"]["share_months_R1_at_1N"] * 100, lambda v: f"{v:.0f}")
    add(N, "c = 0.55", a["A3"]["mean_c_R1"], f2)
    add(N, "predicted mean 0.79", a["A2"]["mean_pred_ne_R1"], f2)
    add(N, "JKM one-sided p = 0.076", a["A1"]["R2"]["jkm_p_one"], f3)
    add(N, "| 1997–2004 | 0.37 | 0.25 | 0.55 |", a["sub_to2004"]["sr_R1"], f2)
    add(N, "| 2005–2025 | 0.21 | 0.18 | 0.88 |", a["sub_from2005"]["mean_ne_R1"], f2)
    add(N, "(348 months)", a["months"], lambda v: f"{v:d}")
    add(N, f"{w['post_predictor_months']:,} predictor-months", w["post_predictor_months"],
        lambda v: f"{v:,}")
    # ---- theory / calibration / power
    add(T, "0.31·K to 0.67·K", cal["ne_pre"]["0.5"], f2)
    add(T, "0.31·K to 0.67·K", cal["ne_post"]["0.5"], f2)
    add(T, "mean log change is **+0.54**", cal["mean_log_shift_pub"], f2)
    add(T, "+0.29** | | **+0.11**", bs["mean_gap_theory"], f2)
    add(T, "+0.29** | | **+0.11**", bs["mean_gap_hybrid"], f2)
    wp = {(x["d_true"], x["rho"]): x for x in pw["within"]}
    add(T, "| 0.75 / 0.79 |", wp[(0.58, 0.2)]["power_spearman_direction"], f2)
    add(T, "| 0.94 / 0.87 |", wp[(0.58, 0.4)]["power_rule_beats_1N"], f2)
    ap = {x["ic"]: x for x in pw["across"]}
    add(T, "| 0.05 (size) | 0.15 | 0.63 | 0.95 | 1.00 |", ap[0.02]["power_one_sided"], f2)
    return out


def main():
    us, op, cal, pw, bs = load()
    docs = {}
    rows, bad = [], 0
    for doc, text, val, fmt in checks(us, op, cal, pw, bs):
        body = docs.setdefault(doc, " ".join((DOC / doc).read_text().split()))
        printed = fmt(val)
        ok_text = " ".join(text.split()) in body
        ok_val = printed in text
        ok = ok_text and ok_val
        bad += not ok
        rows.append(dict(doc=doc, text=text, value=printed, text_found=ok_text,
                         value_in_text=ok_val, ok=ok))
        if not ok:
            print(f"FAIL {doc}: '{text}' (computed {printed}; text found {ok_text})")
    (RES / "traceability.json").write_text(json.dumps(dict(n=len(rows), failed=bad,
                                                            checks=rows), indent=1))
    print(f"{len(rows) - bad}/{len(rows)} checks pass")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()

"""Paper 3 stage 2, Phase 1: download the free raw data and record provenance.

Sources (all public, no login):
  1. Chen & Zimmermann, Open Source Asset Pricing, Data Release 2026.10 (Hugging Face
     dataset OpenSourceAP/CrossSection, branch Data-Release-2026.10; data to Dec 2025).
  2. Jensen, Kelly & Pedersen Global Factor Data (data.jkpfactors.com public bucket),
     monthly capped-value-weight factor returns: USA (primary), India, world ex-US,
     developed, emerging (replication / geographic holdout).
  3. Kenneth French data library (cross-check).

Raw files go to data_raw/entropy_portfolio_2/ (git-ignored). This script writes
results/entropy_portfolio_2/DATA.md with URL, download date, size and SHA-256 per file.
Re-running skips files already present (it re-hashes them).

Usage:  ~/.venvs/strategyhub/bin/python scripts/ep2_download.py
"""
from __future__ import annotations

import datetime as dt
import hashlib
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data_raw" / "entropy_portfolio_2"
OUT = ROOT / "results" / "entropy_portfolio_2"

HF = "https://huggingface.co/datasets/OpenSourceAP/CrossSection/resolve/Data-Release-2026.10/"
JKP = "https://data.jkpfactors.com/public/"
FF = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"


def jkp_factor(region: str, weight: str = "vw_cap") -> str:
    return JKP + f"%5B{region}%5D_%5Ball_factors%5D_%5Bmonthly%5D_%5B{weight}%5D.zip"


FILES = [
    # (local name, url, note)
    ("cz/SignalDoc.csv", HF + "SignalDoc.csv", "CZ signal documentation (publication year, sample, sign)"),
    ("cz/ReleaseNotes_2026.10.md", HF + "Release%20Notes%202026.10.md", "CZ release notes"),
    ("cz/PredictorPortsFull.parquet", HF + "Portfolios/Full%20Sets%20OP/PredictorPortsFull.parquet",
     "CZ original-paper portfolios (all quantiles + LS), monthly"),
    ("cz/PredictorLSretWide.parquet", HF + "Portfolios/Full%20Sets%20OP/PredictorLSretWide.parquet",
     "CZ long-short returns, wide"),
    ("cz/PredictorAltPorts_Deciles.parquet",
     HF + "Portfolios/Full%20Sets%20Alt/PredictorAltPorts_Deciles.parquet",
     "CZ decile portfolios for every predictor (OP weighting)"),
    ("cz/PredictorAltPorts_DecilesVW.parquet",
     HF + "Portfolios/Full%20Sets%20Alt/PredictorAltPorts_DecilesVW.parquet",
     "CZ decile portfolios, value-weighted"),
    ("jkp/usa_all_factors_monthly_vw_cap.zip", jkp_factor("usa"), "JKP USA factors, capped VW"),
    ("jkp/ind_all_factors_monthly_vw_cap.zip", jkp_factor("ind"), "JKP India factors, capped VW"),
    ("jkp/world_ex_us_all_factors_monthly_vw_cap.zip", jkp_factor("world_ex_us"),
     "JKP world ex-US factors, capped VW"),
    ("jkp/developed_all_factors_monthly_vw_cap.zip", jkp_factor("developed"),
     "JKP developed-market factors, capped VW"),
    ("jkp/emerging_all_factors_monthly_vw_cap.zip", jkp_factor("emerging"),
     "JKP emerging-market factors, capped VW"),
    ("jkp/factor_details.xlsx",
     "https://raw.githubusercontent.com/bkelly-lab/jkp-data/main/src/jkp/data/resources/factor_details.xlsx",
     "JKP factor details (citation year, in-sample period, direction)"),
    ("jkp/Documentation.pdf", "https://data.jkpfactors.com/documents/Documentation.pdf",
     "JKP documentation"),
    ("jkp/usa_portfolios_monthly_vw_cap.zip", JKP + "portfolios/%5Busa%5D_%5Ball_factors%5D_%5Bmonthly%5D_%5Bvw_cap%5D.zip",
     "JKP USA tercile portfolios per factor, capped VW"),
    ("jkp/ind_portfolios_monthly_vw_cap.zip", JKP + "portfolios/%5Bind%5D_%5Ball_factors%5D_%5Bmonthly%5D_%5Bvw_cap%5D.zip",
     "JKP India tercile portfolios per factor, capped VW"),
    ("jkp/world_ex_us_portfolios_monthly_vw_cap.zip", JKP + "portfolios/%5Bworld_ex_us%5D_%5Ball_factors%5D_%5Bmonthly%5D_%5Bvw_cap%5D.zip",
     "JKP world ex-US tercile portfolios per factor, capped VW"),
    ("jkp/developed_portfolios_monthly_vw_cap.zip", JKP + "portfolios/%5Bdeveloped%5D_%5Ball_factors%5D_%5Bmonthly%5D_%5Bvw_cap%5D.zip",
     "JKP developed tercile portfolios, capped VW"),
    ("jkp/emerging_portfolios_monthly_vw_cap.zip", JKP + "portfolios/%5Bemerging%5D_%5Ball_factors%5D_%5Bmonthly%5D_%5Bvw_cap%5D.zip",
     "JKP emerging tercile portfolios, capped VW"),
    ("ff/F-F_Research_Data_Factors_CSV.zip", FF + "F-F_Research_Data_Factors_CSV.zip", "FF3 + RF"),
    ("ff/F-F_Momentum_Factor_CSV.zip", FF + "F-F_Momentum_Factor_CSV.zip", "UMD"),
    ("ff/10_Portfolios_Prior_12_2_CSV.zip", FF + "10_Portfolios_Prior_12_2_CSV.zip",
     "momentum deciles"),
    ("ff/49_Industry_Portfolios_CSV.zip", FF + "49_Industry_Portfolios_CSV.zip", "49 industries"),
    ("ff/100_Portfolios_10x10_CSV.zip", FF + "100_Portfolios_10x10_CSV.zip",
     "100 size x book-to-market"),
    ("ff/Portfolios_Formed_on_BE-ME_CSV.zip", FF + "Portfolios_Formed_on_BE-ME_CSV.zip",
     "book-to-market deciles"),
]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url: str, dest: Path) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    r = subprocess.run(["curl", "-sSL", "--fail", "-m", "900", "-A", "research-download/1.0",
                        "-o", str(tmp), url])
    if r.returncode != 0 or not tmp.exists() or tmp.stat().st_size == 0:
        tmp.unlink(missing_ok=True)
        return False
    os.replace(tmp, dest)
    return True


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rows, failed = [], []
    for name, url, note in FILES:
        dest = RAW / name
        if not dest.exists():
            print("downloading", name, flush=True)
            ok = fetch(url, dest)
            if not ok:
                failed.append((name, url))
                print("  FAILED", url, flush=True)
                continue
            when = dt.date.today().isoformat()
        else:
            when = dt.date.fromtimestamp(dest.stat().st_mtime).isoformat()
        rows.append((name, url, when, dest.stat().st_size, sha256(dest), note))

    lines = [
        "# Data provenance: paper 3 stage 2",
        "",
        "*Written by `scripts/ep2_download.py`. Raw files live in the git-ignored",
        "`data_raw/entropy_portfolio_2/` and are not redistributed; re-run the script to fetch them.",
        "SHA-256 identifies the exact vintage used.*",
        "",
        "| File | Downloaded | Bytes | SHA-256 | What | URL |",
        "|---|---|---|---|---|---|",
    ]
    for name, url, when, size, h, note in rows:
        lines.append(f"| `{name}` | {when} | {size:,} | `{h[:16]}…` | {note} | {url} |")
    lines += ["", "Full hashes:", "", "```"]
    lines += [f"{h}  {name}" for name, _, _, _, h, _ in rows]
    lines += ["```", ""]
    lines += [
        "## Notes (checked 28 Nov 2026)",
        "",
        "- **Vintage deviation.** The brief named the October 2025 Chen–Zimmermann release (data to",
        "  Dec 2024). A newer release, October 2026 (data to Dec 2025, built from CRSP CIZ), is now the",
        "  current one and moved from Google Drive to Hugging Face. We use it; it is one more year of",
        "  data and the same predictor set (212 predictors, 114 placebos).",
        "- **Decile returns are published.** `PredictorAltPorts_Deciles.parquet` has deciles 01–10 and",
        "  LS for 179 of the 212 predictors (the rest are binary or few-valued signals, available only as",
        "  the original-paper quantiles in `PredictorPortsFull.parquet`). Returns are in percent per month.",
        "- **SignalDoc.csv** gives, per predictor: publication `Year`, `SampleStartYear`, `SampleEndYear`,",
        "  the original paper's `T-Stat` and `Return`, and the `Sign`.",
        "- **JKP** monthly capped-value-weight factor returns (decimals), 153 factors, USA 1926-01 to",
        "  2025-12; India, world ex-US, developed and emerging regional files from the same bucket.",
        "",
    ]
    if failed:
        lines += ["**Failed downloads:**", ""] + [f"- `{n}`: {u}" for n, u in failed] + [""]
    (OUT / "DATA.md").write_text("\n".join(lines))
    print(f"{len(rows)} ok, {len(failed)} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

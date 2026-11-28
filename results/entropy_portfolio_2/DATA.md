# Data provenance: paper 3 stage 2

*Written by `scripts/ep2_download.py`. Raw files live in the git-ignored
`data_raw/entropy_portfolio_2/` and are not redistributed; re-run the script to fetch them.
SHA-256 identifies the exact vintage used.*

| File | Downloaded | Bytes | SHA-256 | What | URL |
|---|---|---|---|---|---|
| `cz/SignalDoc.csv` | 2026-11-28 | 183,100 | `0ceb11020c2138c2…` | CZ signal documentation (publication year, sample, sign) | https://huggingface.co/datasets/OpenSourceAP/CrossSection/resolve/Data-Release-2026.10/SignalDoc.csv |
| `cz/ReleaseNotes_2026.10.md` | 2026-11-28 | 12,112 | `b349234f44b93df2…` | CZ release notes | https://huggingface.co/datasets/OpenSourceAP/CrossSection/resolve/Data-Release-2026.10/Release%20Notes%202026.10.md |
| `cz/PredictorPortsFull.parquet` | 2026-11-28 | 18,651,119 | `76599d94beab94cc…` | CZ original-paper portfolios (all quantiles + LS), monthly | https://huggingface.co/datasets/OpenSourceAP/CrossSection/resolve/Data-Release-2026.10/Portfolios/Full%20Sets%20OP/PredictorPortsFull.parquet |
| `cz/PredictorLSretWide.parquet` | 2026-11-28 | 1,439,671 | `fc01df25d4383153…` | CZ long-short returns, wide | https://huggingface.co/datasets/OpenSourceAP/CrossSection/resolve/Data-Release-2026.10/Portfolios/Full%20Sets%20OP/PredictorLSretWide.parquet |
| `cz/PredictorAltPorts_Deciles.parquet` | 2026-11-28 | 25,146,849 | `c24f03af39c28f6c…` | CZ decile portfolios for every predictor (OP weighting) | https://huggingface.co/datasets/OpenSourceAP/CrossSection/resolve/Data-Release-2026.10/Portfolios/Full%20Sets%20Alt/PredictorAltPorts_Deciles.parquet |
| `cz/PredictorAltPorts_DecilesVW.parquet` | 2026-11-28 | 25,651,817 | `95409cb1014d6b20…` | CZ decile portfolios, value-weighted | https://huggingface.co/datasets/OpenSourceAP/CrossSection/resolve/Data-Release-2026.10/Portfolios/Full%20Sets%20Alt/PredictorAltPorts_DecilesVW.parquet |
| `jkp/usa_all_factors_monthly_vw_cap.zip` | 2026-11-28 | 2,674,337 | `f766aa2c7db1f975…` | JKP USA factors, capped VW | https://data.jkpfactors.com/public/%5Busa%5D_%5Ball_factors%5D_%5Bmonthly%5D_%5Bvw_cap%5D.zip |
| `jkp/ind_all_factors_monthly_vw_cap.zip` | 2026-11-28 | 894,891 | `963ed9031f73f07b…` | JKP India factors, capped VW | https://data.jkpfactors.com/public/%5Bind%5D_%5Ball_factors%5D_%5Bmonthly%5D_%5Bvw_cap%5D.zip |
| `jkp/world_ex_us_all_factors_monthly_vw_cap.zip` | 2026-11-28 | 1,003,911 | `66e2ab44e33c1998…` | JKP world ex-US factors, capped VW | https://data.jkpfactors.com/public/%5Bworld_ex_us%5D_%5Ball_factors%5D_%5Bmonthly%5D_%5Bvw_cap%5D.zip |
| `jkp/developed_all_factors_monthly_vw_cap.zip` | 2026-11-28 | 960,335 | `3bf7460655b2a6ba…` | JKP developed-market factors, capped VW | https://data.jkpfactors.com/public/%5Bdeveloped%5D_%5Ball_factors%5D_%5Bmonthly%5D_%5Bvw_cap%5D.zip |
| `jkp/emerging_all_factors_monthly_vw_cap.zip` | 2026-11-28 | 834,302 | `cfd30cb46bf82121…` | JKP emerging-market factors, capped VW | https://data.jkpfactors.com/public/%5Bemerging%5D_%5Ball_factors%5D_%5Bmonthly%5D_%5Bvw_cap%5D.zip |
| `jkp/factor_details.xlsx` | 2026-11-28 | 40,330 | `4c579e4dcb93eed0…` | JKP factor details (citation year, in-sample period, direction) | https://raw.githubusercontent.com/bkelly-lab/jkp-data/main/src/jkp/data/resources/factor_details.xlsx |
| `jkp/Documentation.pdf` | 2026-11-28 | 644,240 | `141c9571f0044593…` | JKP documentation | https://data.jkpfactors.com/documents/Documentation.pdf |
| `jkp/usa_portfolios_monthly_vw_cap.zip` | 2026-11-28 | 6,902,503 | `fcbd6bdcaaa64b5e…` | JKP USA tercile portfolios per factor, capped VW | https://data.jkpfactors.com/public/portfolios/%5Busa%5D_%5Ball_factors%5D_%5Bmonthly%5D_%5Bvw_cap%5D.zip |
| `jkp/ind_portfolios_monthly_vw_cap.zip` | 2026-11-28 | 2,326,170 | `c530215dbfae8c2d…` | JKP India tercile portfolios per factor, capped VW | https://data.jkpfactors.com/public/portfolios/%5Bind%5D_%5Ball_factors%5D_%5Bmonthly%5D_%5Bvw_cap%5D.zip |
| `jkp/world_ex_us_portfolios_monthly_vw_cap.zip` | 2026-11-28 | 3,855,222 | `151381b942ad0237…` | JKP world ex-US tercile portfolios per factor, capped VW | https://data.jkpfactors.com/public/portfolios/%5Bworld_ex_us%5D_%5Ball_factors%5D_%5Bmonthly%5D_%5Bvw_cap%5D.zip |
| `jkp/developed_portfolios_monthly_vw_cap.zip` | 2026-11-28 | 3,804,382 | `0214c037f6216426…` | JKP developed tercile portfolios, capped VW | https://data.jkpfactors.com/public/portfolios/%5Bdeveloped%5D_%5Ball_factors%5D_%5Bmonthly%5D_%5Bvw_cap%5D.zip |
| `jkp/emerging_portfolios_monthly_vw_cap.zip` | 2026-11-28 | 3,079,997 | `5c7708c433339f48…` | JKP emerging tercile portfolios, capped VW | https://data.jkpfactors.com/public/portfolios/%5Bemerging%5D_%5Ball_factors%5D_%5Bmonthly%5D_%5Bvw_cap%5D.zip |
| `ff/F-F_Research_Data_Factors_CSV.zip` | 2026-11-28 | 13,078 | `b03d39e4bb253dda…` | FF3 + RF | https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_CSV.zip |
| `ff/F-F_Momentum_Factor_CSV.zip` | 2026-11-28 | 5,603 | `27ed60e5b2caa9ea…` | UMD | https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Momentum_Factor_CSV.zip |
| `ff/10_Portfolios_Prior_12_2_CSV.zip` | 2026-11-28 | 119,215 | `688467caa28578a8…` | momentum deciles | https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/10_Portfolios_Prior_12_2_CSV.zip |
| `ff/49_Industry_Portfolios_CSV.zip` | 2026-11-28 | 489,861 | `d1a3b0b9896e1e63…` | 49 industries | https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/49_Industry_Portfolios_CSV.zip |
| `ff/100_Portfolios_10x10_CSV.zip` | 2026-11-28 | 2,076,433 | `65cab7ceed23c8dc…` | 100 size x book-to-market | https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/100_Portfolios_10x10_CSV.zip |
| `ff/Portfolios_Formed_on_BE-ME_CSV.zip` | 2026-11-28 | 218,775 | `211a32e84a699216…` | book-to-market deciles | https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/Portfolios_Formed_on_BE-ME_CSV.zip |

Full hashes:

```
0ceb11020c2138c2477b732948beaac2e67ccaad8428753e3a79af2bb5ea0178  cz/SignalDoc.csv
b349234f44b93df298a8f883099a7d9c67bea59a790e1c114741b7be8d663e33  cz/ReleaseNotes_2026.10.md
76599d94beab94cc8973d8a126e8efbed98ee79f677738c55b2389f17387ba96  cz/PredictorPortsFull.parquet
fc01df25d4383153cb3ae9e0dd730cc34b6d15a5207abeff09f34beda45bca58  cz/PredictorLSretWide.parquet
c24f03af39c28f6ce81009a7a5b235a5c3f76032e718b84df0b6b6391efaed44  cz/PredictorAltPorts_Deciles.parquet
95409cb1014d6b20d5ddf0468e98baeb8fec68ef514bef0e777565eb884679a8  cz/PredictorAltPorts_DecilesVW.parquet
f766aa2c7db1f97594f79f9063275161b7038e936db9ea960eac6eb7ec27ca80  jkp/usa_all_factors_monthly_vw_cap.zip
963ed9031f73f07bfa2482655b04e36dedea5d775b4492b0e7fb3ddcfaceb5e3  jkp/ind_all_factors_monthly_vw_cap.zip
66e2ab44e33c1998a9a96125bb3d41d7a85d2c38c600b55baaaf1a747f15d7d0  jkp/world_ex_us_all_factors_monthly_vw_cap.zip
3bf7460655b2a6ba61acffa88cb35958812a58f1d2d5a0669d5626735768715c  jkp/developed_all_factors_monthly_vw_cap.zip
cfd30cb46bf82121fa7029a54fbad747b4a3498d05a55fc2c49ac24375ee29c8  jkp/emerging_all_factors_monthly_vw_cap.zip
4c579e4dcb93eed0897941d8f5f84e9cc784a2d3fc696be68a29a24e68206141  jkp/factor_details.xlsx
141c9571f00445937356328e22fd030e69dea4b68dea986f85dda6859ca3cc7d  jkp/Documentation.pdf
fcbd6bdcaaa64b5e1a8a9d38d07106a5f8bda379e84b2ef5964d1d302c15470a  jkp/usa_portfolios_monthly_vw_cap.zip
c530215dbfae8c2d535055fb5704b7c06986583ab3bede2da974fee88aa40706  jkp/ind_portfolios_monthly_vw_cap.zip
151381b942ad0237bbfcdf51084a560fb4d60ee602d661f754c198fb0f3e09ff  jkp/world_ex_us_portfolios_monthly_vw_cap.zip
0214c037f62164265a57d074d4e00c5872422429056c9c159f927f99ad1c0161  jkp/developed_portfolios_monthly_vw_cap.zip
5c7708c433339f486e94a9f95c1014b4e073fa768d1998284a50c4287a4e20a2  jkp/emerging_portfolios_monthly_vw_cap.zip
b03d39e4bb253dda0f14893db3b78e64b40b8d6549a0fc0fd4111dae84c98618  ff/F-F_Research_Data_Factors_CSV.zip
27ed60e5b2caa9ea334a261cddfa864a9926f6bf45e9677c95dfd835c5abb315  ff/F-F_Momentum_Factor_CSV.zip
688467caa28578a8dca70698537c4f03c406b246350b6f3e9c396e15e1e7964f  ff/10_Portfolios_Prior_12_2_CSV.zip
d1a3b0b9896e1e633ed2aa85e24ca144d7998f8ab2ff344e2379383ebeb7b836  ff/49_Industry_Portfolios_CSV.zip
65cab7ceed23c8dcb34376b0c4d5db6fbe5a5da5cc01c71a40eb5562279ee027  ff/100_Portfolios_10x10_CSV.zip
211a32e84a6992160317715076cb1b79ff067a4d9738e704678ddc63f29195de  ff/Portfolios_Formed_on_BE-ME_CSV.zip
```

## Notes (checked 28 Nov 2026)

- **Vintage deviation.** The brief named the October 2025 Chen–Zimmermann release (data to
  Dec 2024). A newer release, October 2026 (data to Dec 2025, built from CRSP CIZ), is now the
  current one and moved from Google Drive to Hugging Face. We use it; it is one more year of
  data and the same predictor set (212 predictors, 114 placebos).
- **Decile returns are published.** `PredictorAltPorts_Deciles.parquet` has deciles 01–10 and
  LS for 179 of the 212 predictors (the rest are binary or few-valued signals, available only as
  the original-paper quantiles in `PredictorPortsFull.parquet`). Returns are in percent per month.
- **SignalDoc.csv** gives, per predictor: publication `Year`, `SampleStartYear`, `SampleEndYear`,
  the original paper's `T-Stat` and `Return`, and the `Sign`.
- **JKP** monthly capped-value-weight factor returns (decimals), 153 factors, USA 1926-01 to
  2025-12; India, world ex-US, developed and emerging regional files from the same bucket.

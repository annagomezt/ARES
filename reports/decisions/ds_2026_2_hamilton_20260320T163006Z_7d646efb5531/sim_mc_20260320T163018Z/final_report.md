# ARES — Final Report (V2)

## Executive Summary
- Caso: season **2026**, round **2**, driver **hamilton**
- Modelo selecionado: **random_forest** (RMSE=0.293s, MAE=0.245s)
- Simulacao: **N=20000**, seed=42, alpha=0.35
- Recomendacao final: **S1_one_stop_optimized**
- Pit recomendado (1-stop otimizado): **Lap 24** (janela 11–45)
- Safety Car (assuncao): clear=0.00, nominal=0.12, high_sc=0.30 | dur=6 laps | +3.0s/lap
- Tyre plan (heuristica): start **MEDIUM**, stint2 **HARD**

---

## Dataset
- raw laps: 56 | raw pitstops: 1
- processing rows: 56 → 48 (pit=2, iqr=6, evt=0)

---

## Model (Temporal validation)
- Dummy: MAE=0.709, RMSE=0.739, R2=-32.143
- RandomForest: MAE=0.245, RMSE=0.293, R2=-1.689

---

## Tyre Advisor (Heuristica)
- Mode: auto_heuristic
- Start compound: **MEDIUM**
- Stint 2 compound: **HARD**
- Reference pit lap: 24
- Assumptions: Sem dados oficiais consistentes de composto por stint na fonte pública; recomendação heurística.
  - 1-stop prioriza estabilidade e stint final longo (Hard).

---

## Monte Carlo + Decision (nominal)
- Decision rule: `score = p50 + alpha*(p90-p50) [nominal scenario]`
- Top ranking:
  - S1_one_stop_optimized: score=4282.34, p50=4276.89s, p90=4292.48s
  - S2_two_stop: score=4303.79, p50=4298.45s, p90=4313.70s

---

## Figures
- mc_box.png: `C:\Users\annag\ARES_TCC_V6\reports\figures\ds_2026_2_hamilton_20260320T163006Z_7d646efb5531\sim_mc_20260320T163018Z\mc_box.png`
- mc_hist.png: `C:\Users\annag\ARES_TCC_V6\reports\figures\ds_2026_2_hamilton_20260320T163006Z_7d646efb5531\sim_mc_20260320T163018Z\mc_hist.png`
- pit_optimizer_score.png: `C:\Users\annag\ARES_TCC_V6\reports\figures\ds_2026_2_hamilton_20260320T163006Z_7d646efb5531\sim_mc_20260320T163018Z\pit_optimizer_score.png`

---

## Artifacts
- decision_report.json: `C:\Users\annag\ARES_TCC_V6\reports\decisions\ds_2026_2_hamilton_20260320T163006Z_7d646efb5531\sim_mc_20260320T163018Z\decision_report.json`
- simulation_results.json: `C:\Users\annag\ARES_TCC_V6\reports\decisions\ds_2026_2_hamilton_20260320T163006Z_7d646efb5531\sim_mc_20260320T163018Z\simulation_results.json`

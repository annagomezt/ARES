# ARES — Final Report (V2)

## Executive Summary
- Caso: season **2025**, round **1**, driver **russell**
- Modelo selecionado: **random_forest** (RMSE=12.989s, MAE=10.093s)
- Simulacao: **N=20000**, seed=42, alpha=0.35
- Recomendacao final: **S1_one_stop_optimized**
- Pit recomendado (1-stop otimizado): **Lap 20** (janela 11–46)
- Safety Car (assuncao): clear=0.00, nominal=0.12, high_sc=0.30 | dur=6 laps | +3.0s/lap
- Tyre plan (heuristica): start **MEDIUM**, stint2 **HARD**

---

## Dataset
- raw laps: 57 | raw pitstops: 5
- processing rows: 57 → 46 (pit=8, iqr=3, evt=0)

---

## Model (Temporal validation)
- Dummy: MAE=14.357, RMSE=16.268, R2=-19.013
- RandomForest: MAE=10.093, RMSE=12.989, R2=-7.258

---

## Tyre Advisor (Heuristica)
- Mode: auto_heuristic
- Start compound: **MEDIUM**
- Stint 2 compound: **HARD**
- Reference pit lap: 20
- Assumptions: Sem dados oficiais consistentes de composto por stint na fonte pública; recomendação heurística.
  - 1-stop prioriza estabilidade e stint final longo (Hard).

---

## Monte Carlo + Decision (nominal)
- Decision rule: `score = p50 + alpha*(p90-p50) [nominal scenario]`
- Top ranking:
  - S1_one_stop_optimized: score=4090.95, p50=4038.60s, p90=4188.16s
  - S2_two_stop: score=4108.32, p50=4057.20s, p90=4203.27s

---

## Figures
- mc_box.png: `C:\Users\annag\ARES_TCC_V6\reports\figures\ds_2025_1_russell_20260320T002833Z_c19331c13e7f\sim_mc_20260320T002843Z\mc_box.png`
- mc_hist.png: `C:\Users\annag\ARES_TCC_V6\reports\figures\ds_2025_1_russell_20260320T002833Z_c19331c13e7f\sim_mc_20260320T002843Z\mc_hist.png`
- pit_optimizer_score.png: `C:\Users\annag\ARES_TCC_V6\reports\figures\ds_2025_1_russell_20260320T002833Z_c19331c13e7f\sim_mc_20260320T002843Z\pit_optimizer_score.png`

---

## Artifacts
- decision_report.json: `C:\Users\annag\ARES_TCC_V6\reports\decisions\ds_2025_1_russell_20260320T002833Z_c19331c13e7f\sim_mc_20260320T002843Z\decision_report.json`
- simulation_results.json: `C:\Users\annag\ARES_TCC_V6\reports\decisions\ds_2025_1_russell_20260320T002833Z_c19331c13e7f\sim_mc_20260320T002843Z\simulation_results.json`

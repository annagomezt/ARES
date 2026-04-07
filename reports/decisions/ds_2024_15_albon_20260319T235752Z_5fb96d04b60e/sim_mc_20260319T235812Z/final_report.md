# ARES — Final Report (V2)

## Executive Summary
- Caso: season **2024**, round **15**, driver **albon**
- Modelo selecionado: **random_forest** (RMSE=0.538s, MAE=0.452s)
- Simulacao: **N=20000**, seed=42, alpha=0.35
- Recomendacao final: **S1_one_stop_optimized**
- Pit recomendado (1-stop otimizado): **Lap 50** (janela 14–57)
- Safety Car (assuncao): clear=0.00, nominal=0.12, high_sc=0.30 | dur=6 laps | +3.0s/lap
- Tyre plan (heuristica): start **MEDIUM**, stint2 **HARD**

---

## Dataset
- raw laps: 71 | raw pitstops: 2
- processing rows: 71 → 62 (pit=4, iqr=5, evt=0)

---

## Model (Temporal validation)
- Dummy: MAE=0.890, RMSE=0.965, R2=-11.741
- RandomForest: MAE=0.452, RMSE=0.538, R2=-0.865

---

## Tyre Advisor (Heuristica)
- Mode: auto_heuristic
- Start compound: **MEDIUM**
- Stint 2 compound: **HARD**
- Reference pit lap: 50
- Assumptions: Sem dados oficiais consistentes de composto por stint na fonte pública; recomendação heurística.
  - 1-stop prioriza estabilidade e stint final longo (Hard).

---

## Monte Carlo + Decision (nominal)
- Decision rule: `score = p50 + alpha*(p90-p50) [nominal scenario]`
- Top ranking:
  - S1_one_stop_optimized: score=4281.86, p50=4277.24s, p90=4290.43s
  - S2_two_stop: score=4303.39, p50=4298.81s, p90=4311.90s

---

## Figures
- mc_box.png: `C:\Users\annag\ARES_TCC_V6\reports\figures\ds_2024_15_albon_20260319T235752Z_5fb96d04b60e\sim_mc_20260319T235812Z\mc_box.png`
- mc_hist.png: `C:\Users\annag\ARES_TCC_V6\reports\figures\ds_2024_15_albon_20260319T235752Z_5fb96d04b60e\sim_mc_20260319T235812Z\mc_hist.png`
- pit_optimizer_score.png: `C:\Users\annag\ARES_TCC_V6\reports\figures\ds_2024_15_albon_20260319T235752Z_5fb96d04b60e\sim_mc_20260319T235812Z\pit_optimizer_score.png`

---

## Artifacts
- decision_report.json: `C:\Users\annag\ARES_TCC_V6\reports\decisions\ds_2024_15_albon_20260319T235752Z_5fb96d04b60e\sim_mc_20260319T235812Z\decision_report.json`
- simulation_results.json: `C:\Users\annag\ARES_TCC_V6\reports\decisions\ds_2024_15_albon_20260319T235752Z_5fb96d04b60e\sim_mc_20260319T235812Z\simulation_results.json`

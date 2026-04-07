# ARES — Final Report (V2)

## Executive Summary
- Caso: season **2025**, round **1**, driver **piastri**
- Modelo selecionado: **random_forest** (RMSE=11.159s, MAE=8.552s)
- Simulacao: **N=20000**, seed=42, alpha=0.35
- Recomendacao final: **S1_one_stop_optimized**
- Pit recomendado (1-stop otimizado): **Lap 43** (janela 11–46)
- Safety Car (assuncao): clear=0.00, nominal=1.00, high_sc=0.30 | dur=6 laps | +3.0s/lap
- Tyre plan (heuristica): start **HARD**, stint2 **HARD**

---

## Dataset
- raw laps: 57 | raw pitstops: 5
- processing rows: 57 → 44 (pit=8, iqr=5, evt=0)

---

## Model (Temporal validation)
- Dummy: MAE=9.101, RMSE=11.468, R2=-4.546
- RandomForest: MAE=8.552, RMSE=11.159, R2=-1.634

---

## Tyre Advisor (Heuristica)
- Mode: auto_heuristic
- Start compound: **HARD**
- Stint 2 compound: **HARD**
- Reference pit lap: 43
- Assumptions: Sem dados oficiais consistentes de composto por stint na fonte pública; recomendação heurística.
  - 1-stop prioriza estabilidade e stint final longo (Hard).
  - SC alto: start Hard aumenta flexibilidade e reduz risco de degradação cedo.

---

## Monte Carlo + Decision (nominal)
- Decision rule: `score = p50 + alpha*(p90-p50) [nominal scenario]`
- Top ranking:
  - S1_one_stop_optimized: score=3649.73, p50=3602.18s, p90=3738.03s
  - S2_two_stop: score=3671.63, p50=3624.88s, p90=3758.46s

---

## Figures
- mc_box.png: `C:\Users\annag\ARES_TCC\reports\figures\ds_2025_1_piastri_20260317T181109Z_205a963975a6\sim_mc_20260317T181121Z\mc_box.png`
- mc_hist.png: `C:\Users\annag\ARES_TCC\reports\figures\ds_2025_1_piastri_20260317T181109Z_205a963975a6\sim_mc_20260317T181121Z\mc_hist.png`
- pit_optimizer_score.png: `C:\Users\annag\ARES_TCC\reports\figures\ds_2025_1_piastri_20260317T181109Z_205a963975a6\sim_mc_20260317T181121Z\pit_optimizer_score.png`

---

## Artifacts
- decision_report.json: `C:\Users\annag\ARES_TCC\reports\decisions\ds_2025_1_piastri_20260317T181109Z_205a963975a6\sim_mc_20260317T181121Z\decision_report.json`
- simulation_results.json: `C:\Users\annag\ARES_TCC\reports\decisions\ds_2025_1_piastri_20260317T181109Z_205a963975a6\sim_mc_20260317T181121Z\simulation_results.json`

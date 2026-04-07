# ARES — Final Report (V2)

## Executive Summary
- Caso: season **2025**, round **1**, driver **norris**
- Modelo selecionado: **random_forest** (RMSE=13.009s, MAE=10.657s)
- Simulacao: **N=20000**, seed=42, alpha=0.35
- Recomendacao final: **S1_one_stop_optimized**
- Pit recomendado (1-stop otimizado): **Lap 46** (janela 11–46)
- Safety Car (assuncao): clear=0.00, nominal=1.00, high_sc=0.30 | dur=6 laps | +3.0s/lap
- Tyre plan (heuristica): start **HARD**, stint2 **HARD**

---

## Dataset
- raw laps: 57 | raw pitstops: 5
- processing rows: 57 → 46 (pit=8, iqr=3, evt=0)

---

## Model (Temporal validation)
- Dummy: MAE=15.751, RMSE=17.656, R2=-10.170
- RandomForest: MAE=10.657, RMSE=13.009, R2=-1.468

---

## Tyre Advisor (Heuristica)
- Mode: auto_heuristic
- Start compound: **HARD**
- Stint 2 compound: **HARD**
- Reference pit lap: 46
- Assumptions: Sem dados oficiais consistentes de composto por stint na fonte pública; recomendação heurística.
  - 1-stop prioriza estabilidade e stint final longo (Hard).
  - SC alto: start Hard aumenta flexibilidade e reduz risco de degradação cedo.

---

## Monte Carlo + Decision (nominal)
- Decision rule: `score = p50 + alpha*(p90-p50) [nominal scenario]`
- Top ranking:
  - S1_one_stop_optimized: score=4128.72, p50=4072.67s, p90=4232.82s
  - S2_two_stop: score=4147.28, p50=4093.44s, p90=4247.28s

---

## Figures
- mc_box.png: `C:\Users\annag\ARES_TCC\reports\figures\ds_2025_1_norris_20260318T172246Z_e565ad0bf618\sim_mc_20260318T172304Z\mc_box.png`
- mc_hist.png: `C:\Users\annag\ARES_TCC\reports\figures\ds_2025_1_norris_20260318T172246Z_e565ad0bf618\sim_mc_20260318T172304Z\mc_hist.png`
- pit_optimizer_score.png: `C:\Users\annag\ARES_TCC\reports\figures\ds_2025_1_norris_20260318T172246Z_e565ad0bf618\sim_mc_20260318T172304Z\pit_optimizer_score.png`

---

## Artifacts
- decision_report.json: `C:\Users\annag\ARES_TCC\reports\decisions\ds_2025_1_norris_20260318T172246Z_e565ad0bf618\sim_mc_20260318T172304Z\decision_report.json`
- simulation_results.json: `C:\Users\annag\ARES_TCC\reports\decisions\ds_2025_1_norris_20260318T172246Z_e565ad0bf618\sim_mc_20260318T172304Z\simulation_results.json`

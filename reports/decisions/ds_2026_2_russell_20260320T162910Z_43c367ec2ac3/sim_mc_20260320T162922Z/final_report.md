# ARES — Final Report (V2)

## Executive Summary
- Caso: season **2026**, round **2**, driver **russell**
- Modelo selecionado: **random_forest** (RMSE=0.421s, MAE=0.372s)
- Simulacao: **N=20000**, seed=42, alpha=0.35
- Recomendacao final: **S1_one_stop_optimized**
- Pit recomendado (1-stop otimizado): **Lap 18** (janela 11–45)
- Safety Car (assuncao): clear=0.00, nominal=0.12, high_sc=0.30 | dur=6 laps | +3.0s/lap
- Tyre plan (heuristica): start **MEDIUM**, stint2 **HARD**

---

## Dataset
- raw laps: 56 | raw pitstops: 1
- processing rows: 56 → 49 (pit=2, iqr=5, evt=0)

---

## Model (Temporal validation)
- Dummy: MAE=0.793, RMSE=0.857, R2=-10.711
- RandomForest: MAE=0.372, RMSE=0.421, R2=-4.363

---

## Tyre Advisor (Heuristica)
- Mode: auto_heuristic
- Start compound: **MEDIUM**
- Stint 2 compound: **HARD**
- Reference pit lap: 18
- Assumptions: Sem dados oficiais consistentes de composto por stint na fonte pública; recomendação heurística.
  - 1-stop prioriza estabilidade e stint final longo (Hard).

---

## Monte Carlo + Decision (nominal)
- Decision rule: `score = p50 + alpha*(p90-p50) [nominal scenario]`
- Top ranking:
  - S1_one_stop_optimized: score=4356.64, p50=4351.73s, p90=4365.77s
  - S2_two_stop: score=4377.92, p50=4373.22s, p90=4386.64s

---

## Figures
- mc_box.png: `C:\Users\annag\ARES_TCC_V6\reports\figures\ds_2026_2_russell_20260320T162910Z_43c367ec2ac3\sim_mc_20260320T162922Z\mc_box.png`
- mc_hist.png: `C:\Users\annag\ARES_TCC_V6\reports\figures\ds_2026_2_russell_20260320T162910Z_43c367ec2ac3\sim_mc_20260320T162922Z\mc_hist.png`
- pit_optimizer_score.png: `C:\Users\annag\ARES_TCC_V6\reports\figures\ds_2026_2_russell_20260320T162910Z_43c367ec2ac3\sim_mc_20260320T162922Z\pit_optimizer_score.png`

---

## Artifacts
- decision_report.json: `C:\Users\annag\ARES_TCC_V6\reports\decisions\ds_2026_2_russell_20260320T162910Z_43c367ec2ac3\sim_mc_20260320T162922Z\decision_report.json`
- simulation_results.json: `C:\Users\annag\ARES_TCC_V6\reports\decisions\ds_2026_2_russell_20260320T162910Z_43c367ec2ac3\sim_mc_20260320T162922Z\simulation_results.json`

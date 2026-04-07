# ARES — Final Report (V2)

## Executive Summary
- Caso: season **2026**, round **1**, driver **norris**
- Modelo selecionado: **random_forest** (RMSE=0.343s, MAE=0.275s)
- Simulacao: **N=20000**, seed=42, alpha=0.35
- Recomendacao final: **S1_one_stop_optimized**
- Pit recomendado (1-stop otimizado): **Lap 21** (janela 12–46)
- Safety Car (assuncao): clear=0.00, nominal=0.12, high_sc=0.30 | dur=6 laps | +3.0s/lap
- Tyre plan (heuristica): start **MEDIUM**, stint2 **HARD**

---

## Dataset
- raw laps: 58 | raw pitstops: 2
- processing rows: 58 → 47 (pit=4, iqr=5, evt=2)

---

## Model (Temporal validation)
- Dummy: MAE=0.807, RMSE=0.857, R2=-30.773
- RandomForest: MAE=0.275, RMSE=0.343, R2=-1.610

---

## Tyre Advisor (Heuristica)
- Mode: auto_heuristic
- Start compound: **MEDIUM**
- Stint 2 compound: **HARD**
- Reference pit lap: 21
- Assumptions: Sem dados oficiais consistentes de composto por stint na fonte pública; recomendação heurística.
  - 1-stop prioriza estabilidade e stint final longo (Hard).

---

## Monte Carlo + Decision (nominal)
- Decision rule: `score = p50 + alpha*(p90-p50) [nominal scenario]`
- Top ranking:
  - S1_one_stop_optimized: score=3448.28, p50=3442.93s, p90=3458.23s
  - S2_two_stop: score=3469.74, p50=3464.46s, p90=3479.56s

---

## Figures
- mc_box.png: `C:\Users\annag\ARES_TCC_V6\reports\figures\ds_2026_1_norris_20260320T150750Z_736be8bdc780\sim_mc_20260320T150812Z\mc_box.png`
- mc_hist.png: `C:\Users\annag\ARES_TCC_V6\reports\figures\ds_2026_1_norris_20260320T150750Z_736be8bdc780\sim_mc_20260320T150812Z\mc_hist.png`
- pit_optimizer_score.png: `C:\Users\annag\ARES_TCC_V6\reports\figures\ds_2026_1_norris_20260320T150750Z_736be8bdc780\sim_mc_20260320T150812Z\pit_optimizer_score.png`

---

## Artifacts
- decision_report.json: `C:\Users\annag\ARES_TCC_V6\reports\decisions\ds_2026_1_norris_20260320T150750Z_736be8bdc780\sim_mc_20260320T150812Z\decision_report.json`
- simulation_results.json: `C:\Users\annag\ARES_TCC_V6\reports\decisions\ds_2026_1_norris_20260320T150750Z_736be8bdc780\sim_mc_20260320T150812Z\simulation_results.json`

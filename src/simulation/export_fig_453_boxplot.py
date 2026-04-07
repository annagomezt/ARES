import json
from pathlib import Path
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import joblib


BASE_PROJECT = Path(r"C:\Users\annag\ARES_TCC")

def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))

def get_latest_sim_dir(project_root: Path, dataset_id: str) -> Path:
    base = project_root / "reports" / "decisions" / dataset_id
    dirs = [p for p in base.iterdir() if p.is_dir() and p.name.startswith("sim_mc_")]
    if not dirs:
        raise FileNotFoundError("Nenhum sim_version encontrado em reports/decisions/<dataset_id>/")
    return max(dirs, key=lambda p: p.stat().st_mtime)

def monte_carlo(base_pred, residuals, pit_laps, pit_mu, pit_sigma, n, seed):
    rng = np.random.default_rng(seed)
    n_laps = len(base_pred)
    T = np.zeros(n)

    for i in range(n):
        noise = rng.choice(residuals, size=n_laps, replace=True)
        lap_times = base_pred + noise
        pit_losses = rng.normal(pit_mu, pit_sigma, size=len(pit_laps)).sum()
        T[i] = float(lap_times.sum() + pit_losses)

    return T

def main():
    # ajuste se você quiser usar outro dataset_id específico
    dataset_id = "ds_2025_20_norris_20260313T182114Z_7bd926ea7205"
    project_root = BASE_PROJECT

    # encontrar última sim e model
    sim_dir = get_latest_sim_dir(project_root, dataset_id)
    decision_report = load_json(sim_dir / "decision_report.json")
    simulation_results = load_json(sim_dir / "simulation_results.json")

    model_version = decision_report["model_version"]
    model_dir = project_root / "models" / dataset_id / model_version

    metrics = load_json(model_dir / "metrics.json")
    feature_cols = metrics["feature_cols"]

    model = joblib.load(model_dir / "model.pkl")
    residuals = pd.read_csv(model_dir / "residuals.csv")["residual"].values

    # carregar dataset processado
    df = pd.read_csv(project_root / "data" / "processed" / dataset_id / "laps_processed.csv").sort_values("lap")
    df_model = df.dropna(subset=feature_cols + ["lap_time_s"]).copy()
    X = df_model[feature_cols]

    base_pred = model.predict(X)

    # reconstituir estratégias do simulation_results.json
    strategies = simulation_results["strategies"]

    # gerar boxplot com amostragem menor (só pra figura)
    T_list = []
    labels = []
    seed_base = simulation_results.get("seed_base", 42)

    for i, (name, info) in enumerate(strategies.items()):
        params = info["params"]
        T = monte_carlo(
            base_pred=base_pred,
            residuals=residuals,
            pit_laps=params["pit_laps"],
            pit_mu=params["pit_loss_mu"],
            pit_sigma=params["pit_loss_sigma"],
            n=8000,
            seed=seed_base + i
        )
        T_list.append(T)
        labels.append(name)

    plt.figure(figsize=(10, 5))
    plt.boxplot(T_list, tick_labels=labels, showmeans=True)
    plt.ylabel("Tempo total simulado (s)")
    plt.title("Comparação de risco entre estratégias (Monte Carlo) – ARES")
    plt.grid(True, linewidth=0.5)

    out_dir = project_root / "reports" / "figures" / dataset_id / decision_report["sim_version"]
    out_dir.mkdir(parents=True, exist_ok=True)

    out_path = out_dir / "figura_453_mc_boxplot.png"
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()

    print(" Figura gerada:", out_path)

if __name__ == "__main__":
    main()
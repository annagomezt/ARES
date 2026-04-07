import os
import json
from pathlib import Path
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import joblib


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def get_latest_dataset_id(project_root: Path) -> str:
    processed_root = project_root / "data" / "processed"
    ds_dirs = [p for p in processed_root.iterdir() if p.is_dir() and p.name.startswith("ds_")]
    if not ds_dirs:
        raise FileNotFoundError("Nenhum dataset_id encontrado em data/processed/")
    latest = max(ds_dirs, key=lambda p: p.stat().st_mtime)
    return latest.name


def get_latest_model_dir(project_root: Path, dataset_id: str) -> Path:
    model_root = project_root / "models" / dataset_id
    dirs = [p for p in model_root.iterdir() if p.is_dir() and p.name.startswith("model_")]
    if not dirs:
        raise FileNotFoundError("Nenhum model_version encontrado em models/<dataset_id>/")
    latest = max(dirs, key=lambda p: p.stat().st_mtime)
    return latest


def summarize(T: np.ndarray) -> dict:
    return {
        "mean": float(np.mean(T)),
        "std": float(np.std(T)),
        "p50": float(np.quantile(T, 0.50)),
        "p90": float(np.quantile(T, 0.90)),
        "min": float(np.min(T)),
        "max": float(np.max(T)),
    }


def score_risk(p50: float, p90: float, alpha: float) -> float:
    return float(p50 + alpha * (p90 - p50))


def apply_safety_car(
    rng: np.random.Generator,
    lap_times: np.ndarray,
    sc_prob: float,
    sc_duration_laps: int,
    sc_penalty_per_lap: float
) -> np.ndarray:
    """
    Modelo simples:
      - com probabilidade sc_prob, aplica um segmento de duração sc_duration_laps
      - start lap uniforme
      - penalidade por volta = sc_penalty_per_lap (segundos)
    """
    if sc_prob <= 0 or sc_duration_laps <= 0 or sc_penalty_per_lap <= 0:
        return lap_times

    if rng.random() < sc_prob:
        n = len(lap_times)
        if n <= sc_duration_laps + 2:
            start = 0
        else:
            start = int(rng.integers(0, n - sc_duration_laps))
        lap_times = lap_times.copy()
        lap_times[start:start + sc_duration_laps] += sc_penalty_per_lap

    return lap_times


def monte_carlo_total_time(
    base_pred: np.ndarray,
    residuals: np.ndarray,
    pit_laps: list[int],
    pit_loss_mu: float,
    pit_loss_sigma: float,
    sc_prob: float,
    sc_duration_laps: int,
    sc_penalty_per_lap: float,
    n: int,
    seed: int
) -> np.ndarray:
    rng = np.random.default_rng(seed)
    T = np.zeros(n)
    n_laps = len(base_pred)

    for i in range(n):
        noise = rng.choice(residuals, size=n_laps, replace=True)
        lap_times = base_pred + noise

        lap_times = apply_safety_car(rng, lap_times, sc_prob, sc_duration_laps, sc_penalty_per_lap)

        pit_losses = rng.normal(pit_loss_mu, pit_loss_sigma, size=len(pit_laps)).sum()
        T[i] = float(lap_times.sum() + pit_losses)

    return T


def optimize_one_stop(
    base_pred: np.ndarray,
    residuals: np.ndarray,
    alpha: float,
    pit_loss_mu: float,
    pit_loss_sigma: float,
    sc_prob: float,
    sc_duration_laps: int,
    sc_penalty_per_lap: float,
    total_laps: int,
    n_per_lap: int,
    seed: int
) -> dict:
    # janela automática: 20% a 80% da corrida
    start = max(2, int(round(total_laps * 0.20)))
    end = min(total_laps - 2, int(round(total_laps * 0.80)))

    laps = list(range(start, end + 1))
    scores, p50s, p90s = [], [], []

    for pit_lap in laps:
        T = monte_carlo_total_time(
            base_pred=base_pred,
            residuals=residuals,
            pit_laps=[pit_lap],
            pit_loss_mu=pit_loss_mu,
            pit_loss_sigma=pit_loss_sigma,
            sc_prob=sc_prob,
            sc_duration_laps=sc_duration_laps,
            sc_penalty_per_lap=sc_penalty_per_lap,
            n=n_per_lap,
            seed=seed + pit_lap
        )
        s = summarize(T)
        sc = score_risk(s["p50"], s["p90"], alpha)
        scores.append(sc)
        p50s.append(s["p50"])
        p90s.append(s["p90"])

    best_i = int(np.argmin(scores))
    return {
        "window": {"start": start, "end": end, "total_laps": total_laps},
        "best_pit_lap": int(laps[best_i]),
        "best_score": float(scores[best_i]),
        "best_p50": float(p50s[best_i]),
        "best_p90": float(p90s[best_i]),
        "curve": {"lap": laps, "score": scores, "p50": p50s, "p90": p90s},
    }


def plot_optimizer(opt: dict, out_path: Path):
    laps = opt["curve"]["lap"]
    scores = opt["curve"]["score"]
    best = opt["best_pit_lap"]

    plt.figure()
    plt.plot(laps, scores, marker="o", linewidth=1)
    plt.axvline(best, linestyle="--")
    plt.xlabel("Volta do pit stop (1 parada)")
    plt.ylabel("Score (p50 + alpha(p90-p50))")
    plt.title("Pit Optimizer — Score vs Lap (1-stop)")
    plt.grid(True, linewidth=0.5)
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()


def main():
    project_root = Path(__file__).resolve().parents[2]  # .../ARES_TCC
    dataset_id = get_latest_dataset_id(project_root)

    # Params from env (app)
    N = int(os.getenv("ARES_MC_N", "20000"))
    N = int(np.clip(N, 500, 200000))

    SEED = int(os.getenv("ARES_MC_SEED", "42"))
    alpha = float(os.getenv("ARES_ALPHA", "0.35"))

    pit_loss_mu = float(os.getenv("ARES_PIT_LOSS_MU", "21.5"))
    pit_loss_sigma = float(os.getenv("ARES_PIT_LOSS_SIGMA", "1.2"))

    sc_prob = float(os.getenv("ARES_SC_PROB", "0.10"))  # 0..1
    sc_duration_laps = int(os.getenv("ARES_SC_DURATION_LAPS", "6"))
    sc_penalty_per_lap = float(os.getenv("ARES_SC_PENALTY_PER_LAP", "3.0"))

    # Optimization budget
    n_per_lap = int(os.getenv("ARES_OPT_N_PER_LAP", "1500"))
    n_per_lap = int(np.clip(n_per_lap, 200, 20000))

    # Load processed data
    processed_dir = project_root / "data" / "processed" / dataset_id
    df = pd.read_csv(processed_dir / "laps_processed.csv").sort_values("lap").reset_index(drop=True)
    total_laps = int(df["lap"].max())

    # Load model + residuals
    model_dir = get_latest_model_dir(project_root, dataset_id)
    metrics = load_json(model_dir / "metrics.json")
    feature_cols = metrics["feature_cols"]

    model = joblib.load(model_dir / "model.pkl")
    residuals_df = pd.read_csv(model_dir / "residuals.csv")
    residuals = residuals_df["residual"].values

    df_model = df.dropna(subset=feature_cols + ["lap_time_s"]).copy()
    X = df_model[feature_cols]
    base_pred = model.predict(X)

    # Multi-scenario SC (robustness)
    scenarios = {
        "clear": 0.0,
        "nominal": float(np.clip(sc_prob, 0.0, 1.0)),
        "high_sc": float(np.clip(min(0.30, sc_prob * 3.0), 0.0, 1.0)),
    }

    # Pit optimizer uses NOMINAL scenario by default (can be extended)
    opt = optimize_one_stop(
        base_pred=base_pred,
        residuals=residuals,
        alpha=alpha,
        pit_loss_mu=pit_loss_mu,
        pit_loss_sigma=pit_loss_sigma,
        sc_prob=scenarios["nominal"],
        sc_duration_laps=sc_duration_laps,
        sc_penalty_per_lap=sc_penalty_per_lap,
        total_laps=total_laps,
        n_per_lap=n_per_lap,
        seed=SEED
    )

    # Strategies
    strategies = {
        "S1_one_stop_optimized": {"pit_laps": [opt["best_pit_lap"]]},
        "S2_two_stop": {"pit_laps": [int(round(total_laps * 0.33)), int(round(total_laps * 0.66))]},
    }

    # Scenario results
    scenario_results = {}

    for scen_name, scen_prob in scenarios.items():
        scenario_results[scen_name] = {}

        scen_seed_offset = 0 if scen_name == "clear" else (10 if scen_name == "nominal" else 20)

        for strat_name, s in strategies.items():
            T = monte_carlo_total_time(
                base_pred=base_pred,
                residuals=residuals,
                pit_laps=s["pit_laps"],
                pit_loss_mu=pit_loss_mu,
                pit_loss_sigma=pit_loss_sigma,
                sc_prob=scen_prob,
                sc_duration_laps=sc_duration_laps,
                sc_penalty_per_lap=sc_penalty_per_lap,
                n=N,
                seed=SEED + scen_seed_offset + (1 if "two_stop" in strat_name else 0),
            )
            summ = summarize(T)
            scenario_results[scen_name][strat_name] = {
                "params": {
                    **s,
                    "pit_loss_mu": pit_loss_mu,
                    "pit_loss_sigma": pit_loss_sigma,
                    "sc_prob": scen_prob,
                    "sc_duration_laps": sc_duration_laps,
                    "sc_penalty_per_lap": sc_penalty_per_lap,
                },
                "summary": summ,
                "score": score_risk(summ["p50"], summ["p90"], alpha),
            }

    # Ranking uses NOMINAL scenario
    ranking = sorted(
        [{"strategy": k, **v["summary"], "score": v["score"]} for k, v in scenario_results["nominal"].items()],
        key=lambda x: x["score"]
    )
    recommended = ranking[0]["strategy"]

    # Versioning + dirs
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    sim_version = f"sim_mc_{ts}"
    decision_id = f"decision_{ts}"

    out_dir = project_root / "reports" / "decisions" / dataset_id / sim_version
    out_dir.mkdir(parents=True, exist_ok=True)

    fig_dir = project_root / "reports" / "figures" / dataset_id / sim_version
    fig_dir.mkdir(parents=True, exist_ok=True)

    # Figures (plot on NOMINAL scenario with fewer samples)
    T_map = {}
    for strat_name, s in strategies.items():
        T_map[strat_name] = monte_carlo_total_time(
            base_pred=base_pred,
            residuals=residuals,
            pit_laps=s["pit_laps"],
            pit_loss_mu=pit_loss_mu,
            pit_loss_sigma=pit_loss_sigma,
            sc_prob=scenarios["nominal"],
            sc_duration_laps=sc_duration_laps,
            sc_penalty_per_lap=sc_penalty_per_lap,
            n=8000,
            seed=SEED + (1 if "two_stop" in strat_name else 0),
        )

    # Histogram
    plt.figure()
    for name, T in T_map.items():
        plt.hist(T, bins=60, alpha=0.55, label=name)
    plt.xlabel("Tempo total simulado (s)")
    plt.ylabel("Frequência")
    plt.title("Monte Carlo (nominal SC): distribuicao do tempo total por estrategia")
    plt.grid(True, linewidth=0.5)
    plt.legend()
    plt.savefig(fig_dir / "mc_hist.png", dpi=300, bbox_inches="tight")
    plt.close()

    # Boxplot
    plt.figure()
    plt.boxplot([T_map[k] for k in T_map.keys()], tick_labels=list(T_map.keys()), showmeans=True)
    plt.ylabel("Tempo total simulado (s)")
    plt.title("Monte Carlo (nominal SC): comparacao de risco")
    plt.grid(True, linewidth=0.5)
    plt.savefig(fig_dir / "mc_box.png", dpi=300, bbox_inches="tight")
    plt.close()

    # Optimizer curve
    plot_optimizer(opt, fig_dir / "pit_optimizer_score.png")

    simulation_report = {
        "dataset_id": dataset_id,
        "model_version": model_dir.name,
        "sim_version": sim_version,
        "decision_id": decision_id,
        "N": N,
        "seed": SEED,
        "alpha": alpha,
        "pit_loss": {"mu_s": pit_loss_mu, "sigma_s": pit_loss_sigma},
        "safety_car_model": {
            "scenarios": scenarios,
            "duration_laps": sc_duration_laps,
            "penalty_per_lap_s": sc_penalty_per_lap,
        },
        "pit_optimizer": opt,
        "strategies": strategies,
        "scenarios": scenario_results,
        "ranking_nominal": ranking,
        "recommended_strategy": recommended,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "figures": {
            "mc_hist": "mc_hist.png",
            "mc_box": "mc_box.png",
            "pit_optimizer_score": "pit_optimizer_score.png",
        },
    }
    save_json(out_dir / "simulation_results.json", simulation_report)

    decision_report = {
        "decision_id": decision_id,
        "dataset_id": dataset_id,
        "model_version": model_dir.name,
        "sim_version": sim_version,
        "recommended_strategy": recommended,
        "decision_rule": "score = p50 + alpha*(p90-p50) [nominal scenario]",
        "alpha": alpha,
        "best_pit_lap_one_stop": opt["best_pit_lap"],
        "top3": ranking[:3],
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    save_json(out_dir / "decision_report.json", decision_report)

    print("Simulacao concluida.")
    print("dataset_id:", dataset_id)
    print("sim_version:", sim_version)
    print("recommended:", recommended)
    print("best pit lap:", opt["best_pit_lap"])
    print("Outputs:", out_dir)
    print("Figures:", fig_dir)


if __name__ == "__main__":
    main()
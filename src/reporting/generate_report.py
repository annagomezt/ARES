import json
import shutil
from pathlib import Path
from datetime import datetime, timezone


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def get_latest_dataset_id(project_root: Path) -> str:
    processed_root = project_root / "data" / "processed"
    ds_dirs = [p for p in processed_root.iterdir() if p.is_dir() and p.name.startswith("ds_")]
    if not ds_dirs:
        raise FileNotFoundError("Nenhum dataset_id encontrado em data/processed/")
    return max(ds_dirs, key=lambda p: p.stat().st_mtime).name


def get_latest_model_dir(project_root: Path, dataset_id: str) -> Path:
    model_root = project_root / "models" / dataset_id
    dirs = [p for p in model_root.iterdir() if p.is_dir() and p.name.startswith("model_")]
    if not dirs:
        raise FileNotFoundError("Nenhum model_version encontrado em models/<dataset_id>/")
    return max(dirs, key=lambda p: p.stat().st_mtime)


def get_latest_sim_dir(project_root: Path, dataset_id: str) -> Path:
    base = project_root / "reports" / "decisions" / dataset_id
    dirs = [p for p in base.iterdir() if p.is_dir() and p.name.startswith("sim_mc_")]
    if not dirs:
        raise FileNotFoundError("Nenhum sim_version encontrado em reports/decisions/<dataset_id>/")
    return max(dirs, key=lambda p: p.stat().st_mtime)


def sc_summary(simulation_results: dict) -> dict:
    sc = simulation_results.get("safety_car_model", {}) or {}

    if "probability" in sc:
        return {
            "nominal_prob": float(sc.get("probability", 0.0)),
            "clear_prob": 0.0,
            "high_prob": min(0.30, float(sc.get("probability", 0.0)) * 3.0),
            "duration_laps": int(sc.get("duration_laps", 0)),
            "penalty_per_lap_s": float(sc.get("penalty_per_lap_s", 0.0)),
            "raw": sc,
        }

    scenarios = sc.get("scenarios", {}) or {}
    nominal = float(scenarios.get("nominal", 0.0))
    clear = float(scenarios.get("clear", 0.0))
    high_sc = float(scenarios.get("high_sc", min(0.30, nominal * 3.0)))

    return {
        "nominal_prob": nominal,
        "clear_prob": clear,
        "high_prob": high_sc,
        "duration_laps": int(sc.get("duration_laps", 0)),
        "penalty_per_lap_s": float(sc.get("penalty_per_lap_s", 0.0)),
        "raw": sc,
    }


def tyre_plan_from_strategy(
    recommended_strategy: str | None,
    pit_optimizer: dict | None,
    sc_nominal_prob: float,
) -> dict:
    strat = (recommended_strategy or "").lower()
    pit_lap = None
    window = None

    if pit_optimizer:
        pit_lap = pit_optimizer.get("best_pit_lap")
        window = pit_optimizer.get("window")

    start = "MEDIUM"
    stint2 = "HARD"
    notes = []
    mode = "auto_heuristic"

    if "two" in strat or "2" in strat:
        start = "SOFT"
        stint2 = "MEDIUM"
        notes.append("2-stop prioriza track position/undercut (warm-up mais rápido).")
    else:
        start = "MEDIUM"
        stint2 = "HARD"
        notes.append("1-stop prioriza estabilidade e stint final longo (Hard).")

    if sc_nominal_prob >= 0.18:
        if "two" not in strat and "2" not in strat:
            start = "HARD"
            notes.append("SC alto: start Hard aumenta flexibilidade e reduz risco de degradação cedo.")
        else:
            notes.append("SC alto: considere Medium no start dependendo da pista (override).")

    stints = []
    if pit_lap:
        stints.append({"stint": 1, "compound": start, "laps": int(pit_lap) - 1})
        stints.append({"stint": 2, "compound": stint2, "laps": None})
    else:
        stints.append({"stint": 1, "compound": start, "laps": None})
        stints.append({"stint": 2, "compound": stint2, "laps": None})

    return {
        "mode": mode,
        "start_compound": start,
        "stints": stints,
        "pit_reference": {
            "best_pit_lap": pit_lap,
            "window": window,
        },
        "assumptions": {
            "data_limitations": "Sem dados oficiais consistentes de composto por stint na fonte pública; recomendação heurística.",
            "mapping": "SOFT/MEDIUM/HARD genéricos; não representa C1/C2/C3 reais.",
        },
        "notes": notes,
    }


def export_to_frontend(
    project_root: Path,
    final_json: dict,
    sim_dir: Path,
    fig_dir: Path,
) -> Path:
    driver_id = str(
        final_json.get("dataset", {})
        .get("parameters", {})
        .get("driver_id", "unknown")
    ).strip().lower()

    frontend_run_dir = project_root / "apps" / "web" / "public" / "runs" / driver_id
    frontend_run_dir.mkdir(parents=True, exist_ok=True)

    src_final_report = sim_dir / "final_report.json"
    dst_final_report = frontend_run_dir / "final_report.json"
    shutil.copy2(src_final_report, dst_final_report)

    figure_names = [
        "mc_hist.png",
        "mc_box.png",
        "pit_optimizer_score.png",
    ]

    for figure_name in figure_names:
        src_figure = fig_dir / figure_name
        dst_figure = frontend_run_dir / figure_name

        if src_figure.exists():
            shutil.copy2(src_figure, dst_figure)

    return frontend_run_dir


def main():
    project_root = Path(__file__).resolve().parents[2]
    dataset_id = get_latest_dataset_id(project_root)

    raw_manifest = load_json(project_root / "data" / "raw" / dataset_id / "manifest.json")
    processing_manifest = load_json(
        project_root / "data" / "processed" / dataset_id / "processing_manifest.json"
    )

    model_dir = get_latest_model_dir(project_root, dataset_id)
    metrics = load_json(model_dir / "metrics.json")

    sim_dir = get_latest_sim_dir(project_root, dataset_id)
    decision_report = load_json(sim_dir / "decision_report.json")
    simulation_results = load_json(sim_dir / "simulation_results.json")

    sim_version = simulation_results["sim_version"]
    fig_dir = project_root / "reports" / "figures" / dataset_id / sim_version

    sc = sc_summary(simulation_results)
    opt = simulation_results.get("pit_optimizer")
    top3 = decision_report.get("top3", [])

    tyre_plan = tyre_plan_from_strategy(
        recommended_strategy=decision_report.get("recommended_strategy"),
        pit_optimizer=opt,
        sc_nominal_prob=float(sc.get("nominal_prob", 0.0)),
    )

    final_json = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": {
            "dataset_id": dataset_id,
            "parameters": raw_manifest.get("parameters", {}),
            "raw_summary": raw_manifest.get("raw_summary", {}),
            "processing_row_counts": processing_manifest.get("row_counts", {}),
            "processing_policy": processing_manifest.get("processing_policy", {}),
        },
        "model": {
            "model_version": metrics.get("model_version"),
            "selected_model": metrics.get("selected_model"),
            "dummy_summary": metrics["models"]["dummy_mean"]["summary"],
            "rf_summary": metrics["models"]["random_forest"]["summary"],
            "features": metrics.get("feature_cols", []),
        },
        "simulation": {
            "sim_version": sim_version,
            "N": simulation_results.get("N"),
            "seed": simulation_results.get("seed"),
            "alpha": simulation_results.get("alpha"),
            "decision_rule": decision_report.get("decision_rule"),
            "recommended_strategy": decision_report.get("recommended_strategy"),
            "top3": top3,
            "pit_optimizer": opt,
            "safety_car_model": sc["raw"],
            "sc_summary": {k: v for k, v in sc.items() if k != "raw"},
            "tyre_plan": tyre_plan,
        },
        "artifacts": {
            "decision_report": str((sim_dir / "decision_report.json").resolve()),
            "simulation_results": str((sim_dir / "simulation_results.json").resolve()),
            "mc_hist_png": str((fig_dir / "mc_hist.png").resolve()) if (fig_dir / "mc_hist.png").exists() else None,
            "mc_box_png": str((fig_dir / "mc_box.png").resolve()) if (fig_dir / "mc_box.png").exists() else None,
            "pit_optimizer_png": str((fig_dir / "pit_optimizer_score.png").resolve()) if (fig_dir / "pit_optimizer_score.png").exists() else None,
        },
    }

    (sim_dir / "final_report.json").write_text(
        json.dumps(final_json, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    frontend_run_dir = export_to_frontend(
        project_root=project_root,
        final_json=final_json,
        sim_dir=sim_dir,
        fig_dir=fig_dir,
    )

    p = raw_manifest.get("parameters", {})
    rs = raw_manifest.get("raw_summary", {})
    rc = processing_manifest.get("row_counts", {})
    dummy = final_json["model"]["dummy_summary"]
    rf = final_json["model"]["rf_summary"]
    tp = final_json["simulation"]["tyre_plan"]

    md = []
    md.append("# ARES — Final Report (V2)\n\n")

    md.append("## Executive Summary\n")
    md.append(
        f"- Caso: season **{p.get('season')}**, round **{p.get('round')}**, driver **{p.get('driver_id')}**\n"
    )
    md.append(
        f"- Modelo selecionado: **{final_json['model']['selected_model']}** "
        f"(RMSE={rf['rmse_mean']:.3f}s, MAE={rf['mae_mean']:.3f}s)\n"
    )
    md.append(
        f"- Simulacao: **N={final_json['simulation']['N']}**, "
        f"seed={final_json['simulation']['seed']}, alpha={final_json['simulation']['alpha']}\n"
    )
    md.append(f"- Recomendacao final: **{final_json['simulation']['recommended_strategy']}**\n")

    if opt:
        md.append(
            f"- Pit recomendado (1-stop otimizado): **Lap {opt['best_pit_lap']}** "
            f"(janela {opt['window']['start']}–{opt['window']['end']})\n"
        )

    md.append(
        f"- Safety Car (assuncao): clear={sc['clear_prob']:.2f}, nominal={sc['nominal_prob']:.2f}, "
        f"high_sc={sc['high_prob']:.2f} | dur={sc['duration_laps']} laps | "
        f"+{sc['penalty_per_lap_s']}s/lap\n"
    )

    md.append(
        f"- Tyre plan (heuristica): start **{tp['start_compound']}**, "
        f"stint2 **{tp['stints'][1]['compound']}**\n"
    )
    md.append("\n---\n\n")

    md.append("## Dataset\n")
    md.append(f"- raw laps: {rs.get('laps_count')} | raw pitstops: {rs.get('pitstops_count')}\n")
    md.append(
        f"- processing rows: {rc.get('before')} → {rc.get('after_clean')} "
        f"(pit={rc.get('removed_pit_in_out')}, iqr={rc.get('removed_outliers_iqr')}, "
        f"evt={rc.get('removed_event_laps')})\n"
    )
    md.append("\n---\n\n")

    md.append("## Model (Temporal validation)\n")
    md.append(
        f"- Dummy: MAE={dummy['mae_mean']:.3f}, RMSE={dummy['rmse_mean']:.3f}, R2={dummy['r2_mean']:.3f}\n"
    )
    md.append(
        f"- RandomForest: MAE={rf['mae_mean']:.3f}, RMSE={rf['rmse_mean']:.3f}, R2={rf['r2_mean']:.3f}\n"
    )
    md.append("\n---\n\n")

    md.append("## Tyre Advisor (Heuristica)\n")
    md.append(f"- Mode: {tp['mode']}\n")
    md.append(f"- Start compound: **{tp['start_compound']}**\n")
    md.append(f"- Stint 2 compound: **{tp['stints'][1]['compound']}**\n")
    if tp.get("pit_reference", {}).get("best_pit_lap"):
        md.append(f"- Reference pit lap: {tp['pit_reference']['best_pit_lap']}\n")
    md.append(f"- Assumptions: {tp['assumptions']['data_limitations']}\n")
    for note in tp.get("notes", []):
        md.append(f"  - {note}\n")
    md.append("\n---\n\n")

    md.append("## Monte Carlo + Decision (nominal)\n")
    md.append(f"- Decision rule: `{final_json['simulation']['decision_rule']}`\n")
    md.append("- Top ranking:\n")
    for item in top3:
        md.append(
            f"  - {item['strategy']}: score={item['score']:.2f}, "
            f"p50={item['p50']:.2f}s, p90={item['p90']:.2f}s\n"
        )
    md.append("\n---\n\n")

    md.append("## Figures\n")
    if final_json["artifacts"]["mc_box_png"]:
        md.append(f"- mc_box.png: `{final_json['artifacts']['mc_box_png']}`\n")
    if final_json["artifacts"]["mc_hist_png"]:
        md.append(f"- mc_hist.png: `{final_json['artifacts']['mc_hist_png']}`\n")
    if final_json["artifacts"]["pit_optimizer_png"]:
        md.append(f"- pit_optimizer_score.png: `{final_json['artifacts']['pit_optimizer_png']}`\n")

    md.append("\n---\n\n")
    md.append("## Artifacts\n")
    md.append(f"- decision_report.json: `{final_json['artifacts']['decision_report']}`\n")
    md.append(f"- simulation_results.json: `{final_json['artifacts']['simulation_results']}`\n")

    (sim_dir / "final_report.md").write_text("".join(md), encoding="utf-8")

    print("Final report gerado.")
    print("Markdown:", sim_dir / "final_report.md")
    print("JSON:", sim_dir / "final_report.json")
    print("Exportado para frontend:", frontend_run_dir)


if __name__ == "__main__":
    main()
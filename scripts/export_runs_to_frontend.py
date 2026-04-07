import json
import shutil
from pathlib import Path


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def safe_copy(src: Path, dst: Path):
    if src.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def export_runs():
    project_root = Path(__file__).resolve().parents[1]

    decisions_root = project_root / "reports" / "decisions"
    figures_root = project_root / "reports" / "figures"
    frontend_runs_root = project_root / "apps" / "web" / "public" / "runs"

    frontend_runs_root.mkdir(parents=True, exist_ok=True)

    exported_runs = []

    if not decisions_root.exists():
        raise FileNotFoundError(f"Pasta não encontrada: {decisions_root}")

    dataset_dirs = [p for p in decisions_root.iterdir() if p.is_dir() and p.name.startswith("ds_")]

    for dataset_dir in dataset_dirs:
        sim_dirs = [p for p in dataset_dir.iterdir() if p.is_dir() and p.name.startswith("sim_")]

        for sim_dir in sim_dirs:
            final_report_path = sim_dir / "final_report.json"

            if not final_report_path.exists():
                continue

            try:
                final_report = load_json(final_report_path)
            except Exception as e:
                print(f"[ERRO] Falha ao ler {final_report_path}: {e}")
                continue

            parameters = final_report.get("dataset", {}).get("parameters", {}) or {}
            simulation = final_report.get("simulation", {}) or {}

            season = str(parameters.get("season", "unknown")).strip()
            round_ = str(parameters.get("round", "unknown")).strip()
            driver_id = str(parameters.get("driver_id", "unknown")).strip().lower()
            sim_version = str(simulation.get("sim_version", sim_dir.name)).strip()

            target_dir = frontend_runs_root / season / f"r{round_}" / driver_id
            target_dir.mkdir(parents=True, exist_ok=True)

            # Copia o final_report.json
            safe_copy(final_report_path, target_dir / "final_report.json")

            # Copia figuras correspondentes
            fig_dir = figures_root / dataset_dir.name / sim_version
            safe_copy(fig_dir / "mc_hist.png", target_dir / "mc_hist.png")
            safe_copy(fig_dir / "mc_box.png", target_dir / "mc_box.png")
            safe_copy(fig_dir / "pit_optimizer_score.png", target_dir / "pit_optimizer_score.png")

            exported_runs.append({
                "season": int(season) if season.isdigit() else season,
                "round": int(round_) if round_.isdigit() else round_,
                "driver_id": driver_id,
                "dataset_id": dataset_dir.name,
                "sim_version": sim_version,
                "path": f"/runs/{season}/r{round_}/{driver_id}",
            })

            print(f"[OK] Exportado: {season} / r{round_} / {driver_id}")

    # Ordena o índice
    exported_runs.sort(
        key=lambda x: (
            str(x["season"]),
            str(x["round"]),
            str(x["driver_id"]),
        )
    )

    index_data = {
        "runs": exported_runs
    }

    index_path = frontend_runs_root / "index.json"
    index_path.write_text(
        json.dumps(index_data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("\nExportação finalizada.")
    print("Index:", index_path)
    print(f"Total de runs exportadas: {len(exported_runs)}")


if __name__ == "__main__":
    export_runs()
from __future__ import annotations

from pathlib import Path
import subprocess
import sys
import json


class ARESRunError(RuntimeError):
    """Erro amigável do ARES para mostrar no app (sem stack trace feio)."""
    pass


def _run_step(project_root: Path, rel_py: str) -> None:
    script_path = project_root / rel_py
    subprocess.run(
        [sys.executable, str(script_path)],
        check=True,
        cwd=str(project_root),
        capture_output=True,
        text=True
    )


def _latest_dataset_id(project_root: Path) -> str:
    raw_root = project_root / "data" / "raw"
    ds_dirs = [p for p in raw_root.iterdir() if p.is_dir() and p.name.startswith("ds_")]
    if not ds_dirs:
        raise ARESRunError("Nenhum dataset_id encontrado em data/raw/. Rode a ingestão primeiro.")
    latest = max(ds_dirs, key=lambda p: p.stat().st_mtime)
    return latest.name


def _processing_status(project_root: Path, dataset_id: str) -> dict | None:
    pm = project_root / "data" / "processed" / dataset_id / "processing_manifest.json"
    if not pm.exists():
        return None
    try:
        return json.loads(pm.read_text(encoding="utf-8"))
    except Exception:
        return None


def run_pipeline(project_root: Path) -> dict:
    """
    Roda pipeline completo.
    - Se processing_manifest.json indicar status=no_data -> para e retorna erro amigável.
    Retorna um dict com dataset_id/model/sim (quando ok).
    """
    # 1) ingest
    try:
        _run_step(project_root, "src/ingestion/ingest_race_data.py")
    except subprocess.CalledProcessError as e:
        raise ARESRunError(f"Ingestão falhou.\n{e.stderr or e.stdout or str(e)}")

    dataset_id = _latest_dataset_id(project_root)

    # 2) processing
    try:
        _run_step(project_root, "src/processing/process_race_data.py")
    except subprocess.CalledProcessError as e:
        raise ARESRunError(f"Processamento falhou.\n{e.stderr or e.stdout or str(e)}")

    status = _processing_status(project_root, dataset_id)
    if status and status.get("status") == "no_data":
        msg = status.get("message", "Sem dados para processar.")
        hint = status.get("hint", "")
        raise ARESRunError(f"{msg}\n{hint}".strip())

    # 3) train
    try:
        _run_step(project_root, "src/models/train_model.py")
    except subprocess.CalledProcessError as e:
        raise ARESRunError(f"Treinamento (ML) falhou.\n{e.stderr or e.stdout or str(e)}")

    # 4) simulation
    try:
        _run_step(project_root, "src/simulation/run_montecarlo.py")
    except subprocess.CalledProcessError as e:
        raise ARESRunError(f"Simulação (Monte Carlo) falhou.\n{e.stderr or e.stdout or str(e)}")

    # 5) report
    try:
        _run_step(project_root, "src/reporting/generate_report.py")
    except subprocess.CalledProcessError as e:
        raise ARESRunError(f"Relatório final falhou.\n{e.stderr or e.stdout or str(e)}")

    return {"dataset_id": dataset_id, "status": "ok"}
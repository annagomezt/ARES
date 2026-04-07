import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path

import requests

BASE = "https://api.jolpi.ca/ergast/f1"


def http_get_json(url: str, params: dict | None = None) -> dict:
    r = requests.get(url, params=params or {}, timeout=30)
    r.raise_for_status()
    return r.json()


def make_dataset_id(season: int, round_: int, driver_id: str) -> str:
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    raw = f"{season}-{round_}-{driver_id}-{ts}".encode("utf-8")
    digest = hashlib.sha256(raw).hexdigest()[:12]
    return f"ds_{season}_{round_}_{driver_id}_{ts}_{digest}"


def save_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def ingest(season: int, round_: int, driver_id: str, project_root: Path) -> str:
    dataset_id = make_dataset_id(season, round_, driver_id)

    raw_dir = project_root / "data" / "raw" / dataset_id
    raw_dir.mkdir(parents=True, exist_ok=True)

    laps_url = f"{BASE}/{season}/{round_}/drivers/{driver_id}/laps.json"
    pits_url = f"{BASE}/{season}/{round_}/drivers/{driver_id}/pitstops.json"

    laps_json = http_get_json(laps_url, params={"limit": 2000, "offset": 0})
    pits_json = http_get_json(pits_url, params={"limit": 2000, "offset": 0})

    save_json(raw_dir / "laps.json", laps_json)
    save_json(raw_dir / "pitstops.json", pits_json)

    def count_races(payload: dict) -> int:
        races = payload.get("MRData", {}).get("RaceTable", {}).get("Races", [])
        return len(races)

    def count_laps(payload: dict) -> int:
        races = payload.get("MRData", {}).get("RaceTable", {}).get("Races", [])
        if not races:
            return 0
        laps = races[0].get("Laps", [])
        return len(laps)

    def count_pits(payload: dict) -> int:
        races = payload.get("MRData", {}).get("RaceTable", {}).get("Races", [])
        if not races:
            return 0
        pits = races[0].get("PitStops", [])
        return len(pits)

    manifest = {
        "dataset_id": dataset_id,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": {
            "service": "jolpica-f1 (Ergast-compatible)",
            "base_url": BASE,
            "endpoints": {
                "laps": laps_url,
                "pitstops": pits_url,
            },
        },
        "parameters": {
            "season": season,
            "round": round_,
            "driver_id": driver_id,
        },
        "raw_files": {
            "laps_json": "laps.json",
            "pitstops_json": "pitstops.json",
        },
        "raw_summary": {
            "laps_races_found": count_races(laps_json),
            "pitstops_races_found": count_races(pits_json),
            "laps_count": count_laps(laps_json),
            "pitstops_count": count_pits(pits_json),
        },
        "notes": [
            "Raw data stored without transformation for auditability.",
            "Further processing will be stored under data/processed/<dataset_id>/",
        ],
    }

    save_json(raw_dir / "manifest.json", manifest)

    print("Ingestão concluída!")
    print("dataset_id:", dataset_id)
    print("raw_dir:", str(raw_dir))
    print("laps_count:", manifest["raw_summary"]["laps_count"])
    print("pitstops_count:", manifest["raw_summary"]["pitstops_count"])

    return dataset_id


if __name__ == "__main__":
    import os

    season = int(os.getenv("ARES_SEASON", "2025"))
    round_ = int(os.getenv("ARES_ROUND", "20"))
    driver_id = os.getenv("ARES_DRIVER", "norris")

    project_root = Path(__file__).resolve().parents[2]
    ingest(season, round_, driver_id, project_root)
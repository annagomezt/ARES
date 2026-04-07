import json
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def to_seconds(lap_time: str) -> float:
    minutes, sec = lap_time.split(":")
    return float(minutes) * 60 + float(sec)


def get_latest_dataset_id(project_root: Path) -> str:
    raw_root = project_root / "data" / "raw"
    ds_dirs = [p for p in raw_root.iterdir() if p.is_dir() and p.name.startswith("ds_")]
    if not ds_dirs:
        raise FileNotFoundError("Nenhum dataset_id encontrado em data/raw/")
    latest = max(ds_dirs, key=lambda p: p.stat().st_mtime)
    return latest.name


def parse_laps(laps_json: dict) -> pd.DataFrame:
    races = laps_json.get("MRData", {}).get("RaceTable", {}).get("Races", [])
    if not races:
        return pd.DataFrame(columns=["lap", "lap_time_s"])

    rows = []
    for lap in races[0].get("Laps", []):
        lap_no = int(lap["number"])
        t = lap["Timings"][0]["time"]
        rows.append({"lap": lap_no, "lap_time_s": to_seconds(t)})

    return pd.DataFrame(rows).sort_values("lap").reset_index(drop=True)


def parse_pit_laps(pit_json: dict) -> list[int]:
    races = pit_json.get("MRData", {}).get("RaceTable", {}).get("Races", [])
    if not races:
        return []
    pits = races[0].get("PitStops", [])
    return sorted([int(p["lap"]) for p in pits])


def add_stints(df: pd.DataFrame, pit_laps: list[int]) -> pd.DataFrame:
    stints = []
    for lap in df["lap"].tolist():
        stint_id = 1
        for pl in pit_laps:
            if lap > pl:
                stint_id += 1
        stints.append(stint_id)

    df = df.copy()
    df["stint"] = stints

    # lap_in_stint
    df["lap_in_stint"] = 0
    counters = {}
    for i, s in enumerate(df["stint"].tolist()):
        counters[s] = counters.get(s, 0) + 1
        df.loc[i, "lap_in_stint"] = counters[s]
    return df


def remove_pit_in_out(df: pd.DataFrame, pit_laps: list[int]) -> tuple[pd.DataFrame, int]:
    """
    Política B (parte 1):
    - remove pit-in: a própria volta do pit stop L
    - remove pit-out: a volta L+1 (se existir)
    """
    drop_idx = set()
    laps_set = set(df["lap"].tolist())

    for pl in pit_laps:
        if pl in laps_set:
            drop_idx.update(df.index[df["lap"] == pl].tolist())
        if (pl + 1) in laps_set:
            drop_idx.update(df.index[df["lap"] == (pl + 1)].tolist())

    out = df.drop(index=list(drop_idx)).reset_index(drop=True)
    return out, len(drop_idx)


def remove_outliers_iqr(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """
    Política B (parte 2):
    - remove outliers por stint com limite superior Q3 + 1.5*IQR
    """
    keep_idx = []
    for stint_id in sorted(df["stint"].unique()):
        g = df[df["stint"] == stint_id]
        if len(g) < 8:
            keep_idx.extend(g.index.tolist())
            continue

        q1 = g["lap_time_s"].quantile(0.25)
        q3 = g["lap_time_s"].quantile(0.75)
        iqr = q3 - q1
        upper = q3 + 1.5 * iqr

        keep_idx.extend(g[g["lap_time_s"] <= upper].index.tolist())

    keep_idx = sorted(set(keep_idx))
    out = df.loc[keep_idx].reset_index(drop=True)
    removed = len(df) - len(out)
    return out, removed


def detect_event_laps(df: pd.DataFrame, k: float = 2.0, min_run: int = 2) -> tuple[pd.DataFrame, int]:
    """
    Política B (parte 3):
    Heurística para voltas de "evento" (SC/VSC/tráfego extremo):
    - marca voltas muito acima da mediana do stint (med + k*IQR)
    - exige min_run voltas consecutivas
    """
    df = df.copy()
    df["is_event"] = False

    thresholds = {}
    for stint_id in sorted(df["stint"].unique()):
        g = df[df["stint"] == stint_id]
        if len(g) < 6:
            thresholds[stint_id] = None
            continue
        med = g["lap_time_s"].median()
        q1 = g["lap_time_s"].quantile(0.25)
        q3 = g["lap_time_s"].quantile(0.75)
        iqr = q3 - q1
        thresholds[stint_id] = med + k * iqr

    for stint_id, thr in thresholds.items():
        if thr is None:
            continue
        idx = df.index[(df["stint"] == stint_id) & (df["lap_time_s"] > thr)]
        df.loc[idx, "is_event"] = True

    event_idx = []
    current_run = []
    for i, row in df.sort_values("lap").iterrows():
        if row["is_event"]:
            current_run.append(i)
        else:
            if len(current_run) >= min_run:
                event_idx.extend(current_run)
            current_run = []
    if len(current_run) >= min_run:
        event_idx.extend(current_run)

    out = df.drop(index=event_idx).reset_index(drop=True)
    removed = len(event_idx)
    return out, removed


def build_features(df: pd.DataFrame, rolling_w: int = 3) -> pd.DataFrame:
    out = df.copy()

    out["delta_prev_lap_s"] = out["lap_time_s"].diff()

    out["rolling_mean_s"] = (
        out.groupby("stint")["lap_time_s"]
        .rolling(rolling_w)
        .mean()
        .reset_index(level=0, drop=True)
    )
    out["rolling_std_s"] = (
        out.groupby("stint")["lap_time_s"]
        .rolling(rolling_w)
        .std()
        .reset_index(level=0, drop=True)
    )

    out["stint_mean"] = out.groupby("stint")["lap_time_s"].transform("mean")
    out["stint_std"] = out.groupby("stint")["lap_time_s"].transform("std").replace(0, pd.NA)
    out["zscore_stint_pace"] = (out["lap_time_s"] - out["stint_mean"]) / out["stint_std"]

    stint_sizes = out.groupby("stint")["lap_in_stint"].transform("max")
    out["stint_age_ratio"] = out["lap_in_stint"] / stint_sizes

    out = out.drop(columns=["stint_mean", "stint_std"])
    return out


def main():
    project_root = Path(__file__).resolve().parents[2]  # .../ARES_TCC
    dataset_id = get_latest_dataset_id(project_root)

    raw_dir = project_root / "data" / "raw" / dataset_id
    processed_dir = project_root / "data" / "processed" / dataset_id
    processed_dir.mkdir(parents=True, exist_ok=True)

    laps_json = load_json(raw_dir / "laps.json")
    pit_json = load_json(raw_dir / "pitstops.json")
    ingest_manifest = load_json(raw_dir / "manifest.json")

    laps_df = parse_laps(laps_json)
    pit_laps = parse_pit_laps(pit_json)

    # ✅ Caso sem dados (Races: [])
    if laps_df.empty:
        processing_manifest = {
            "dataset_id": dataset_id,
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "status": "no_data",
            "message": "Sem dados de laps para season/round/driver. Verifique se o round existe para a temporada.",
            "hint": "Sugestão: selecione a corrida pelo nome (raceName) no app, em vez de round manual.",
            "source_manifest": ingest_manifest,
        }

        (processed_dir / "processing_manifest.json").write_text(
            json.dumps(processing_manifest, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )

        print("Sem laps para processar.")
        print("Manifest criado em:", processed_dir / "processing_manifest.json")
        return

    df = add_stints(laps_df, pit_laps)
    before = len(df)

    # Política B
    df, removed_pit = remove_pit_in_out(df, pit_laps)
    df, removed_iqr = remove_outliers_iqr(df)
    df, removed_event = detect_event_laps(df, k=2.0, min_run=2)

    after_clean = len(df)

    # features
    df = build_features(df, rolling_w=3)

    out_csv = processed_dir / "laps_processed.csv"
    df.to_csv(out_csv, index=False, encoding="utf-8")

    processing_manifest = {
        "dataset_id": dataset_id,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "ok",
        "source_manifest": ingest_manifest,
        "processing_policy": {
            "name": "Policy B",
            "steps": [
                "Remove pit-in (lap=L) and pit-out (lap=L+1) for each pit stop lap L",
                "Remove outliers per stint using upper bound Q3 + 1.5*IQR",
                "Remove event-like laps using threshold med + k*IQR with consecutive run constraint",
            ],
            "event_detection_params": {"k": 2.0, "min_run": 2},
            "rolling_window": 3,
        },
        "row_counts": {
            "before": before,
            "after_clean": after_clean,
            "removed_pit_in_out": removed_pit,
            "removed_outliers_iqr": removed_iqr,
            "removed_event_laps": removed_event,
        },
        "outputs": {
            "laps_processed_csv": str(out_csv.name),
        },
        "schema": list(df.columns),
    }

    (processed_dir / "processing_manifest.json").write_text(
        json.dumps(processing_manifest, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("Processamento concluído!")
    print("dataset_id:", dataset_id)
    print("raw:", raw_dir)
    print("processed:", processed_dir)
    print("rows before:", before)
    print("rows after :", after_clean)
    print("removed pit-in/out:", removed_pit)
    print("removed iqr      :", removed_iqr)
    print("removed event    :", removed_event)
    print("saved:", out_csv)


if __name__ == "__main__":
    main()
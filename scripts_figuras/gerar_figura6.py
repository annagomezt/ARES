import requests
import pandas as pd
import matplotlib.pyplot as plt

BASE = "https://api.jolpi.ca/ergast/f1"

def to_seconds(lap_time: str) -> float:
    minutes, sec = lap_time.split(":")
    return float(minutes) * 60 + float(sec)

def get_laps(season: int, round_: int, driver_id: str) -> pd.DataFrame:
    rows = []
    limit = 2000
    offset = 0

    while True:
        url = f"{BASE}/{season}/{round_}/drivers/{driver_id}/laps.json"
        r = requests.get(url, params={"limit": limit, "offset": offset}, timeout=30)
        r.raise_for_status()

        races = r.json()["MRData"]["RaceTable"]["Races"]
        if not races:
            break

        laps = races[0].get("Laps", [])
        if not laps:
            break

        for lap in laps:
            lap_no = int(lap["number"])
            t = lap["Timings"][0]["time"]
            rows.append({"lap": lap_no, "lap_time_s": to_seconds(t)})

        total = int(r.json()["MRData"]["total"])
        offset += limit
        if offset >= total:
            break

    return pd.DataFrame(rows).sort_values("lap").reset_index(drop=True)

def get_pit_laps(season: int, round_: int, driver_id: str) -> list[int]:
    rows = []
    limit = 2000
    offset = 0

    while True:
        url = f"{BASE}/{season}/{round_}/drivers/{driver_id}/pitstops.json"
        r = requests.get(url, params={"limit": limit, "offset": offset}, timeout=30)
        r.raise_for_status()

        races = r.json()["MRData"]["RaceTable"]["Races"]
        if not races:
            break

        pitstops = races[0].get("PitStops", [])
        if not pitstops:
            break

        for p in pitstops:
            rows.append(int(p["lap"]))

        total = int(r.json()["MRData"]["total"])
        offset += limit
        if offset >= total:
            break

    return sorted(rows)

def add_stints(df: pd.DataFrame, pit_laps: list[int]) -> pd.DataFrame:
    out = df.copy()
    stints = []
    for lap in out["lap"].tolist():
        stint_id = 1
        for pl in pit_laps:
            if lap > pl:
                stint_id += 1
        stints.append(stint_id)

    out["stint"] = stints
    return out

def light_clean(df: pd.DataFrame) -> pd.DataFrame:
    """
    Limpeza leve (igual à Figura 5):
    - remove outliers muito altos usando IQR por stint
    (sem remover 'pit-in/out' aqui, pois queremos ver a corrida inteira;
     mas você pode remover se preferir)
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

    return df.loc[sorted(set(keep_idx))].reset_index(drop=True)

def plot_figure6(df: pd.DataFrame, pit_laps: list[int], out_png: str):
    plt.figure()

    for stint_id in sorted(df["stint"].unique()):
        g = df[df["stint"] == stint_id].sort_values("lap")
        plt.plot(g["lap"], g["lap_time_s"], marker="o", linewidth=1, markersize=3, label=f"Stint {stint_id}")

    # marcar pit stops
    for pl in pit_laps:
        plt.axvline(x=pl, linewidth=2, linestyle="--")
        # anotação curta
        y_top = df["lap_time_s"].max()
        plt.text(pl + 0.3, y_top, f"Pit (Lap {pl})", rotation=90, va="top")

    plt.xlabel("Volta da corrida (lap)")
    plt.ylabel("Tempo de volta (s)")
    plt.title("Tempo de volta ao longo da corrida com pit stop marcado\nNorris – GP do México 2025")
    plt.legend()
    plt.grid(True, linewidth=0.5)

    plt.savefig(out_png, dpi=300, bbox_inches="tight")
    plt.close()

if __name__ == "__main__":
    season = 2025
    round_ = 20
    driver_id = "norris"

    laps = get_laps(season, round_, driver_id)
    pit_laps = get_pit_laps(season, round_, driver_id)

    if laps.empty:
        raise SystemExit("Não encontrei laps. Verifique season/round/driver_id.")

    df = add_stints(laps, pit_laps)
    df = light_clean(df)

    out_file = "figura6_tempo_por_volta_com_pit_norris_mexico_2025.png"
    plot_figure6(df, pit_laps, out_file)

    print(f"OK! Gerado: {out_file}")
    print("Pit stops (voltas):", pit_laps if pit_laps else "Nenhum")
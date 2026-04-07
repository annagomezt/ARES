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
            t = lap["Timings"][0]["time"]  # mm:ss.xxx
            rows.append({"lap": lap_no, "lap_time_s": to_seconds(t)})

        total = int(r.json()["MRData"]["total"])
        offset += limit
        if offset >= total:
            break

    return pd.DataFrame(rows).sort_values("lap").reset_index(drop=True)

def get_pitstops(season: int, round_: int, driver_id: str) -> list[int]:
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

    rows = sorted(rows)
    return rows

def add_stints(laps_df: pd.DataFrame, pit_laps: list[int]) -> pd.DataFrame:
    """
    Gera 'stint' e 'lap_in_stint' sem depender de apply/groupby complexos.
    Convenção: se pit na volta L, o novo stint começa em L+1.
    """
    df = laps_df.copy()

    # blindagem: se por algum motivo vier diferente
    if "lap" not in df.columns or "lap_time_s" not in df.columns:
        raise ValueError(f"laps_df precisa ter colunas ['lap','lap_time_s']. Veio: {list(df.columns)}")

    # calcula stint
    stints = []
    for lap in df["lap"].tolist():
        stint_id = 1
        for pl in pit_laps:
            if lap > pl:
                stint_id += 1
        stints.append(stint_id)

    df["stint"] = stints

    # calcula lap_in_stint
    df["lap_in_stint"] = 0
    counters = {}
    for i, stint_id in enumerate(df["stint"].tolist()):
        counters[stint_id] = counters.get(stint_id, 0) + 1
        df.loc[i, "lap_in_stint"] = counters[stint_id]

    return df

def light_clean(df: pd.DataFrame) -> pd.DataFrame:
    """
    Limpeza leve e robusta:
    - remove a última volta de cada stint (pit-in / anomalia comum)
    - remove outliers leves por stint via limite superior baseado em IQR (sem apply)
    """
    df = df.copy()

    # blindagem extra: se por algum motivo stint sumir, cria tudo como 1 stint
    if "stint" not in df.columns:
        df["stint"] = 1
        df["lap_in_stint"] = range(1, len(df) + 1)

    # 1) remover última volta de cada stint
    to_drop = []
    for stint_id in sorted(df["stint"].unique()):
        g = df[df["stint"] == stint_id]
        if len(g) > 3:
            to_drop.append(g.index.max())
    if to_drop:
        df = df.drop(index=to_drop)

    # 2) remover outliers por stint (IQR)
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

    df = df.loc[sorted(set(keep_idx))].reset_index(drop=True)
    return df

def plot_figure5(df: pd.DataFrame, out_png: str):
    # debug útil (pra você ver que está tudo certo)
    print("Colunas do DF antes do plot:", list(df.columns))
    print("Stints encontrados:", sorted(df["stint"].unique()))

    plt.figure()

    for stint_id in sorted(df["stint"].unique()):
        g = df[df["stint"] == stint_id].sort_values("lap_in_stint")
        plt.plot(
            g["lap_in_stint"],
            g["lap_time_s"],
            marker="o",
            linewidth=1,
            markersize=3,
            label=f"Stint {stint_id}"
        )

        # tendência linear por stint
        if len(g) >= 5:
            x = g["lap_in_stint"].values
            y = g["lap_time_s"].values
            x_s = pd.Series(x)
            y_s = pd.Series(y)
            a = x_s.cov(y_s) / x_s.var()
            b = y_s.mean() - a * x_s.mean()
            plt.plot(x, a * x + b, linewidth=2)

    plt.xlabel("Volta dentro do stint")
    plt.ylabel("Tempo de volta (s)")
    plt.title("Evolução do tempo de volta por stint (indicador de degradação)\nNorris – GP do México 2025")
    plt.legend()
    plt.grid(True, linewidth=0.5)

    plt.savefig(out_png, dpi=300, bbox_inches="tight")
    plt.close()

if __name__ == "__main__":
    season = 2025
    round_ = 20
    driver_id = "norris"

    laps = get_laps(season, round_, driver_id)
    pit_laps = get_pitstops(season, round_, driver_id)

    if laps.empty:
        raise SystemExit("Não encontrei laps. Verifique season/round/driver_id.")

    df = add_stints(laps, pit_laps)
    df = light_clean(df)

    out_file = "figura5_degradacao_norris_mexico_2025.png"
    plot_figure5(df, out_file)

    print(f"OK! Gerado: {out_file}")
    print("Pit stops (voltas):", pit_laps if pit_laps else "Nenhum")
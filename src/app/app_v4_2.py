import os
import json
import time
from pathlib import Path

import streamlit as st
import requests
import plotly.graph_objects as go
import numpy as np
import pandas as pd

from pipeline_runner import run_pipeline, ARESRunError


# ============================================================
# HTTP JSON robusto (evita JSONDecodeError)
# ============================================================
def get_json(url: str, params: dict | None = None, timeout: int = 30) -> dict:
    """
    GET robusto:
    - checa status_code
    - trata corpo não-JSON (HTML/vazio)
    - retry leve (2 tentativas) em erro temporário
    Retorna {} em falha.
    """
    for attempt in range(2):
        try:
            r = requests.get(url, params=params, timeout=timeout)

            if r.status_code != 200:
                # retry uma vez em falhas comuns
                if attempt == 0 and r.status_code in (429, 500, 502, 503, 504):
                    time.sleep(0.6)
                    continue
                return {}

            try:
                return r.json()
            except Exception:
                # não é JSON (às vezes HTML/blank)
                if attempt == 0:
                    time.sleep(0.6)
                    continue
                return {}
        except Exception:
            if attempt == 0:
                time.sleep(0.6)
                continue
            return {}

    return {}


# ============================================================
# Utils
# ============================================================
def _to_seconds(t: str) -> float:
    m, s = t.split(":")
    return float(m) * 60 + float(s)


# ============================================================
# Safety Car prior (V4.1: circuito-level, multi-driver sample)
# ============================================================
def _fetch_races_for_season(season: int) -> list[dict]:
    url = f"https://api.jolpi.ca/ergast/f1/{season}.json"
    data = get_json(url, timeout=30)
    return data.get("MRData", {}).get("RaceTable", {}).get("Races", [])


def _fetch_driver_laps(season: int, round_: int, driver_id: str) -> list[float]:
    url = f"https://api.jolpi.ca/ergast/f1/{season}/{round_}/drivers/{driver_id}/laps.json"
    data = get_json(url, params={"limit": 5000, "offset": 0}, timeout=30)

    races = data.get("MRData", {}).get("RaceTable", {}).get("Races", [])
    if not races:
        return []

    laps = races[0].get("Laps", [])
    out = []
    for lap in laps:
        timings = lap.get("Timings", [])
        if not timings:
            continue
        out.append(_to_seconds(timings[0]["time"]))
    return out


def _detect_event_clusters(lap_times: list[float], k: float = 2.0, min_run: int = 2) -> bool:
    if len(lap_times) < 10:
        return False

    arr = np.array(lap_times, dtype=float)
    med = float(np.median(arr))
    q1 = float(np.quantile(arr, 0.25))
    q3 = float(np.quantile(arr, 0.75))
    iqr = q3 - q1
    thr = med + k * iqr

    flags = arr > thr
    run = 0
    for f in flags:
        run = run + 1 if f else 0
        if run >= min_run:
            return True
    return False


@st.cache_data(show_spinner=False)
def estimate_sc_prob_by_circuit(
    season: int,
    circuit_id: str,
    years_back: int = 6,
    k: float = 2.0,
    min_run: int = 2
) -> dict:
    """
    Estima probabilidade de 'evento' (proxy SC/VSC/tráfego extremo) no circuito, usando anos anteriores.
    Evento no GP = existe event cluster em pelo menos UM piloto da amostra.
    """
    driver_pool = ["norris", "piastri", "hamilton", "leclerc", "russell", "verstappen"]

    seasons = [s for s in range(season - 1, max(1950, season - years_back) - 1, -1)]
    used = 0
    events = 0

    for s in seasons:
        races = _fetch_races_for_season(s)
        match = None
        for r in races:
            cid = r.get("Circuit", {}).get("circuitId", "")
            if cid == circuit_id:
                match = r
                break
        if not match:
            continue

        round_ = int(match["round"])

        found_event = False
        any_data = False

        for did in driver_pool:
            laps = _fetch_driver_laps(s, round_, did)
            if laps:
                any_data = True
                if _detect_event_clusters(laps, k=k, min_run=min_run):
                    found_event = True
                    break

        if not any_data:
            continue

        used += 1
        if found_event:
            events += 1

    if used == 0:
        return {
            "suggested_prob": None,
            "n_used": 0,
            "n_events": 0,
            "note": "Sem dados suficientes para estimar (API instável ou laps indisponíveis na amostra)."
        }

    prob = events / used
    return {
        "suggested_prob": float(prob),
        "n_used": int(used),
        "n_events": int(events),
        "note": "Proxy por event clusters (med + k*IQR) em amostra fixa; evento no GP se qualquer um apresentar cluster."
    }


# ============================================================
# UI (Papaya Edition)
# ============================================================
DRIVERS = [
    {"id": "norris", "name": "Lando Norris", "team": "McLaren", "abbr": "LN", "color": "#FF8000"},
    {"id": "piastri", "name": "Oscar Piastri", "team": "McLaren", "abbr": "OP", "color": "#FF8000"},
    {"id": "hamilton", "name": "Lewis Hamilton", "team": "Ferrari", "abbr": "LH", "color": "#DC0000"},
    {"id": "leclerc", "name": "Charles Leclerc", "team": "Ferrari", "abbr": "CL", "color": "#DC0000"},
    {"id": "russell", "name": "George Russell", "team": "Mercedes", "abbr": "GR", "color": "#00D2BE"},
    {"id": "verstappen", "name": "Max Verstappen", "team": "Red Bull", "abbr": "MV", "color": "#1E41FF"},
]


def style_css():
    st.markdown(
        """
        <style>
        :root{
          --papaya:#FF8000;
          --bd: rgba(255,255,255,0.10);
          --muted: rgba(255,255,255,0.65);
          --card: rgba(255,255,255,0.04);
          --text: rgba(255,255,255,0.92);
        }
        .block-container { padding-top: 1.0rem; padding-bottom: 2.0rem; max-width: 1200px; }

        .hero{
          border-radius: 26px;
          padding: 22px;
          border: 1px solid var(--bd);
          background:
            radial-gradient(820px 240px at 18% 0%, rgba(255,128,0,0.22), transparent 60%),
            radial-gradient(520px 240px at 92% 10%, rgba(255,255,255,0.06), transparent 60%),
            linear-gradient(180deg, rgba(255,255,255,0.03), rgba(255,255,255,0.015));
        }
        .hero-title{
          font-size: 2.5rem;
          font-weight: 950;
          letter-spacing: -0.045em;
          margin: 0;
          color: var(--text);
        }
        .hero-sub{
          margin-top: 6px;
          color: var(--muted);
          font-size: 1.02rem;
        }
        .pill{
          display:inline-block;
          padding: 6px 10px;
          border-radius: 999px;
          border: 1px solid rgba(255,128,0,0.35);
          background: rgba(255,128,0,0.10);
          color: rgba(255,255,255,0.86);
          font-size: 0.82rem;
          margin-right: 8px;
          margin-top: 10px;
        }

        .card{
          border: 1px solid var(--bd);
          border-radius: 18px;
          padding: 14px;
          background: var(--card);
        }
        .label { color: rgba(255,255,255,0.62); font-size: 0.9rem; }
        .kpi { font-size: 1.55rem; font-weight: 950; color: var(--text); }
        .small { color: rgba(255,255,255,0.68); font-size: 0.9rem; }

        .driver-card {
          border-radius: 18px;
          padding: 14px;
          border: 1px solid var(--bd);
          background: linear-gradient(135deg, rgba(255,255,255,0.05), rgba(255,255,255,0.02));
          transition: transform 120ms ease, border-color 120ms ease;
        }
        .driver-card:hover { transform: translateY(-2px); border-color: rgba(255,128,0,0.28); }
        .badge{
          display:inline-flex;
          align-items:center;
          justify-content:center;
          width: 52px; height: 52px;
          border-radius: 16px;
          font-weight: 950;
          font-size: 1.1rem;
          color: rgba(0,0,0,0.88);
          margin-bottom: 10px;
          box-shadow: 0 10px 26px rgba(0,0,0,0.25);
        }
        .dname { font-weight: 850; font-size: 1.0rem; margin-top: 2px; color: var(--text); }
        .dteam { color: rgba(255,255,255,0.65); font-size: 0.9rem; margin-top: -2px; }

        div.stButton > button {
          border-radius: 14px;
          border: 1px solid rgba(255,128,0,0.30);
          background: rgba(255,128,0,0.14);
          color: rgba(255,255,255,0.92);
          font-weight: 800;
          padding: 0.65rem 0.9rem;
        }
        div.stButton > button:hover {
          border-color: rgba(255,128,0,0.45);
          background: rgba(255,128,0,0.20);
        }
        </style>
        """,
        unsafe_allow_html=True
    )


def kpi_card(label: str, value: str, foot: str = ""):
    st.markdown(
        f"""
        <div class="card">
          <div class="label">{label}</div>
          <div class="kpi">{value}</div>
          <div class="small">{foot}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def safe_image(path_like, caption: str = ""):
    if not path_like:
        return
    p = Path(str(path_like))
    if p.exists() and p.is_file():
        st.image(str(p), caption=caption, width="stretch")
    else:
        st.warning(f"Imagem nao encontrada: {p}")


def fmt_s(x: float) -> str:
    s = f"{x:,.2f}"
    s = s.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{s}s"


@st.cache_data(show_spinner=False)
def fetch_races(season: int) -> list[dict]:
    url = f"https://api.jolpi.ca/ergast/f1/{season}.json"
    data = get_json(url, timeout=30)
    return data.get("MRData", {}).get("RaceTable", {}).get("Races", [])


def plot_pit_optimizer(opt: dict):
    laps = opt["curve"]["lap"]
    scores = opt["curve"]["score"]
    best = opt["best_pit_lap"]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=laps, y=scores, mode="lines+markers", name="Score"))
    fig.add_vline(x=best, line_dash="dash")
    fig.update_layout(
        title="Pit Optimizer — Score vs Lap (1-stop)",
        xaxis_title="Volta do pit",
        yaxis_title="Score (p50 + alpha(p90−p50))",
        height=360,
        margin=dict(l=10, r=10, t=45, b=10),
    )
    return fig


def list_executions(project_root: Path, limit: int = 60) -> list[dict]:
    base = project_root / "reports" / "decisions"
    if not base.exists():
        return []

    items = []
    ds_dirs = [p for p in base.iterdir() if p.is_dir() and p.name.startswith("ds_")]
    for ds in ds_dirs:
        sim_dirs = [p for p in ds.iterdir() if p.is_dir() and p.name.startswith("sim_mc_")]
        for sim in sim_dirs:
            frj = sim / "final_report.json"
            if not frj.exists():
                continue
            try:
                final = load_json(frj)
                p = final["dataset"]["parameters"]
                rec = final["simulation"]["recommended_strategy"]
                pit = final["simulation"].get("pit_optimizer", {}).get("best_pit_lap", None)
                label = f"{p.get('season')} R{p.get('round')} • {p.get('driver_id')} • {rec} • pit={pit} • {sim.name}"
                items.append({
                    "label": label,
                    "dataset_id": ds.name,
                    "sim_version": sim.name,
                    "final_json": frj,
                    "final_md": sim / "final_report.md",
                    "folder": sim
                })
            except Exception:
                continue

    items.sort(key=lambda x: x["folder"].stat().st_mtime, reverse=True)
    return items[:limit]


# ============================================================
# Racecraft (Undercut / Overcut) helpers
# ============================================================
@st.cache_data(show_spinner=False)
def fetch_laps_api(season: int, round_: int, driver_id: str) -> pd.DataFrame:
    url = f"https://api.jolpi.ca/ergast/f1/{season}/{round_}/drivers/{driver_id}/laps.json"
    data = get_json(url, params={"limit": 5000, "offset": 0}, timeout=30)
    races = data.get("MRData", {}).get("RaceTable", {}).get("Races", [])
    if not races:
        return pd.DataFrame(columns=["lap", "lap_time_s"])

    rows = []
    for lap in races[0].get("Laps", []):
        num = int(lap["number"])
        t = lap.get("Timings", [{}])[0].get("time")
        if not t:
            continue
        rows.append({"lap": num, "lap_time_s": _to_seconds(t)})

    return pd.DataFrame(rows).sort_values("lap").reset_index(drop=True)


@st.cache_data(show_spinner=False)
def fetch_pitstops_api(season: int, round_: int, driver_id: str) -> list[int]:
    url = f"https://api.jolpi.ca/ergast/f1/{season}/{round_}/drivers/{driver_id}/pitstops.json"
    data = get_json(url, params={"limit": 2000, "offset": 0}, timeout=30)
    races = data.get("MRData", {}).get("RaceTable", {}).get("Races", [])
    if not races:
        return []
    pits = races[0].get("PitStops", [])
    return sorted({int(p["lap"]) for p in pits if "lap" in p})


def build_gap_df(a: pd.DataFrame, b: pd.DataFrame) -> pd.DataFrame:
    if a.empty or b.empty:
        return pd.DataFrame(columns=["lap", "cum_a", "cum_b", "gap_a_minus_b"])

    m = a.merge(b, on="lap", suffixes=("_a", "_b"))
    if m.empty:
        return pd.DataFrame(columns=["lap", "cum_a", "cum_b", "gap_a_minus_b"])

    m = m.sort_values("lap").reset_index(drop=True)
    m["cum_a"] = m["lap_time_s_a"].cumsum()
    m["cum_b"] = m["lap_time_s_b"].cumsum()
    m["gap_a_minus_b"] = m["cum_a"] - m["cum_b"]
    return m[["lap", "cum_a", "cum_b", "gap_a_minus_b"]]


def estimate_tyre_gain(a: pd.DataFrame, pit_lap: int, window: int = 3) -> float:
    pre = a[a["lap"].between(max(1, pit_lap - window), pit_lap - 1)]
    post = a[a["lap"].between(pit_lap + 1, pit_lap + window)]
    if len(pre) < 2 or len(post) < 2:
        return 0.0
    return float(pre["lap_time_s"].median() - post["lap_time_s"].median())


def mc_undercut_probability(
    a: pd.DataFrame,
    b: pd.DataFrame,
    pit_lap_a: int,
    pit_loss_s: float = 21.5,
    gain_per_lap_s: float = 0.35,
    gain_horizon_laps: int = 6,
    n: int = 4000,
    seed: int = 42
) -> dict:
    rng = np.random.default_rng(seed)

    m = a.merge(b, on="lap", suffixes=("_a", "_b")).sort_values("lap").reset_index(drop=True)
    if m.empty:
        return {"p_pass": 0.0, "note": "Sem voltas comuns entre pilotos."}

    laps = m["lap"].to_numpy()
    if pit_lap_a not in set(laps.tolist()):
        return {"p_pass": 0.0, "note": "pit_lap fora do intervalo de voltas comuns."}

    base_a = m["lap_time_s_a"].to_numpy()
    base_b = m["lap_time_s_b"].to_numpy()

    resid_a = (base_a - np.median(base_a))
    resid_b = (base_b - np.median(base_b))

    pit_idx = int(np.where(laps == pit_lap_a)[0][0])
    end_idx = min(len(laps) - 1, pit_idx + gain_horizon_laps)

    pass_count = 0
    for _ in range(n):
        sim_a = base_a + rng.choice(resid_a, size=len(laps), replace=True)
        sim_b = base_b + rng.choice(resid_b, size=len(laps), replace=True)

        sim_a[pit_idx] += pit_loss_s
        if gain_per_lap_s > 0:
            sim_a[pit_idx + 1:end_idx + 1] -= gain_per_lap_s

        if (sim_a.cumsum()[end_idx] - sim_b.cumsum()[end_idx]) < 0:
            pass_count += 1

    return {
        "p_pass": float(pass_count / n),
        "horizon_end_lap": int(laps[end_idx]),
        "note": "Proxy undercut: pit loss + ganho pneus, com ruído bootstrap em lap times."
    }


def mc_overcut_probability(
    a: pd.DataFrame,
    b: pd.DataFrame,
    pit_lap_b: int,
    pit_loss_s: float = 21.5,
    push_gain_s: float = 0.25,
    horizon_laps: int = 4,
    n: int = 4000,
    seed: int = 123
) -> dict:
    rng = np.random.default_rng(seed)

    m = a.merge(b, on="lap", suffixes=("_a", "_b")).sort_values("lap").reset_index(drop=True)
    if m.empty:
        return {"p_pass": 0.0, "note": "Sem voltas comuns entre pilotos."}

    laps = m["lap"].to_numpy()
    if pit_lap_b not in set(laps.tolist()):
        return {"p_pass": 0.0, "note": "pit_lap do oponente fora do intervalo comum."}

    base_a = m["lap_time_s_a"].to_numpy()
    base_b = m["lap_time_s_b"].to_numpy()

    resid_a = (base_a - np.median(base_a))
    resid_b = (base_b - np.median(base_b))

    pit_idx = int(np.where(laps == pit_lap_b)[0][0])
    end_idx = min(len(laps) - 1, pit_idx + horizon_laps)

    pass_count = 0
    for _ in range(n):
        sim_a = base_a + rng.choice(resid_a, size=len(laps), replace=True)
        sim_b = base_b + rng.choice(resid_b, size=len(laps), replace=True)

        sim_b[pit_idx] += pit_loss_s
        if push_gain_s > 0:
            sim_a[pit_idx:end_idx + 1] -= push_gain_s

        if (sim_a.cumsum()[end_idx] - sim_b.cumsum()[end_idx]) < 0:
            pass_count += 1

    return {
        "p_pass": float(pass_count / n),
        "horizon_end_lap": int(laps[end_idx]),
        "note": "Proxy overcut: oponente paga pit loss, A faz push por algumas voltas."
    }

def scan_best_undercut_window(
    a_laps: pd.DataFrame,
    b_laps: pd.DataFrame,
    lap_min: int,
    lap_max: int,
    pit_loss_s: float,
    gain_per_lap_s: float,
    horizon_laps: int,
    sims: int,
    seed: int,
    step: int = 1
) -> pd.DataFrame:
    """
    Varre pit laps e retorna top N melhores por probabilidade de undercut.
    """
    rows = []
    for pit_lap in range(lap_min, lap_max + 1, step):
        res = mc_undercut_probability(
            a=a_laps,
            b=b_laps,
            pit_lap_a=int(pit_lap),
            pit_loss_s=float(pit_loss_s),
            gain_per_lap_s=float(gain_per_lap_s),
            gain_horizon_laps=int(horizon_laps),
            n=int(sims),
            seed=int(seed + pit_lap)  # muda seed pra não ficar idêntico
        )
        rows.append({
            "pit_lap": pit_lap,
            "p_pass": float(res["p_pass"]),
            "end_lap": int(res.get("horizon_end_lap", pit_lap + horizon_laps))
        })
    df = pd.DataFrame(rows).sort_values("p_pass", ascending=False).reset_index(drop=True)
    return df


def heatmap_undercut(
    a_laps: pd.DataFrame,
    b_laps: pd.DataFrame,
    pit_laps: list[int],
    gains: list[float],
    pit_loss_s: float,
    horizon_laps: int,
    sims: int,
    seed: int
) -> tuple[pd.DataFrame, go.Figure]:
    """
    Heatmap: eixo X = pit lap, eixo Y = ganho pneus (s/lap), valor = probabilidade de undercut.
    """
    Z = []
    for g in gains:
        row = []
        for pl in pit_laps:
            res = mc_undercut_probability(
                a=a_laps,
                b=b_laps,
                pit_lap_a=int(pl),
                pit_loss_s=float(pit_loss_s),
                gain_per_lap_s=float(g),
                gain_horizon_laps=int(horizon_laps),
                n=int(sims),
                seed=int(seed + pl + int(g * 100))
            )
            row.append(float(res["p_pass"]))
        Z.append(row)

    z = np.array(Z, dtype=float)
    df = pd.DataFrame(z, index=[round(g, 2) for g in gains], columns=pit_laps)

    fig = go.Figure(
        data=go.Heatmap(
            z=df.values,
            x=df.columns,
            y=df.index,
            colorbar=dict(title="P(pass)"),
            hovertemplate="pit=%{x}<br>gain=%{y}s/lap<br>p=%{z:.2f}<extra></extra>"
        )
    )
    fig.update_layout(
        title="Heatmap — Probabilidade de undercut (P(pass))",
        xaxis_title="Volta do pit (A)",
        yaxis_title="Ganho pneus (s/lap)",
        height=420,
        margin=dict(l=10, r=10, t=50, b=10),
    )
    return df, fig


def executive_summary_text(
    recommended_strategy: str,
    pit_lap: str,
    window_start: str,
    window_end: str,
    p50: float,
    p90: float,
    sc_prob: float
) -> list[str]:
    """
    3 bullets, bem produto, sem jargão.
    """
    risk = p90 - p50
    bullets = [
        f"**Faça:** {recommended_strategy} com pit em **L{pit_lap}** (janela **{window_start}–{window_end}**).",
        f"**Por quê:** melhor equilíbrio entre desempenho e risco (p50={p50:.1f}s, p90={p90:.1f}s, spread={risk:.1f}s).",
        f"**Atenção:** nesta pista o Safety Car estimado é **{sc_prob:.2f}**; se subir muito, reavalie para estratégia mais robusta."
    ]
    return bullets

# ============================================================
# MAIN
# ============================================================
def main():
    st.set_page_config(page_title="ARES V4", layout="wide")
    style_css()

    st.markdown(
        """
        <div class="hero">
          <div class="hero-title">ARES — V4.2 Papaya Edition</div>
          <div class="hero-sub">
            Selecione corrida e piloto → otimize o pit → simule cenários (Safety Car) → analise racecraft (undercut/overcut).
          </div>
          <div>
            <span class="pill">Pit Optimizer</span>
            <span class="pill">Monte Carlo multi-cenário</span>
            <span class="pill">SC auto por pista</span>
            <span class="pill">Racecraft</span>
            <span class="pill">Histórico + Explorer</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.write("")

    project_root = Path(__file__).resolve().parents[2]
    if "driver_choice" not in st.session_state:
        st.session_state["driver_choice"] = DRIVERS[0]["id"]

    # Sidebar inputs
    st.sidebar.header("Inputs")
    season = st.sidebar.number_input("Season", 1950, 2100, 2025, 1)

    races = fetch_races(int(season))
    if not races:
        st.sidebar.error("Sem corridas encontradas (API pode estar instável).")
        st.stop()

    race_options = [(int(r["round"]), f"R{r['round']} — {r['raceName']} ({r.get('date','')})") for r in races]
    round_by_label = {label: rnd for rnd, label in race_options}
    race_by_label = {label: r for (rnd, label), r in zip(race_options, races)}

    labels = [label for _, label in race_options]
    selected_race_label = st.sidebar.selectbox("Race", labels, index=0)
    round_ = int(round_by_label[selected_race_label])
    race_obj = race_by_label[selected_race_label]
    circuit_id = race_obj.get("Circuit", {}).get("circuitId", "")

    st.sidebar.markdown("---")
    driver_ids = [d["id"] for d in DRIVERS]
    driver_choice = st.sidebar.selectbox(
        "Driver",
        driver_ids,
        format_func=lambda x: next(dd["name"] for dd in DRIVERS if dd["id"] == x),
        index=driver_ids.index(st.session_state["driver_choice"])
    )
    st.session_state["driver_choice"] = driver_choice

    st.sidebar.markdown("---")
    st.sidebar.subheader("Monte Carlo")
    mc_n = st.sidebar.slider("N", 1000, 50000, 20000, 1000)
    mc_seed = st.sidebar.number_input("Seed", 0, 999999, 42, 1)
    alpha = st.sidebar.slider("alpha", 0.0, 1.0, 0.35, 0.05)

    st.sidebar.markdown("---")
    st.sidebar.subheader("Safety Car Intel (Auto)")

    prior = estimate_sc_prob_by_circuit(int(season), circuit_id, years_back=6, k=2.0, min_run=2)
    if (not prior) or prior.get("n_used", 0) == 0:
        st.sidebar.warning("API instável agora. Usando fallback SC=0.12")
        suggested = 0.12
    else:
        suggested = prior["suggested_prob"] if prior["suggested_prob"] is not None else 0.12

    st.sidebar.caption(f"Nesta pista, SC estimado: {suggested:.2f}  (eventos: {prior.get('n_events',0)}/{prior.get('n_used',0)})")
    st.sidebar.caption(prior.get("note", ""))

    advanced = st.sidebar.checkbox("Avancado / Override manual", value=False)
    if "sc_prob_value" not in st.session_state:
        st.session_state["sc_prob_value"] = float(suggested)

    if not advanced:
        sc_prob = float(suggested)
        st.session_state["sc_prob_value"] = float(suggested)
    else:
        sc_prob = st.sidebar.slider("SC prob (override)", 0.0, 1.0, float(st.session_state["sc_prob_value"]), 0.01)
        st.session_state["sc_prob_value"] = float(sc_prob)

    sc_duration = st.sidebar.slider("SC dur (laps)", 0, 20, 6, 1)
    sc_penalty = st.sidebar.slider("SC penalty (s/lap)", 0.0, 10.0, 3.0, 0.1)

    run_sidebar = st.sidebar.button("Run ARES", type="primary")

    # Big buttons
    c_run, c_open = st.columns([1, 1])
    with c_run:
        run_main = st.button("Run ARES", type="primary")
    with c_open:
        open_last = st.button("Open last run")

    run = run_sidebar or run_main

    # Driver cards
    st.subheader("Drivers")
    cols = st.columns(3)
    for i, d in enumerate(DRIVERS):
        with cols[i % 3]:
            st.markdown(
                f"""
                <div class="driver-card">
                  <div class="badge" style="background:{d['color']}">{d['abbr']}</div>
                  <div class="dname">{d['name']}</div>
                  <div class="dteam">{d['team']}</div>
                </div>
                """,
                unsafe_allow_html=True
            )
            if st.button(f"Selecionar {d['name']}", key=f"pick_{d['id']}"):
                st.session_state["driver_choice"] = d["id"]
                st.rerun()

    # Run pipeline
    if run:
        os.environ["ARES_SEASON"] = str(int(season))
        os.environ["ARES_ROUND"] = str(int(round_))
        os.environ["ARES_DRIVER"] = str(driver_choice)

        os.environ["ARES_MC_N"] = str(int(mc_n))
        os.environ["ARES_MC_SEED"] = str(int(mc_seed))
        os.environ["ARES_ALPHA"] = str(float(alpha))

        os.environ["ARES_SC_PROB"] = str(float(sc_prob))
        os.environ["ARES_SC_DURATION_LAPS"] = str(int(sc_duration))
        os.environ["ARES_SC_PENALTY_PER_LAP"] = str(float(sc_penalty))

        try:
            with st.spinner("Rodando pipeline completo do ARES (V4.2)..."):
                run_pipeline(project_root)
            st.success("Execucao concluida.")
        except ARESRunError as e:
            st.error("Falha na execucao.")
            st.info(str(e))
            st.stop()

    # History
    st.divider()
    st.subheader("Historico de execucoes (V4.2)")
    execs = list_executions(project_root, limit=60)
    if not execs:
        st.info("Sem execucoes ainda.")
        return

    if open_last:
        chosen_exec = execs[0]
    else:
        chosen = st.selectbox("Selecione uma execucao", options=[e["label"] for e in execs], index=0)
        chosen_exec = next(e for e in execs if e["label"] == chosen)

    colA, colB = st.columns([1, 2])
    with colA:
        if st.button("Abrir pasta no Explorer"):
            try:
                os.startfile(str(chosen_exec["folder"]))
            except Exception as ex:
                st.error(f"Falha ao abrir pasta: {ex}")
    with colB:
        st.caption(f"Pasta: {chosen_exec['folder']}")

    final = load_json(chosen_exec["final_json"])
    final_md = chosen_exec["final_md"]

    p = final["dataset"]["parameters"]
    top3 = final["simulation"]["top3"]
    best = top3[0]
    opt = final["simulation"].get("pit_optimizer", {})
    pit_lap = opt.get("best_pit_lap", "-")
    risk = float(best["p90"] - best["p50"])

    st.subheader("Race Engineer Briefing")
    b1, b2, b3, b4 = st.columns(4)
    with b1:
        kpi_card("Recommended", final["simulation"]["recommended_strategy"], "nominal scenario")
    with b2:
        kpi_card("Best pit lap", str(pit_lap),
                 f"window: {opt.get('window',{}).get('start','-')}–{opt.get('window',{}).get('end','-')}")
    with b3:
        kpi_card("p50 / p90", f"{fmt_s(best['p50'])} / {fmt_s(best['p90'])}", "mediana vs cauda")
    with b4:
        kpi_card("Risk spread", fmt_s(risk), "p90 - p50")

    tab0, tab1, tab2, tab3, tab4 = st.tabs(["Resumo", "Pit Optimizer", "Monte Carlo", "Racecraft", "Report"])

    with tab0:
        st.subheader("Resumo executivo (10 segundos)")

        # pega infos principais do relatório
        rec = final["simulation"]["recommended_strategy"]
        p50 = float(best["p50"])
        p90 = float(best["p90"])

        pit_lap_str = str(opt.get("best_pit_lap", "-"))
        win = opt.get("window", {}) if opt else {}
        wstart = str(win.get("start", "-"))
        wend = str(win.get("end", "-"))

        #sc_prob usado (do lado esquerdo) - se tiver em sessão, usa; senão default
        sc_prob_used = float(st.session_state.get("sc_prob_value", 0.12))

        bullets = executive_summary_text(rec, pit_lap_str, wstart, wend, p50, p90, sc_prob_used)
        for b in bullets:
            st.markdown

        st.markdown("---")
        st.subheader("O que o ARES fez automaticamente")
        st.markdown(
            """
            - Selecionou corrida e piloto  
            - Estimou Safety Car por histórico do circuito (proxy)  
            - Otimizou pit stop (score risco)  
            - Rodou Monte Carlo para comparar estratégias  
            - Gerou briefing e evidências (figuras + ranking) 
            """
        )

    with tab1:
        if opt and opt.get("curve"):
            st.plotly_chart(plot_pit_optimizer(opt), use_container_width=True)
            safe_image(final["artifacts"].get("pit_optimizer_png"), caption="pit_optimizer_score.png")
        else:
            st.info("Sem pit optimizer.")

    with tab2:
        st.caption("Top ranking (nominal)")
        st.dataframe(
            [{"strategy": it["strategy"], "score": it["score"], "p50": it["p50"], "p90": it["p90"]} for it in top3],
            width="stretch",
            hide_index=True
        )
        safe_image(final["artifacts"].get("mc_box_png"), caption="mc_box.png")
        safe_image(final["artifacts"].get("mc_hist_png"), caption="mc_hist.png")

    with tab3:
        st.subheader("Racecraft — Undercut / Overcut (multi-car)")

        opp_options = [d["id"] for d in DRIVERS if d["id"] != p.get("driver_id")]
        opponent = st.selectbox(
            "Oponente",
            opp_options,
            format_func=lambda x: next(dd["name"] for dd in DRIVERS if dd["id"] == x)
        )

        a_laps = fetch_laps_api(int(p.get("season")), int(p.get("round")), str(p.get("driver_id")))
        b_laps = fetch_laps_api(int(p.get("season")), int(p.get("round")), opponent)

        if a_laps.empty or b_laps.empty:
            st.warning("Nao foi possivel obter lap times para um dos pilotos nessa corrida (API instável).")
        else:
            a_pits = fetch_pitstops_api(int(p.get("season")), int(p.get("round")), str(p.get("driver_id")))
            b_pits = fetch_pitstops_api(int(p.get("season")), int(p.get("round")), opponent)

            gap_df = build_gap_df(a_laps, b_laps)
            if gap_df.empty:
                st.warning("Sem voltas comuns suficientes para calcular gap.")
            else:
                fig_gap = go.Figure()
                fig_gap.add_trace(go.Scatter(x=gap_df["lap"], y=gap_df["gap_a_minus_b"], mode="lines", name="Gap (A-B)"))
                fig_gap.add_hline(y=0, line_dash="dash")
                fig_gap.update_layout(
                    title="Gap por volta (tempo acumulado A - B)",
                    xaxis_title="Volta",
                    yaxis_title="Gap (s)  [negativo = A na frente]",
                    height=360,
                    margin=dict(l=10, r=10, t=45, b=10),
                )
                st.plotly_chart(fig_gap, use_container_width=True)
                st.caption(f"A = {p.get('driver_id')} | B = {opponent}")
                st.write(f"Pits A: {a_pits if a_pits else 'nenhum'} | Pits B: {b_pits if b_pits else 'nenhum'}")

                st.markdown("---")
                st.subheader("Auto-Find — melhor janela de undercut (A)")

                auto_find = st.checkbox("Encontrar automaticamente a melhor janela de undercut", value=False)

                # limites de busca (mais seguro que varrer tudo)
                lap_min_scan = int(gap_df["lap"].min()) + 2
                lap_max_scan = int(gap_df["lap"].max()) - 2

                if auto_find:
                    with st.spinner("Varredura em andamento (pode levar alguns segundos)..."):
                        scan_df = scan_best_undercut_window(
                            a_laps=a_laps,
                            b_laps=b_laps,
                            lap_min=lap_min_scan,
                            lap_max=lap_max_scan,
                            pit_loss_s=float(pit_loss),
                            gain_per_lap_s=float(gain_per_lap),
                            horizon_laps=int(horizon),
                            sims=min(int(sims), 2500),  # segura tempo
                            seed=int(mc_seed),
                            step=1
                        )

                    st.success("Top 3 janelas de undercut (por probabilidade)")
                    st.dataframe(scan_df.head(3), width="stretch", hide_index=True)

                    best_pit = int(scan_df.iloc[0]["pit_lap"])
                    st.info(f"Sugestão automática: **Pit em L{best_pit}** (maior P(pass))")

                st.markdown("---")
                st.subheader("Heatmap — pit lap × ganho pneus → P(pass)")

                show_heatmap = st.checkbox("Mostrar heatmap (pode demorar um pouco)", value=False)

                if show_heatmap:
                    # grids pequenos para performance
                    pit_grid = list(range(lap_min_scan, min(lap_min_scan + 16, lap_max_scan + 1), 1))
                    gain_grid = [round(x, 2) for x in np.linspace(0.10, 0.90, 9)]  # 9 linhas

                    with st.spinner("Gerando heatmap..."):
                        _, fig_hm = heatmap_undercut(
                        a_laps=a_laps,
                        b_laps=b_laps,
                        pit_laps=pit_grid,
                        gains=gain_grid,
                        pit_loss_s=float(pit_loss),
                        horizon_laps=int(horizon),
                        sims=1200,  # fixo pra não explodir tempo
                        seed=int(mc_seed),
                    )

                    st.plotly_chart(fig_hm, use_container_width=True)
                    st.caption("Dica: valores mais altos (P(pass) maior) indicam combinação mais forte de undercut.")

                st.markdown("---")
                st.subheader("Undercut (A para primeiro)")

                default_gain = 0.35
                if a_pits:
                    default_gain = float(np.clip(estimate_tyre_gain(a_laps, a_pits[0], window=3), 0.10, 1.20))

                pit_loss = st.slider("Pit loss (s)", 15.0, 30.0, 21.5, 0.5)
                gain_per_lap = st.slider("Ganho pneus (s/lap)", 0.0, 1.5, float(default_gain), 0.05)
                horizon = st.slider("Horizonte (laps apos pit)", 2, 12, 6, 1)
                sims = st.slider("Simulacoes (MC)", 1000, 12000, 4000, 500)

                lap_min = int(gap_df["lap"].min())
                lap_max = int(gap_df["lap"].max())
                pit_lap_a = st.slider("Volta do pit (A)", lap_min + 1, lap_max - 2, min(lap_min + 10, lap_max - 2), 1)

                res_u = mc_undercut_probability(
                    a=a_laps,
                    b=b_laps,
                    pit_lap_a=int(pit_lap_a),
                    pit_loss_s=float(pit_loss),
                    gain_per_lap_s=float(gain_per_lap),
                    gain_horizon_laps=int(horizon),
                    n=int(sims),
                    seed=int(mc_seed),
                )
                st.success(f"Prob. de undercut funcionar: {res_u['p_pass']*100:.1f}% (ate lap {res_u['horizon_end_lap']})")
                st.caption(res_u["note"])

                st.markdown("---")
                st.subheader("Overcut (A fica, B para)")

                if not b_pits:
                    st.info("Oponente sem pit stop registrado (ou dados indisponiveis).")
                else:
                    pit_lap_b = st.selectbox("Pit do oponente (B)", b_pits)
                    push_gain = st.slider("Push gain (s/lap)", 0.0, 1.0, 0.25, 0.05)
                    horizon_o = st.slider("Horizonte overcut (laps)", 2, 10, 4, 1)

                    res_o = mc_overcut_probability(
                        a=a_laps,
                        b=b_laps,
                        pit_lap_b=int(pit_lap_b),
                        pit_loss_s=float(pit_loss),
                        push_gain_s=float(push_gain),
                        horizon_laps=int(horizon_o),
                        n=int(sims),
                        seed=123
                    )
                    st.success(f"Prob. de overcut funcionar: {res_o['p_pass']*100:.1f}% (ate lap {res_o['horizon_end_lap']})")
                    st.caption(res_o["note"])

    with tab4:
        if final_md.exists():
            st.code(final_md.read_text(encoding="utf-8"), language="markdown")
        else:
            st.warning("final_report.md nao encontrado.")

    st.caption(f"dataset_id: {chosen_exec['dataset_id']} • sim_version: {chosen_exec['sim_version']}")


if __name__ == "__main__":
    main()
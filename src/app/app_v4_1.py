import os
import json
from pathlib import Path

import streamlit as st
import requests
import plotly.graph_objects as go
import numpy as np
import pandas as pd

from pipeline_runner import run_pipeline, ARESRunError


# ============================================================
# SC PRIOR (EMBUTIDO) — Safety Car probability auto-estimada
# (V4.1: circuito-level, multi-driver sample)
# ============================================================
def _to_seconds(t: str) -> float:
    m, s = t.split(":")
    return float(m) * 60 + float(s)


def _fetch_races_for_season(season: int) -> list[dict]:
    url = f"https://api.jolpi.ca/ergast/f1/{season}.json"
    return requests.get(url, timeout=30).json().get("MRData", {}).get("RaceTable", {}).get("Races", [])


def _fetch_driver_laps(season: int, round_: int, driver_id: str) -> list[float]:
    url = f"https://api.jolpi.ca/ergast/f1/{season}/{round_}/drivers/{driver_id}/laps.json"
    data = requests.get(url, params={"limit": 5000, "offset": 0}, timeout=30).json()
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
    import numpy as np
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
    (Proxy robusta e independente do piloto selecionado.)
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

        # Evento se QUALQUER driver na amostra tiver cluster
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
            "note": "Sem dados suficientes para estimar (laps indisponiveis na amostra para anos anteriores)."
        }

    prob = events / used
    return {
        "suggested_prob": float(prob),
        "n_used": int(used),
        "n_events": int(events),
        "note": "Proxy por event clusters (med + k*IQR) em amostra fixa de pilotos; evento no GP se qualquer um apresentar cluster."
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
    data = requests.get(url, timeout=30).json()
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


def main():
    st.set_page_config(page_title="ARES V4", layout="wide")
    style_css()

    st.markdown(
        """
        <div class="hero">
          <div class="hero-title">ARES — V4.1 Papaya Edition</div>
          <div class="hero-sub">
            Selecione corrida e piloto → otimize o pit → simule cenários (Safety Car) → receba a recomendação com risco.
          </div>
          <div>
            <span class="pill">Pit Optimizer</span>
            <span class="pill">Monte Carlo multi-cenário</span>
            <span class="pill">SC auto por pista</span>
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
        st.sidebar.error("Sem corridas encontradas.")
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
    suggested = prior["suggested_prob"] if prior["suggested_prob"] is not None else 0.12

    st.sidebar.caption(f"Nesta pista, SC estimado: {suggested:.2f}  (eventos: {prior['n_events']}/{prior['n_used']})")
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
            with st.spinner("Rodando pipeline completo do ARES (V4.1)..."):
                run_pipeline(project_root)
            st.success("Execucao concluida.")
        except ARESRunError as e:
            st.error("Falha na execucao.")
            st.info(str(e))
            st.stop()

    # History
    st.divider()
    st.subheader("Historico de execucoes (V4.1)")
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

    # Briefing cards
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

    tab1, tab2, tab3 = st.tabs(["Pit Optimizer", "Monte Carlo", "Report"])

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
        if final_md.exists():
            st.code(final_md.read_text(encoding="utf-8"), language="markdown")
        else:
            st.warning("final_report.md nao encontrado.")

    st.caption(f"dataset_id: {chosen_exec['dataset_id']} • sim_version: {chosen_exec['sim_version']}")


if __name__ == "__main__":
    main()
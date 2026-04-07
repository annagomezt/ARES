import os
import json
from pathlib import Path

import streamlit as st
import requests
import plotly.graph_objects as go

from pipeline_runner import run_pipeline, ARESRunError


# ============================================================
# SC PRIOR (EMBUTIDO) — Safety Car probability auto-estimada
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
    # threshold = med + k*IQR ; evento se tiver min_run consecutivas acima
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
    driver_id: str,
    years_back: int = 5,
    k: float = 2.0,
    min_run: int = 2
) -> dict:
    """
    Estima probabilidade de 'evento' (proxy para SC/VSC/tráfego extremo) no circuito,
    usando anos anteriores e o piloto selecionado.
    """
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
        laps = _fetch_driver_laps(s, round_, driver_id)
        if not laps:
            continue

        used += 1
        if _detect_event_clusters(laps, k=k, min_run=min_run):
            events += 1

    if used == 0:
        return {
            "suggested_prob": None,
            "n_used": 0,
            "n_events": 0,
            "seasons_checked": seasons,
            "note": "Sem dados suficientes para estimar (laps indisponiveis para o piloto em anos anteriores)."
        }

    prob = events / used
    return {
        "suggested_prob": float(prob),
        "n_used": int(used),
        "n_events": int(events),
        "seasons_checked": seasons,
        "note": "Proxy por event clusters (med + k*IQR) com min_run voltas consecutivas acima do threshold."
    }


# ============================================================
# APP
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
        .block-container { padding-top: 1.0rem; padding-bottom: 2.0rem; }
        .title { font-size: 2.05rem; font-weight: 900; letter-spacing: -0.03em; }
        .subtitle { color: rgba(255,255,255,0.65); margin-top: -0.2rem; }

        .card {
            border: 1px solid rgba(255,255,255,0.10);
            border-radius: 18px;
            padding: 14px 14px 12px 14px;
            background: rgba(255,255,255,0.03);
        }
        .kpi { font-size: 1.55rem; font-weight: 900; }
        .label { color: rgba(255,255,255,0.62); font-size: 0.9rem; }
        .small { color: rgba(255,255,255,0.68); font-size: 0.9rem; }

        .driver-card {
            border-radius: 18px;
            padding: 14px;
            border: 1px solid rgba(255,255,255,0.10);
            background: linear-gradient(135deg, rgba(255,255,255,0.05), rgba(255,255,255,0.02));
            transition: transform 120ms ease, border-color 120ms ease;
        }
        .driver-card:hover {
            transform: translateY(-2px);
            border-color: rgba(255,255,255,0.18);
        }
        .badge {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 52px;
            height: 52px;
            border-radius: 16px;
            font-weight: 900;
            font-size: 1.1rem;
            letter-spacing: 0.02em;
            color: rgba(0,0,0,0.85);
            margin-bottom: 10px;
        }
        .dname { font-weight: 800; font-size: 1.0rem; margin-top: 2px; }
        .dteam { color: rgba(255,255,255,0.65); font-size: 0.9rem; margin-top: -2px; }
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


def fmt_s(x: float) -> str:
    s = f"{x:,.2f}"
    s = s.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{s}s"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def safe_image(path_like, caption: str = "", stretch: bool = True):
    if not path_like:
        return
    p = Path(str(path_like))
    if p.exists() and p.is_file():
        st.image(str(p), caption=caption, width=("stretch" if stretch else "content"))
    else:
        st.warning(f"Imagem nao encontrada: {p}")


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
        height=380,
        margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


def make_ranking_table(top3: list[dict]) -> list[dict]:
    rows = []
    for i, it in enumerate(top3, start=1):
        rows.append({
            "#": i,
            "Strategy": it["strategy"],
            "Score": round(it["score"], 2),
            "p50 (s)": round(it["p50"], 2),
            "p90 (s)": round(it["p90"], 2),
            "std (s)": round(it.get("std", 0.0), 2),
        })
    return rows


def load_simulation_results(final: dict) -> dict | None:
    sim_path = final.get("artifacts", {}).get("simulation_results")
    if not sim_path:
        return None
    p = Path(sim_path)
    if not p.exists():
        return None
    return load_json(p)


def make_robustness_table(simres: dict) -> list[dict]:
    out = []
    scenarios = simres.get("scenarios", {})
    for scen, strat_map in scenarios.items():
        for strat, obj in strat_map.items():
            s = obj["summary"]
            out.append({
                "Scenario": scen,
                "Strategy": strat,
                "SC prob": obj["params"]["sc_prob"],
                "Score": round(obj["score"], 2),
                "p50": round(s["p50"], 2),
                "p90": round(s["p90"], 2),
                "std": round(s["std"], 2),
            })
    out.sort(key=lambda r: (r["Scenario"], r["Score"]))
    return out


def list_executions(project_root: Path, limit: int = 40) -> list[dict]:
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
                label = f"{p.get('season')} R{p.get('round')} • {p.get('driver_id')} • {rec} • {sim.name}"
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
    st.set_page_config(page_title="ARES V3.2", layout="wide")
    style_css()

    st.markdown('<div class="title">ARES — Strategy Product (V3.2)</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtitle">SC auto-estimada por circuito • Monte Carlo multi-cenario • Pit Optimizer • Historico</div>',
        unsafe_allow_html=True
    )

    project_root = Path(__file__).resolve().parents[2]
    if "driver_choice" not in st.session_state:
        st.session_state["driver_choice"] = DRIVERS[0]["id"]

    # Sidebar
    st.sidebar.header("Selecao")
    season = st.sidebar.number_input("Season", 1950, 2100, 2025, 1)

    races = fetch_races(int(season))
    if not races:
        st.sidebar.error("Sem corridas encontradas para essa temporada.")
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
    st.sidebar.subheader("Piloto")
    driver_ids = [d["id"] for d in DRIVERS]
    driver_choice = st.sidebar.selectbox(
        "Driver",
        driver_ids,
        format_func=lambda x: next(dd["name"] for dd in DRIVERS if dd["id"] == x),
        index=driver_ids.index(st.session_state["driver_choice"])
    )
    st.session_state["driver_choice"] = driver_choice
    dmeta = next(d for d in DRIVERS if d["id"] == driver_choice)
    st.sidebar.markdown(f"**{dmeta['name']}**")
    st.sidebar.caption(dmeta["team"])

    st.sidebar.markdown("---")
    st.sidebar.subheader("Simulacao")
    mc_n = st.sidebar.slider("N (simulacoes)", 1000, 50000, 20000, 1000)
    mc_seed = st.sidebar.number_input("Seed", 0, 999999, 42, 1)
    alpha = st.sidebar.slider("alpha (risco)", 0.0, 1.0, 0.35, 0.05)

    st.sidebar.markdown("---")
    st.sidebar.subheader("Safety Car (auto + override)")
    prior = estimate_sc_prob_by_circuit(
        season=int(season),
        circuit_id=circuit_id,
        driver_id=driver_choice,
        years_back=5,
        k=2.0,
        min_run=2
    )
    suggested = prior["suggested_prob"]
    if suggested is None:
        suggested = 0.10

    st.sidebar.caption(f"Sugestao (proxy): {suggested:.2f} | dados: {prior['n_events']}/{prior['n_used']}")
    st.sidebar.caption(prior.get("note", ""))

    override_sc = st.sidebar.checkbox("Override manual", value=False)

    if "sc_prob_value" not in st.session_state:
        st.session_state["sc_prob_value"] = float(suggested)

    if not override_sc:
        st.session_state["sc_prob_value"] = float(suggested)

    sc_prob = st.sidebar.slider("Probabilidade de SC", 0.0, 1.0, float(st.session_state["sc_prob_value"]), 0.01)
    st.session_state["sc_prob_value"] = float(sc_prob)

    sc_duration = st.sidebar.slider("Duracao (laps)", 0, 20, 6, 1)
    sc_penalty = st.sidebar.slider("Penalidade (s/lap)", 0.0, 10.0, 3.0, 0.1)

    st.sidebar.markdown("---")
    run = st.sidebar.button("Run ARES", type="primary")

    # Driver cards
    st.subheader("Escolha um piloto (cards)")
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
            with st.spinner("Rodando pipeline completo do ARES (V3.2)..."):
                run_pipeline(project_root)
            st.success("Pipeline finalizado.")
        except ARESRunError as e:
            st.error("Nao foi possivel concluir essa execucao do ARES.")
            st.info(str(e))
            st.stop()

    # History
    st.divider()
    st.subheader("Historico de execucoes")

    execs = list_executions(project_root, limit=50)
    if not execs:
        st.info("Ainda nao ha execucoes com final_report.json.")
        return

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
    simres = load_simulation_results(final)

    p = final["dataset"]["parameters"]
    rf = final["model"]["rf_summary"]
    rc = final["dataset"]["processing_row_counts"]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Caso", f"{p.get('season')} • R{p.get('round')}", f"driver: {p.get('driver_id')}")
    with c2:
        kpi_card("Modelo", final["model"]["selected_model"], f"RMSE={rf['rmse_mean']:.3f}s • MAE={rf['mae_mean']:.3f}s")
    with c3:
        kpi_card("Recomendacao", final["simulation"]["recommended_strategy"], f"alpha={final['simulation']['alpha']}")
    with c4:
        kpi_card("Processamento", f"{rc.get('before')} → {rc.get('after_clean')}",
                 f"pit={rc.get('removed_pit_in_out')} iqr={rc.get('removed_outliers_iqr')} evt={rc.get('removed_event_laps')}")

    tab1, tab2, tab3, tab4 = st.tabs(["Pit Optimizer", "Monte Carlo", "Modelo", "Relatorio"])

    with tab1:
        opt = final["simulation"].get("pit_optimizer")
        if opt:
            st.success(f"Melhor pit (1-stop): Lap {opt['best_pit_lap']} | janela {opt['window']['start']}–{opt['window']['end']}")
            st.plotly_chart(plot_pit_optimizer(opt), use_container_width=True)
            safe_image(final["artifacts"].get("pit_optimizer_png"), caption="pit_optimizer_score.png")
        else:
            st.info("Sem pit optimizer nesta execucao.")

    with tab2:
        top3 = final["simulation"]["top3"]
        best = top3[0]
        st.subheader("Briefing (nominal)")
        st.success(
            f"Recomendacao: {final['simulation']['recommended_strategy']} | "
            f"score={best['score']:.2f} | p50={fmt_s(best['p50'])} | p90={fmt_s(best['p90'])}"
        )

        st.caption("Ranking (nominal)")
        st.dataframe(make_ranking_table(top3), width="stretch", hide_index=True)

        st.subheader("Robustez por cenarios (Safety Car)")
        if simres and simres.get("scenarios"):
            st.dataframe(make_robustness_table(simres), width="stretch", hide_index=True)
        else:
            st.info("Sem cenarios multiplos nesta execucao.")

        cA, cB = st.columns(2)
        with cA:
            safe_image(final["artifacts"].get("mc_box_png"), caption="mc_box.png")
        with cB:
            safe_image(final["artifacts"].get("mc_hist_png"), caption="mc_hist.png")

    with tab3:
        st.write("Dummy:", final["model"]["dummy_summary"])
        st.write("RF:", final["model"]["rf_summary"])
        st.write("Features:", final["model"]["features"])

    with tab4:
        if final_md.exists():
            st.code(final_md.read_text(encoding="utf-8"), language="markdown")
        else:
            st.warning("final_report.md nao encontrado nesta execucao.")

    st.caption(f"dataset_id: {chosen_exec['dataset_id']} • sim_version: {chosen_exec['sim_version']}")


if __name__ == "__main__":
    main()
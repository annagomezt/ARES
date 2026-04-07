import os
import json
from pathlib import Path

import streamlit as st

from pipeline_runner import run_pipeline, ARESRunError


# -----------------------------
# UI / Styling
# -----------------------------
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


# -----------------------------
# Data / Reports
# -----------------------------
def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


DRIVERS = [
    {"id": "norris", "name": "Lando Norris", "team": "McLaren", "abbr": "LN", "color": "#FF8000"},
    {"id": "piastri", "name": "Oscar Piastri", "team": "McLaren", "abbr": "OP", "color": "#FF8000"},
    {"id": "hamilton", "name": "Lewis Hamilton", "team": "Ferrari", "abbr": "LH", "color": "#DC0000"},
    {"id": "leclerc", "name": "Charles Leclerc", "team": "Ferrari", "abbr": "CL", "color": "#DC0000"},
    {"id": "russell", "name": "George Russell", "team": "Mercedes", "abbr": "GR", "color": "#00D2BE"},
    {"id": "verstappen", "name": "Max Verstappen", "team": "Red Bull", "abbr": "MV", "color": "#1E41FF"},
]


def find_latest_final_report(project_root: Path):
    base = project_root / "reports" / "decisions"
    if not base.exists():
        return None

    ds_dirs = [p for p in base.iterdir() if p.is_dir() and p.name.startswith("ds_")]
    if not ds_dirs:
        return None

    latest_ds = max(ds_dirs, key=lambda p: p.stat().st_mtime)
    sim_dirs = [p for p in latest_ds.iterdir() if p.is_dir() and p.name.startswith("sim_mc_")]
    if not sim_dirs:
        return None

    latest_sim = max(sim_dirs, key=lambda p: p.stat().st_mtime)
    final_json = latest_sim / "final_report.json"
    final_md = latest_sim / "final_report.md"
    if not final_json.exists():
        return None
    return latest_ds.name, latest_sim.name, final_json, final_md


# -----------------------------
# App
# -----------------------------
def main():
    st.set_page_config(page_title="ARES (Produto)", layout="wide")
    style_css()

    st.markdown('<div class="title">ARES — Strategy Product</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtitle">Selecione corrida e piloto → rode o pipeline → veja recomendação e evidências</div>',
        unsafe_allow_html=True
    )

    project_root = Path(__file__).resolve().parents[2]  # .../ARES_TCC

    if "driver_choice" not in st.session_state:
        st.session_state["driver_choice"] = DRIVERS[0]["id"]

    # -----------------------------
    # Sidebar
    # -----------------------------
    st.sidebar.header("Parâmetros")
    season = st.sidebar.number_input("Season", min_value=1950, max_value=2100, value=2025, step=1)
    round_ = st.sidebar.number_input("Round", min_value=1, max_value=30, value=20, step=1)

    st.sidebar.markdown("---")
    st.sidebar.subheader("Piloto")

    driver_ids = [d["id"] for d in DRIVERS]
    driver_choice = st.sidebar.selectbox(
        "Driver",
        options=driver_ids,
        format_func=lambda x: next(dd["name"] for dd in DRIVERS if dd["id"] == x),
        index=driver_ids.index(st.session_state["driver_choice"])
    )
    st.session_state["driver_choice"] = driver_choice
    dmeta = next(d for d in DRIVERS if d["id"] == driver_choice)

    st.sidebar.markdown(f"**{dmeta['name']}**")
    st.sidebar.caption(dmeta["team"])

    run = st.sidebar.button("🚀 Run ARES", type="primary")

    # -----------------------------
    # Driver cards (premium)
    # -----------------------------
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

    # -----------------------------
    # Run pipeline (com erro bonito)
    # -----------------------------
    if run:
        os.environ["ARES_SEASON"] = str(int(season))
        os.environ["ARES_ROUND"] = str(int(round_))
        os.environ["ARES_DRIVER"] = str(st.session_state["driver_choice"])

        try:
            with st.spinner("Rodando pipeline completo do ARES..."):
                run_pipeline(project_root)
            st.success("Pipeline finalizado! Carregando relatório mais recente...")
        except ARESRunError as e:
            st.error("Não foi possível concluir essa execução do ARES.")
            st.info(str(e))
            st.stop()

    # -----------------------------
    # Load latest report
    # -----------------------------
    latest = find_latest_final_report(project_root)
    if not latest:
        st.info("Ainda não há relatório final. Clique em **Run ARES**.")
        return

    dataset_id, sim_version, final_json, final_md = latest
    final = load_json(final_json)

    st.divider()

    # -----------------------------
    # KPI Cards
    # -----------------------------
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        p = final["dataset"]["parameters"]
        kpi_card("Caso", f"{p.get('season')} • R{p.get('round')}", f"driver: {p.get('driver_id')}")
    with c2:
        rf = final["model"]["rf_summary"]
        kpi_card("Modelo", final["model"]["selected_model"], f"MAE={rf['mae_mean']:.3f}s • RMSE={rf['rmse_mean']:.3f}s")
    with c3:
        kpi_card("Recomendação", final["simulation"]["recommended_strategy"], f"α={final['simulation']['alpha']}")
    with c4:
        rc = final["dataset"]["processing_row_counts"]
        kpi_card(
            "Processamento",
            f"{rc.get('before')} → {rc.get('after_clean')}",
            f"pit={rc.get('removed_pit_in_out')} iqr={rc.get('removed_outliers_iqr')} evt={rc.get('removed_event_laps')}"
        )

    # -----------------------------
    # Tabs
    # -----------------------------
    tab1, tab2, tab3 = st.tabs(["📊 Resultados", "🧠 Modelo", "🧾 Relatório"])

    with tab1:
        st.subheader("Ranking e decisão")
        st.json(final["simulation"]["top3"])

        st.subheader("Figuras Monte Carlo")
        fig_box = Path(final["artifacts"]["mc_box_png"]) if final["artifacts"]["mc_box_png"] else None
        fig_hist = Path(final["artifacts"]["mc_hist_png"]) if final["artifacts"]["mc_hist_png"] else None

        cc1, cc2 = st.columns(2)
        with cc1:
            st.markdown("**Boxplot (risco)**")
            if fig_box and fig_box.exists():
                st.image(str(fig_box), use_container_width=True)
            else:
                st.warning("mc_box.png não encontrado.")
        with cc2:
            st.markdown("**Histograma (distribuição)**")
            if fig_hist and fig_hist.exists():
                st.image(str(fig_hist), use_container_width=True)
            else:
                st.warning("mc_hist.png não encontrado.")

    with tab2:
        st.subheader("Métricas do modelo")
        st.write("Dummy:", final["model"]["dummy_summary"])
        st.write("RF:", final["model"]["rf_summary"])

        st.subheader("Features")
        st.write(final["model"]["features"])

    with tab3:
        st.subheader("final_report.md")
        if final_md.exists():
            st.code(final_md.read_text(encoding="utf-8"), language="markdown")
        else:
            st.warning("final_report.md não encontrado.")

    st.caption(f"dataset_id: {dataset_id} • sim_version: {sim_version}")


if __name__ == "__main__":
    main()
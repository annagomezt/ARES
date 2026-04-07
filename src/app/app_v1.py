import json
from pathlib import Path
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
import joblib


# -----------------------------
# Helpers (load artifacts)
# -----------------------------
def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))

def list_dataset_ids(project_root: Path) -> list[str]:
    base = project_root / "reports" / "decisions"
    if not base.exists():
        return []
    return sorted([p.name for p in base.iterdir() if p.is_dir() and p.name.startswith("ds_")], reverse=True)

def list_sim_versions(project_root: Path, dataset_id: str) -> list[str]:
    base = project_root / "reports" / "decisions" / dataset_id
    if not base.exists():
        return []
    return sorted([p.name for p in base.iterdir() if p.is_dir() and p.name.startswith("sim_mc_")], reverse=True)

def get_latest_model_dir(project_root: Path, dataset_id: str) -> Path:
    model_root = project_root / "models" / dataset_id
    dirs = [p for p in model_root.iterdir() if p.is_dir() and p.name.startswith("model_")]
    if not dirs:
        raise FileNotFoundError("Nenhum model_version encontrado em models/<dataset_id>/")
    return max(dirs, key=lambda p: p.stat().st_mtime)

def style_css():
    st.markdown(
        """
        <style>
        .block-container { padding-top: 1.2rem; padding-bottom: 2rem; }
        .title { font-size: 2rem; font-weight: 800; letter-spacing: -0.02em; }
        .subtitle { color: #9aa0a6; margin-top: -0.2rem; }
        .card {
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 18px;
            padding: 16px 16px 14px 16px;
            background: rgba(255,255,255,0.03);
        }
        .kpi { font-size: 1.6rem; font-weight: 800; }
        .label { color: #9aa0a6; font-size: 0.9rem; }
        .small { color: #b0b6bd; font-size: 0.9rem; }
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
# Monte Carlo utilities
# -----------------------------
def monte_carlo_total_time(
    base_pred: np.ndarray,
    residuals: np.ndarray,
    pit_laps: list[int],
    pit_loss_mu: float,
    pit_loss_sigma: float,
    n: int,
    seed: int
) -> np.ndarray:
    rng = np.random.default_rng(seed)
    T = np.zeros(n)
    n_laps = len(base_pred)

    for i in range(n):
        noise = rng.choice(residuals, size=n_laps, replace=True)
        lap_times = base_pred + noise
        pit_losses = rng.normal(pit_loss_mu, pit_loss_sigma, size=len(pit_laps)).sum()
        T[i] = float(lap_times.sum() + pit_losses)

    return T

def summarize(T: np.ndarray) -> dict:
    return {
        "mean": float(np.mean(T)),
        "std": float(np.std(T)),
        "p50": float(np.quantile(T, 0.50)),
        "p90": float(np.quantile(T, 0.90)),
    }

def score_risk(p50: float, p90: float, alpha: float) -> float:
    return float(p50 + alpha * (p90 - p50))

# -----------------------------
# Pit Optimizer (grid search)
# -----------------------------
@st.cache_data(show_spinner=False)
def optimize_one_stop(
    project_root_str: str,
    dataset_id: str,
    alpha: float,
    pit_loss_mu: float,
    pit_loss_sigma: float,
    N_per_lap: int,
    seed: int
) -> dict:
    project_root = Path(project_root_str)

    processed_dir = project_root / "data" / "processed" / dataset_id
    df = pd.read_csv(processed_dir / "laps_processed.csv").sort_values("lap").reset_index(drop=True)

    model_dir = get_latest_model_dir(project_root, dataset_id)
    metrics = load_json(model_dir / "metrics.json")
    feature_cols = metrics["feature_cols"]

    model = joblib.load(model_dir / "model.pkl")
    residuals_df = pd.read_csv(model_dir / "residuals.csv")
    residuals = residuals_df["residual"].values

    df_model = df.dropna(subset=feature_cols + ["lap_time_s"]).copy()
    X = df_model[feature_cols]
    base_pred = model.predict(X)

    total_laps = int(df["lap"].max())

    # janela automática elegante: 20% a 80% da corrida
    start = max(2, int(round(total_laps * 0.20)))
    end = min(total_laps - 2, int(round(total_laps * 0.80)))

    scores = []
    p50s = []
    p90s = []
    laps = list(range(start, end + 1))

    for pit_lap in laps:
        T = monte_carlo_total_time(
            base_pred=base_pred,
            residuals=residuals,
            pit_laps=[pit_lap],
            pit_loss_mu=pit_loss_mu,
            pit_loss_sigma=pit_loss_sigma,
            n=N_per_lap,
            seed=seed + pit_lap
        )
        s = summarize(T)
        sc = score_risk(s["p50"], s["p90"], alpha)
        scores.append(sc)
        p50s.append(s["p50"])
        p90s.append(s["p90"])

    best_idx = int(np.argmin(scores))
    best_lap = laps[best_idx]

    return {
        "window": {"start": start, "end": end, "total_laps": total_laps},
        "alpha": alpha,
        "pit_loss_mu": pit_loss_mu,
        "pit_loss_sigma": pit_loss_sigma,
        "N_per_lap": N_per_lap,
        "best_lap": best_lap,
        "best_score": float(scores[best_idx]),
        "best_p50": float(p50s[best_idx]),
        "best_p90": float(p90s[best_idx]),
        "curve": {
            "lap": laps,
            "score": scores,
            "p50": p50s,
            "p90": p90s
        }
    }

def plot_score_curve(opt: dict):
    laps = opt["curve"]["lap"]
    scores = opt["curve"]["score"]
    best_lap = opt["best_lap"]
    best_score = opt["best_score"]

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=laps, y=scores, mode="lines", name="Score"))
    fig.add_vline(x=best_lap, line_dash="dash")
    fig.add_annotation(x=best_lap, y=best_score, text=f"Best lap = {best_lap}", showarrow=True, yshift=12)
    fig.update_layout(
        title="Pit Optimizer — Score vs Lap (1-stop)",
        xaxis_title="Volta do pit stop",
        yaxis_title="Score (p50 + α(p90−p50))",
        height=420,
        margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


# -----------------------------
# App
# -----------------------------
def main():
    st.set_page_config(page_title="ARES App", layout="wide")
    style_css()

    st.markdown('<div class="title">ARES — Autonomous Racing Engineering System</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">App de estratégia: ML + Monte Carlo + recomendação + otimização do pit stop</div>', unsafe_allow_html=True)

    project_root = Path(__file__).resolve().parents[2]  # .../ARES_TCC

    # Sidebar selection
    st.sidebar.header("Seleção de execução")
    datasets = list_dataset_ids(project_root)
    if not datasets:
        st.error("Nenhuma execução encontrada. Rode o pipeline primeiro (ingest → process → train → montecarlo → report).")
        return

    dataset_id = st.sidebar.selectbox("dataset_id", datasets, index=0)
    sim_versions = list_sim_versions(project_root, dataset_id)
    sim_version = st.sidebar.selectbox("sim_version", sim_versions, index=0)

    report_dir = project_root / "reports" / "decisions" / dataset_id / sim_version
    final_json_path = report_dir / "final_report.json"
    if not final_json_path.exists():
        st.error("final_report.json não encontrado para esta execução.")
        return

    final = load_json(final_json_path)

    # Top KPIs
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        p = final["dataset"]["parameters"]
        kpi_card("Caso", f"{p.get('season')} • R{p.get('round')}", f"driver: {p.get('driver_id')}")
    with c2:
        kpi_card("Modelo", str(final["model"]["selected_model"]), f"rmse={final['model']['rf_summary']['rmse_mean']:.3f}s (RF)")
    with c3:
        kpi_card("Recomendação", final["simulation"]["recommended_strategy"], f"α={final['simulation']['alpha']} • {final['simulation']['decision_rule']}")
    with c4:
        rc = final["dataset"]["processing_row_counts"]
        kpi_card("Processamento", f"{rc.get('before')} → {rc.get('after_clean')}", f"pit={rc.get('removed_pit_in_out')} iqr={rc.get('removed_outliers_iqr')} evt={rc.get('removed_event_laps')}")

    st.divider()

    tab1, tab2, tab3 = st.tabs(["📌 Decisão", "🧠 Modelo", "🛠️ Pit Optimizer (Best Lap)"])

    with tab1:
        st.subheader("Decisão e ranking")
        top3 = final["simulation"]["top3"]

        cols = st.columns(2)
        with cols[0]:
            st.markdown("### Top ranking")
            for item in top3:
                st.markdown(
                    f"- **{item['strategy']}** — score **{item['score']:.2f}**, p50 **{item['p50']:.2f}s**, p90 **{item['p90']:.2f}s**"
                )
        with cols[1]:
            st.markdown("### Artefatos")
            st.code(final["artifacts"]["decision_report"], language="text")
            st.code(final["artifacts"]["simulation_results"], language="text")

        st.subheader("Monte Carlo — figuras")
        fig_box = Path(final["artifacts"]["mc_box_png"]) if final["artifacts"]["mc_box_png"] else None
        fig_hist = Path(final["artifacts"]["mc_hist_png"]) if final["artifacts"]["mc_hist_png"] else None

        cc1, cc2 = st.columns(2)
        with cc1:
            st.markdown("**Boxplot (risco)**")
            if fig_box and fig_box.exists():
                st.image(str(fig_box), use_column_width=True)
            else:
                st.warning("mc_box.png não encontrado.")
        with cc2:
            st.markdown("**Histograma (distribuição)**")
            if fig_hist and fig_hist.exists():
                st.image(str(fig_hist), use_column_width=True)
            else:
                st.warning("mc_hist.png não encontrado.")

    with tab2:
        st.subheader("Métricas do modelo (validação temporal)")
        dummy = final["model"]["dummy_summary"]
        rf = final["model"]["rf_summary"]

        m1, m2 = st.columns(2)
        with m1:
            st.markdown("### Dummy (baseline)")
            st.metric("MAE mean", f"{dummy['mae_mean']:.3f}s")
            st.metric("RMSE mean", f"{dummy['rmse_mean']:.3f}s")
            st.metric("R² mean", f"{dummy['r2_mean']:.3f}")
        with m2:
            st.markdown("### Random Forest (selecionado)")
            st.metric("MAE mean", f"{rf['mae_mean']:.3f}s")
            st.metric("RMSE mean", f"{rf['rmse_mean']:.3f}s")
            st.metric("R² mean", f"{rf['r2_mean']:.3f}")

        st.markdown("### Features")
        st.write(final["model"]["features"])

    with tab3:
        st.subheader("Otimizador do melhor pit stop (1 parada)")
        st.caption("Busca automática na janela 20%–80% da corrida e escolhe o lap que minimiza score = p50 + α(p90−p50).")

        alpha = st.slider("α (aversão a risco)", 0.0, 1.0, float(final["simulation"]["alpha"]), 0.05)
        N_per_lap = st.slider("Simulações por lap (N)", 200, 5000, 1500, 100)
        pit_loss_mu = st.slider("Pit loss μ (s)", 15.0, 30.0, 21.5, 0.1)
        pit_loss_sigma = st.slider("Pit loss σ (s)", 0.2, 3.0, 1.2, 0.1)

        run = st.button("Rodar otimização do pit stop", type="primary")

        if run:
            with st.spinner("Otimizando pit stop (grid search + Monte Carlo)..."):
                opt = optimize_one_stop(
                    project_root_str=str(project_root),
                    dataset_id=dataset_id,
                    alpha=alpha,
                    pit_loss_mu=pit_loss_mu,
                    pit_loss_sigma=pit_loss_sigma,
                    N_per_lap=int(N_per_lap),
                    seed=42
                )

            st.success(f"Melhor pit stop (1-stop): **Lap {opt['best_lap']}**")
            a, b, c = st.columns(3)
            with a:
                st.metric("Score", f"{opt['best_score']:.2f}")
            with b:
                st.metric("p50", f"{opt['best_p50']:.2f}s")
            with c:
                st.metric("p90", f"{opt['best_p90']:.2f}s")

            st.plotly_chart(plot_score_curve(opt), use_container_width=True)

            st.markdown("### Janela usada")
            st.write(opt["window"])

            # opcional: salvar resultado no report_dir
            save_opt = st.checkbox("Salvar resultado no diretório da execução (JSON)")
            if save_opt:
                out = report_dir / "pit_optimizer.json"
                out.write_text(json.dumps(opt, ensure_ascii=False, indent=2), encoding="utf-8")
                st.info(f"Salvo em: {out}")

    st.divider()
    st.markdown("### Relatório final (Markdown)")
    md_path = report_dir / "final_report.md"
    if md_path.exists():
        st.code(md_path.read_text(encoding="utf-8"), language="markdown")
    else:
        st.warning("final_report.md não encontrado.")

if __name__ == "__main__":
    main()
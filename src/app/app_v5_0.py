import os
import json
import time
import hashlib
from pathlib import Path
from datetime import datetime, timezone

import streamlit as st
import requests
import plotly.graph_objects as go
import numpy as np
import pandas as pd

from pipeline_runner import run_pipeline, ARESRunError


# ============================================================
# CONFIG
# ============================================================
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = PROJECT_ROOT / "data" / "cache_api"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_SC_FALLBACK = 0.12


# ============================================================
# API CACHE (local) — robusto e rápido
# ============================================================
def _cache_key(url: str, params: dict | None) -> str:
    raw = url + "|" + json.dumps(params or {}, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def get_json_cached(url: str, params: dict | None = None, timeout: int = 30, ttl_seconds: int = 7 * 24 * 3600) -> dict:
    """
    Cache local em disco:
    - Se cache existe e é recente (TTL), usa cache.
    - Se API falha, usa cache mesmo expirado (se existir).
    - Salva JSON válido em cache.
    """
    key = _cache_key(url, params)
    cache_path = CACHE_DIR / f"{key}.json"
    meta_path = CACHE_DIR / f"{key}.meta.json"

    def read_cache() -> dict | None:
        if not cache_path.exists():
            return None
        try:
            return json.loads(cache_path.read_text(encoding="utf-8"))
        except Exception:
            return None

    def cache_age() -> int | None:
        if not meta_path.exists():
            return None
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            ts = meta.get("saved_at_utc")
            if not ts:
                return None
            saved = datetime.fromisoformat(ts)
            now = datetime.now(timezone.utc)
            return int((now - saved).total_seconds())
        except Exception:
            return None

    # 1) cache fresco?
    age = cache_age()
    if age is not None and age <= ttl_seconds:
        cached = read_cache()
        if cached is not None:
            return cached

    # 2) buscar API com retry leve
    for attempt in range(2):
        try:
            r = requests.get(url, params=params, timeout=timeout)
            if r.status_code != 200:
                if attempt == 0 and r.status_code in (429, 500, 502, 503, 504):
                    time.sleep(0.6)
                    continue
                break

            try:
                data = r.json()
                # salva cache
                cache_path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
                meta_path.write_text(
                    json.dumps(
                        {
                            "saved_at_utc": datetime.now(timezone.utc).isoformat(),
                            "url": url,
                            "params": params or {},
                            "status": 200,
                        },
                        ensure_ascii=False,
                        indent=2,
                    ),
                    encoding="utf-8",
                )
                return data
            except Exception:
                if attempt == 0:
                    time.sleep(0.6)
                    continue
                break
        except Exception:
            if attempt == 0:
                time.sleep(0.6)
                continue
            break

    # 3) fallback: usa cache antigo se existir
    cached = read_cache()
    if cached is not None:
        return cached

    return {}


# ============================================================
# DATA SOURCES (Ergast via jolpi)
# ============================================================
def _to_seconds(t: str) -> float:
    m, s = t.split(":")
    return float(m) * 60 + float(s)


@st.cache_data(show_spinner=False)
def fetch_races(season: int) -> list[dict]:
    url = f"https://api.jolpi.ca/ergast/f1/{season}.json"
    data = get_json_cached(url, timeout=30)
    return data.get("MRData", {}).get("RaceTable", {}).get("Races", [])


@st.cache_data(show_spinner=False)
def fetch_laps_api(season: int, round_: int, driver_id: str) -> pd.DataFrame:
    url = f"https://api.jolpi.ca/ergast/f1/{season}/{round_}/drivers/{driver_id}/laps.json"
    data = get_json_cached(url, params={"limit": 5000, "offset": 0}, timeout=30)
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
    data = get_json_cached(url, params={"limit": 2000, "offset": 0}, timeout=30)
    races = data.get("MRData", {}).get("RaceTable", {}).get("Races", [])
    if not races:
        return []
    pits = races[0].get("PitStops", [])
    return sorted({int(p["lap"]) for p in pits if "lap" in p})


# ============================================================
# SAFETY CAR PRIOR (circuit-level, multi-driver pool)
# ============================================================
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


def _fetch_races_for_season(season: int) -> list[dict]:
    return fetch_races(season)


def _fetch_driver_laps_seconds(season: int, round_: int, driver_id: str) -> list[float]:
    df = fetch_laps_api(season, round_, driver_id)
    if df.empty:
        return []
    return df["lap_time_s"].tolist()


@st.cache_data(show_spinner=False)
def estimate_sc_prob_by_circuit(season: int, circuit_id: str, years_back: int = 6, k: float = 2.0, min_run: int = 2) -> dict:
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

        any_data = False
        found_event = False

        for did in driver_pool:
            laps = _fetch_driver_laps_seconds(s, round_, did)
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
            "note": "Sem dados suficientes (API instável ou laps indisponíveis na amostra).",
        }

    prob = events / used
    return {
        "suggested_prob": float(prob),
        "n_used": int(used),
        "n_events": int(events),
        "note": "Proxy por event clusters (med + k*IQR) em amostra fixa; evento no GP se qualquer um apresentar cluster.",
    }


# ============================================================
# UI / Drivers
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
        .block-container { padding-top: 1.0rem; padding-bottom: 2.0rem; max-width: 1180px; }

        .hero{
          border-radius: 28px;
          padding: 26px;
          border: 1px solid var(--bd);
          background:
            radial-gradient(900px 260px at 18% 0%, rgba(255,128,0,0.22), transparent 60%),
            radial-gradient(560px 240px at 92% 10%, rgba(255,255,255,0.06), transparent 60%),
            linear-gradient(180deg, rgba(255,255,255,0.03), rgba(255,255,255,0.015));
        }
        .hero-title{
          font-size: 2.55rem;
          font-weight: 980;
          letter-spacing: -0.05em;
          margin: 0;
          color: var(--text);
        }
        .hero-sub{
          margin-top: 8px;
          color: var(--muted);
          font-size: 1.04rem;
          line-height: 1.25rem;
        }
        .pill{
          display:inline-block;
          padding: 7px 10px;
          border-radius: 999px;
          border: 1px solid rgba(255,128,0,0.35);
          background: rgba(255,128,0,0.10);
          color: rgba(255,255,255,0.86);
          font-size: 0.82rem;
          margin-right: 8px;
          margin-top: 12px;
        }
        .grid3{ display:grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 14px; }
        .feature{
          border-radius: 18px;
          border: 1px solid var(--bd);
          padding: 14px;
          background: rgba(255,255,255,0.03);
        }
        .feature h4{ margin:0; font-size: 1.0rem; color: var(--text); }
        .feature p{ margin:6px 0 0 0; color: var(--muted); font-size: 0.92rem; line-height: 1.15rem; }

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
        .dname { font-weight: 860; font-size: 1.02rem; margin-top: 2px; color: var(--text); }
        .dteam { color: rgba(255,255,255,0.65); font-size: 0.9rem; margin-top: -2px; }

        div.stButton > button {
          border-radius: 14px;
          border: 1px solid rgba(255,128,0,0.30);
          background: rgba(255,128,0,0.14);
          color: rgba(255,255,255,0.92);
          font-weight: 850;
          padding: 0.65rem 0.95rem;
        }
        div.stButton > button:hover {
          border-color: rgba(255,128,0,0.45);
          background: rgba(255,128,0,0.20);
        }
        </style>
        """,
        unsafe_allow_html=True,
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
        unsafe_allow_html=True,
    )


def fmt_s(x: float) -> str:
    s = f"{x:,.2f}"
    s = s.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{s}s"


def safe_image(path_like, caption: str = ""):
    if not path_like:
        return
    p = Path(str(path_like))
    if p.exists() and p.is_file():
        st.image(str(p), caption=caption, width="stretch")
    else:
        st.warning(f"Imagem nao encontrada: {p}")


# ============================================================
# Artifacts / Reports
# ============================================================
def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def list_executions(project_root: Path, limit: int = 80) -> list[dict]:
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
                items.append(
                    {
                        "label": label,
                        "dataset_id": ds.name,
                        "sim_version": sim.name,
                        "final_json": frj,
                        "final_md": sim / "final_report.md",
                        "folder": sim,
                    }
                )
            except Exception:
                continue

    items.sort(key=lambda x: x["folder"].stat().st_mtime, reverse=True)
    return items[:limit]


def summarize_final(final: dict) -> dict:
    p = final["dataset"]["parameters"]
    sim = final["simulation"]
    top = sim["top3"][0]
    opt = sim.get("pit_optimizer", {})
    rf = final["model"]["rf_summary"]

    return {
        "season": p.get("season"),
        "round": p.get("round"),
        "driver": p.get("driver_id"),
        "recommended": sim.get("recommended_strategy"),
        "alpha": sim.get("alpha"),
        "p50": float(top.get("p50", 0.0)),
        "p90": float(top.get("p90", 0.0)),
        "score": float(top.get("score", 0.0)),
        "best_pit": opt.get("best_pit_lap", None),
        "win_start": opt.get("window", {}).get("start", None),
        "win_end": opt.get("window", {}).get("end", None),
        "rmse": float(rf.get("rmse_mean", 0.0)),
        "mae": float(rf.get("mae_mean", 0.0)),
    }


# ============================================================
# Racecraft
# ============================================================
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


def mc_gap_delta_distribution(
    a: pd.DataFrame,
    b: pd.DataFrame,
    pit_idx: int,
    end_idx: int,
    pit_loss_s: float,
    a_gain_slice: tuple[int, int] | None,
    gain_per_lap: float,
    n: int,
    seed: int,
    apply_pit_to: str = "a",
) -> np.ndarray:
    """
    Retorna distribuição de delta_gap (A-B) no final do horizonte.
    <0 => A na frente.
    """
    rng = np.random.default_rng(seed)
    m = a.merge(b, on="lap", suffixes=("_a", "_b")).sort_values("lap").reset_index(drop=True)
    base_a = m["lap_time_s_a"].to_numpy()
    base_b = m["lap_time_s_b"].to_numpy()
    resid_a = base_a - np.median(base_a)
    resid_b = base_b - np.median(base_b)

    deltas = []
    for _ in range(n):
        sim_a = base_a + rng.choice(resid_a, size=len(base_a), replace=True)
        sim_b = base_b + rng.choice(resid_b, size=len(base_b), replace=True)

        if apply_pit_to == "a":
            sim_a[pit_idx] += pit_loss_s
        else:
            sim_b[pit_idx] += pit_loss_s

        if a_gain_slice is not None and gain_per_lap > 0:
            s, e = a_gain_slice
            sim_a[s : e + 1] -= gain_per_lap

        delta = sim_a.cumsum()[end_idx] - sim_b.cumsum()[end_idx]
        deltas.append(delta)

    return np.array(deltas, dtype=float)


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


# ============================================================
# Auto-run logic
# ============================================================
def selection_key(season: int, round_: int, driver_id: str) -> str:
    return f"{season}:{round_}:{driver_id}"


def maybe_autorun(season: int, round_: int, driver_id: str, mc_n: int, mc_seed: int, alpha: float,
                  sc_prob: float, sc_duration: int, sc_penalty: float, enabled: bool):
    """
    Roda pipeline automaticamente quando Season/Race/Driver mudarem.
    Não roda em mudanças de sliders de MC/SC (pra não travar) — só seleção.
    """
    key = selection_key(season, round_, driver_id)
    last_key = st.session_state.get("_last_autorun_key")

    if not enabled:
        return

    if last_key == key:
        return

    # valida dados mínimos (laps)
    df = fetch_laps_api(season, round_, driver_id)
    if df.empty:
        st.warning("Sem laps para essa combinação (API/dados). Auto-run cancelado.")
        st.session_state["_last_autorun_key"] = key
        return

    st.session_state["_last_autorun_key"] = key

    os.environ["ARES_SEASON"] = str(int(season))
    os.environ["ARES_ROUND"] = str(int(round_))
    os.environ["ARES_DRIVER"] = str(driver_id)
    os.environ["ARES_MC_N"] = str(int(mc_n))
    os.environ["ARES_MC_SEED"] = str(int(mc_seed))
    os.environ["ARES_ALPHA"] = str(float(alpha))
    os.environ["ARES_SC_PROB"] = str(float(sc_prob))
    os.environ["ARES_SC_DURATION_LAPS"] = str(int(sc_duration))
    os.environ["ARES_SC_PENALTY_PER_LAP"] = str(float(sc_penalty))

    with st.spinner("Auto-run: rodando pipeline..."):
        run_pipeline(PROJECT_ROOT)
    st.toast("Auto-run concluído ✅", icon="✅")


# ============================================================
# MAIN
# ============================================================
def main():
    st.set_page_config(page_title="ARES V5", layout="wide")
    style_css()

    # NAV
    if "page" not in st.session_state:
        st.session_state["page"] = "Home"

    # Sidebar basic
    st.sidebar.header("Navegação")
    st.sidebar.radio("Page", ["Home", "Dashboard"], key="page")

    if st.session_state["page"] == "Home":
        st.markdown(
            """
            <div class="hero">
              <div class="hero-title">ARES — V5 Papaya</div>
              <div class="hero-sub">
                Um produto de engenharia de corrida: seleção de corrida/piloto → pit optimizer → Monte Carlo → Racecraft (undercut/overcut) → comparação de execuções.
              </div>
              <div>
                <span class="pill">Auto-run</span>
                <span class="pill">Cache local de API</span>
                <span class="pill">Comparador</span>
                <span class="pill">Racecraft</span>
                <span class="pill">Briefing</span>
              </div>
              <div class="grid3">
                <div class="feature">
                  <h4>Pit Optimizer</h4>
                  <p>Encontra a volta ótima de pit por score de risco (p50 + α(p90−p50)).</p>
                </div>
                <div class="feature">
                  <h4>Monte Carlo</h4>
                  <p>Compara estratégias em distribuição (box/hist) e ranking por robustez.</p>
                </div>
                <div class="feature">
                  <h4>Racecraft</h4>
                  <p>Analisa undercut/overcut com rival, mostrando probabilidade e delta de gap (mediana/p90).</p>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.write("")
        c1, c2 = st.columns([1, 1])
        with c1:
            if st.button("Entrar no Dashboard", type="primary"):
                st.session_state["page"] = "Dashboard"
                st.rerun()
        with c2:
            st.caption(f"Cache local: {CACHE_DIR}")

        st.info("Dica: no Dashboard, Auto-run liga sozinho quando você muda corrida/piloto.")
        return

    # ---------------- Dashboard ----------------
    st.markdown(
        """
        <div class="hero">
          <div class="hero-title">ARES — V5 Dashboard</div>
          <div class="hero-sub">
            Selecione corrida e piloto → (auto-run) → veja briefing, pit, Monte Carlo, Racecraft e compare execuções.
          </div>
          <div>
            <span class="pill">Auto-run</span>
            <span class="pill">Cache local</span>
            <span class="pill">Compare runs</span>
            <span class="pill">Racecraft+</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")

    # Defaults
    if "driver_choice" not in st.session_state:
        st.session_state["driver_choice"] = "norris"

    # Sidebar Inputs
    st.sidebar.header("Inputs")
    season = st.sidebar.number_input("Season", 1950, 2100, 2025, 1)
    races = fetch_races(int(season))
    if not races:
        st.sidebar.error("Sem corridas (API instável).")
        st.stop()

    race_options = [(int(r["round"]), f"R{r['round']} — {r['raceName']} ({r.get('date','')})") for r in races]
    labels = [label for _, label in race_options]
    round_by_label = {label: rnd for rnd, label in race_options}
    race_by_label = {label: r for (rnd, label), r in zip(race_options, races)}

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
        index=driver_ids.index(st.session_state["driver_choice"]),
    )
    st.session_state["driver_choice"] = driver_choice

    st.sidebar.markdown("---")
    st.sidebar.subheader("Auto-run")
    autorun = st.sidebar.checkbox("Auto-run ao mudar corrida/piloto", value=True)

    st.sidebar.markdown("---")
    st.sidebar.subheader("Monte Carlo")
    mc_n = st.sidebar.slider("N", 1000, 50000, 20000, 1000)
    mc_seed = st.sidebar.number_input("Seed", 0, 999999, 42, 1)
    alpha = st.sidebar.slider("alpha", 0.0, 1.0, 0.35, 0.05)

    st.sidebar.markdown("---")
    st.sidebar.subheader("Safety Car (Auto)")
    prior = estimate_sc_prob_by_circuit(int(season), circuit_id, years_back=6, k=2.0, min_run=2)
    if (not prior) or prior.get("n_used", 0) == 0:
        suggested = DEFAULT_SC_FALLBACK
        st.sidebar.warning(f"API instável. Usando fallback SC={suggested:.2f}")
    else:
        suggested = prior["suggested_prob"] if prior["suggested_prob"] is not None else DEFAULT_SC_FALLBACK

    st.sidebar.caption(f"Nesta pista: SC≈{suggested:.2f}  (eventos {prior.get('n_events',0)}/{prior.get('n_used',0)})")
    advanced = st.sidebar.checkbox("Avançado / Override SC", value=False)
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

    st.sidebar.markdown("---")
    run_manual = st.sidebar.button("Run ARES (manual)", type="primary")

    # Auto-run (selection only)
    if autorun and not run_manual:
        try:
            maybe_autorun(int(season), int(round_), driver_choice, int(mc_n), int(mc_seed), float(alpha),
                          float(sc_prob), int(sc_duration), float(sc_penalty), enabled=True)
        except Exception as e:
            st.warning(f"Auto-run falhou (não crítico): {e}")

    # Manual run
    if run_manual:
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
            with st.spinner("Rodando pipeline..."):
                run_pipeline(PROJECT_ROOT)
            st.success("Execução concluída.")
        except ARESRunError as e:
            st.error("Falha na execução.")
            st.info(str(e))
            st.stop()

    # Drivers cards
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
                unsafe_allow_html=True,
            )
            if st.button(f"Selecionar {d['name']}", key=f"pick_{d['id']}"):
                st.session_state["driver_choice"] = d["id"]
                st.rerun()

    # History
    st.divider()
    st.subheader("Histórico de execuções (V5) + Comparador")

    execs = list_executions(PROJECT_ROOT, limit=80)
    if not execs:
        st.info("Sem execuções ainda. Rode uma corrida.")
        st.stop()

    col_hist, col_cmp = st.columns([1, 1])

    with col_hist:
        chosen_label = st.selectbox("Abrir execução", options=[e["label"] for e in execs], index=0)
        chosen_exec = next(e for e in execs if e["label"] == chosen_label)

        if st.button("Abrir pasta no Explorer"):
            try:
                os.startfile(str(chosen_exec["folder"]))
            except Exception as ex:
                st.error(f"Falha ao abrir pasta: {ex}")

    with col_cmp:
        st.markdown("**Comparar duas execuções**")
        a_label = st.selectbox("Execução A", options=[e["label"] for e in execs], index=0, key="cmpA")
        b_label = st.selectbox("Execução B", options=[e["label"] for e in execs], index=min(1, len(execs) - 1), key="cmpB")

        execA = next(e for e in execs if e["label"] == a_label)
        execB = next(e for e in execs if e["label"] == b_label)

        finalA = load_json(execA["final_json"])
        finalB = load_json(execB["final_json"])

        sA = summarize_final(finalA)
        sB = summarize_final(finalB)

        df_cmp = pd.DataFrame(
            [
                {"metric": "recommended", "A": sA["recommended"], "B": sB["recommended"]},
                {"metric": "best_pit", "A": sA["best_pit"], "B": sB["best_pit"]},
                {"metric": "score", "A": round(sA["score"], 2), "B": round(sB["score"], 2)},
                {"metric": "p50", "A": round(sA["p50"], 2), "B": round(sB["p50"], 2)},
                {"metric": "p90", "A": round(sA["p90"], 2), "B": round(sB["p90"], 2)},
                {"metric": "risk_spread(p90-p50)", "A": round(sA["p90"] - sA["p50"], 2), "B": round(sB["p90"] - sB["p50"], 2)},
                {"metric": "rmse", "A": round(sA["rmse"], 3), "B": round(sB["rmse"], 3)},
                {"metric": "mae", "A": round(sA["mae"], 3), "B": round(sB["mae"], 3)},
            ]
        )
        st.dataframe(df_cmp, width="stretch", hide_index=True)

    # Load chosen report
    final = load_json(chosen_exec["final_json"])
    final_md = chosen_exec["final_md"]

    p = final["dataset"]["parameters"]
    top3 = final["simulation"]["top3"]
    best = top3[0]
    opt = final["simulation"].get("pit_optimizer", {})
    pit_lap = opt.get("best_pit_lap", "-")
    risk = float(best["p90"] - best["p50"])

    st.subheader("Briefing")
    b1, b2, b3, b4 = st.columns(4)
    with b1:
        kpi_card("Recommended", final["simulation"]["recommended_strategy"], "nominal")
    with b2:
        kpi_card("Best pit", str(pit_lap), f"window {opt.get('window',{}).get('start','-')}–{opt.get('window',{}).get('end','-')}")
    with b3:
        kpi_card("p50 / p90", f"{fmt_s(float(best['p50']))} / {fmt_s(float(best['p90']))}", "mediana vs cauda")
    with b4:
        kpi_card("Risk spread", fmt_s(risk), "p90 - p50")

    # Tabs
    tab0, tab1, tab2, tab3, tab4 = st.tabs(["Resumo", "Pit Optimizer", "Monte Carlo", "Racecraft+", "Report"])

    with tab0:
        st.subheader("Resumo executivo (10s)")
        rec = final["simulation"]["recommended_strategy"]
        p50 = float(best["p50"])
        p90 = float(best["p90"])
        w = opt.get("window", {}) if opt else {}
        wstart, wend = w.get("start", "-"), w.get("end", "-")
        sc_used = float(st.session_state.get("sc_prob_value", DEFAULT_SC_FALLBACK))

        bullets = [
            f"**Faça:** {rec} com pit em **L{pit_lap}** (janela **{wstart}–{wend}**).",
            f"**Por quê:** melhor equilíbrio entre desempenho e risco (p50={p50:.1f}s, p90={p90:.1f}s, spread={(p90-p50):.1f}s).",
            f"**Atenção:** Safety Car estimado nesta pista ≈ **{sc_used:.2f}** (auto).",
        ]
        for b in bullets:
            st.markdown(f"- {b}")

        st.markdown("---")
        st.subheader("O que o ARES faz automaticamente")
        st.markdown(
            """
            - Cache local da API (mais rápido e estável)  
            - Estimativa de Safety Car por histórico do circuito (proxy)  
            - Pit Optimizer (score de risco)  
            - Monte Carlo (ranking + figuras)  
            - Racecraft com rival (undercut/overcut com delta de gap)  
            - Comparador de execuções (A vs B)  
            - Auto-run ao mudar corrida/piloto  
            """
        )

    with tab1:
        if opt and opt.get("curve"):
            st.plotly_chart(plot_pit_optimizer(opt), use_container_width=True)
            safe_image(final.get("artifacts", {}).get("pit_optimizer_png"), caption="pit_optimizer_score.png")
        else:
            st.info("Sem pit optimizer nesta execução.")

    with tab2:
        st.caption("Ranking (nominal)")
        st.dataframe(
            [{"strategy": it["strategy"], "score": it["score"], "p50": it["p50"], "p90": it["p90"]} for it in top3],
            width="stretch",
            hide_index=True,
        )
        safe_image(final.get("artifacts", {}).get("mc_box_png"), caption="mc_box.png")
        safe_image(final.get("artifacts", {}).get("mc_hist_png"), caption="mc_hist.png")

    with tab3:
        st.subheader("Racecraft+ — Under/Overcut com delta de gap (mediana/p90)")

        driver_a = str(p.get("driver_id"))
        opp_options = [d["id"] for d in DRIVERS if d["id"] != driver_a]
        opponent = st.selectbox("Oponente", opp_options, format_func=lambda x: next(dd["name"] for dd in DRIVERS if dd["id"] == x))

        a_laps = fetch_laps_api(int(p.get("season")), int(p.get("round")), driver_a)
        b_laps = fetch_laps_api(int(p.get("season")), int(p.get("round")), opponent)

        if a_laps.empty or b_laps.empty:
            st.warning("Sem dados suficientes de laps para um dos pilotos.")
        else:
            gap_df = build_gap_df(a_laps, b_laps)
            if gap_df.empty:
                st.warning("Sem voltas comuns.")
            else:
                fig_gap = go.Figure()
                fig_gap.add_trace(go.Scatter(x=gap_df["lap"], y=gap_df["gap_a_minus_b"], mode="lines", name="Gap (A-B)"))
                fig_gap.add_hline(y=0, line_dash="dash")
                fig_gap.update_layout(
                    title="Gap por volta (tempo acumulado A - B)",
                    xaxis_title="Volta",
                    yaxis_title="Gap (s) [negativo=A na frente]",
                    height=360,
                    margin=dict(l=10, r=10, t=45, b=10),
                )
                st.plotly_chart(fig_gap, use_container_width=True)

                a_pits = fetch_pitstops_api(int(p.get("season")), int(p.get("round")), driver_a)
                b_pits = fetch_pitstops_api(int(p.get("season")), int(p.get("round")), opponent)
                st.write(f"Pits A: {a_pits if a_pits else 'nenhum'} | Pits B: {b_pits if b_pits else 'nenhum'}")

                pit_loss = st.slider("Pit loss (s)", 15.0, 30.0, 21.5, 0.5)
                sims = st.slider("Simulações (MC)", 1000, 12000, 3500, 500)

                lap_min = int(gap_df["lap"].min()) + 2
                lap_max = int(gap_df["lap"].max()) - 2

                st.markdown("---")
                st.subheader("Undercut (A para primeiro) + Δgap")

                default_gain = 0.35
                if a_pits:
                    default_gain = float(np.clip(estimate_tyre_gain(a_laps, a_pits[0], window=3), 0.10, 1.20))

                gain_per_lap = st.slider("Ganho pneus (s/lap)", 0.0, 1.5, float(default_gain), 0.05)
                horizon = st.slider("Horizonte (laps após pit)", 2, 12, 6, 1)
                pit_lap_a = st.slider("Volta do pit (A)", lap_min, lap_max, min(lap_min + 8, lap_max), 1)

                # distribuição de gap no final do horizonte
                m = a_laps.merge(b_laps, on="lap", suffixes=("_a", "_b")).sort_values("lap").reset_index(drop=True)
                laps = m["lap"].to_numpy()
                pit_idx = int(np.where(laps == pit_lap_a)[0][0]) if pit_lap_a in set(laps.tolist()) else None
                if pit_idx is None:
                    st.warning("Pit lap fora do intervalo comum.")
                else:
                    end_idx = min(len(laps) - 1, pit_idx + horizon)
                    deltas = mc_gap_delta_distribution(
                        a=a_laps, b=b_laps,
                        pit_idx=pit_idx, end_idx=end_idx,
                        pit_loss_s=float(pit_loss),
                        a_gain_slice=(pit_idx + 1, end_idx),
                        gain_per_lap=float(gain_per_lap),
                        n=int(sims),
                        seed=int(mc_seed),
                        apply_pit_to="a"
                    )
                    p_pass = float(np.mean(deltas < 0))
                    p50d = float(np.quantile(deltas, 0.50))
                    p90d = float(np.quantile(deltas, 0.90))
                    st.success(f"P(pass)≈{p_pass*100:.1f}% | Δgap@{int(laps[end_idx])}: p50={p50d:.2f}s, p90={p90d:.2f}s (negativo=A à frente)")

                st.markdown("---")
                st.subheader("Overcut (A fica, B para) + Δgap")

                if not b_pits:
                    st.info("Oponente sem pit stop registrado.")
                else:
                    pit_lap_b = st.selectbox("Pit do oponente (B)", b_pits)
                    push_gain = st.slider("Push gain (s/lap)", 0.0, 1.0, 0.25, 0.05)
                    horizon_o = st.slider("Horizonte overcut (laps)", 2, 10, 4, 1)

                    m = a_laps.merge(b_laps, on="lap", suffixes=("_a", "_b")).sort_values("lap").reset_index(drop=True)
                    laps = m["lap"].to_numpy()
                    if pit_lap_b not in set(laps.tolist()):
                        st.warning("Pit do oponente fora do intervalo comum.")
                    else:
                        pit_idx_b = int(np.where(laps == pit_lap_b)[0][0])
                        end_idx_b = min(len(laps) - 1, pit_idx_b + horizon_o)

                        deltas_o = mc_gap_delta_distribution(
                            a=a_laps, b=b_laps,
                            pit_idx=pit_idx_b, end_idx=end_idx_b,
                            pit_loss_s=float(pit_loss),
                            a_gain_slice=(pit_idx_b, end_idx_b),
                            gain_per_lap=float(push_gain),
                            n=int(sims),
                            seed=123,
                            apply_pit_to="b"
                        )
                        p_pass_o = float(np.mean(deltas_o < 0))
                        p50o = float(np.quantile(deltas_o, 0.50))
                        p90o = float(np.quantile(deltas_o, 0.90))
                        st.success(f"P(pass)≈{p_pass_o*100:.1f}% | Δgap@{int(laps[end_idx_b])}: p50={p50o:.2f}s, p90={p90o:.2f}s")

    with tab4:
        if final_md.exists():
            st.code(final_md.read_text(encoding="utf-8"), language="markdown")
        else:
            st.warning("final_report.md não encontrado.")

    st.caption(f"Cache local: {CACHE_DIR} • dataset_id: {chosen_exec['dataset_id']} • sim_version: {chosen_exec['sim_version']}")


if __name__ == "__main__":
    main()
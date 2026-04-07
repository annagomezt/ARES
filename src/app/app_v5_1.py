import os
import json
import time
import hashlib
from pathlib import Path
from datetime import datetime, timezone
import base64

import streamlit as st
import requests
import plotly.graph_objects as go
import numpy as np
import pandas as pd

from pipeline_runner import run_pipeline, ARESRunError


# ============================================================
# PATHS
# ============================================================
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = PROJECT_ROOT / "data" / "cache_api"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
DRIVER_IMG_DIR = ASSETS_DIR / "drivers"

DEFAULT_SC_FALLBACK = 0.12


# ============================================================
# API CACHE (local)
# ============================================================
def _cache_key(url: str, params: dict | None) -> str:
    raw = url + "|" + json.dumps(params or {}, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def get_json_cached(
    url: str,
    params: dict | None = None,
    timeout: int = 30,
    ttl_seconds: int = 7 * 24 * 3600
) -> dict:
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

    age = cache_age()
    if age is not None and age <= ttl_seconds:
        cached = read_cache()
        if cached is not None:
            return cached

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

    cached = read_cache()
    if cached is not None:
        return cached

    return {}


# ============================================================
# DATA SOURCES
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
# SAFETY CAR PRIOR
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


@st.cache_data(show_spinner=False)
def estimate_sc_prob_by_circuit(
    season: int,
    circuit_id: str,
    years_back: int = 6,
    k: float = 2.0,
    min_run: int = 2
) -> dict:
    driver_pool = ["norris", "piastri", "hamilton", "leclerc", "russell", "verstappen"]

    seasons = [s for s in range(season - 1, max(1950, season - years_back) - 1, -1)]
    used = 0
    events = 0

    for s in seasons:
        races = fetch_races(s)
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
            df = fetch_laps_api(s, round_, did)
            if df.empty:
                continue
            any_data = True
            if _detect_event_clusters(df["lap_time_s"].tolist(), k=k, min_run=min_run):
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
        "note": "Proxy por event clusters (med + k*IQR) em amostra fixa; evento se qualquer piloto apresentar cluster.",
    }


# ============================================================
# DRIVERS + IMAGES
# ============================================================
DRIVERS = [
    {"id": "norris", "name": "Lando Norris", "team": "McLaren", "abbr": "LN", "color": "#FF8000"},
    {"id": "piastri", "name": "Oscar Piastri", "team": "McLaren", "abbr": "OP", "color": "#FF8000"},
    {"id": "hamilton", "name": "Lewis Hamilton", "team": "Ferrari", "abbr": "LH", "color": "#DC0000"},
    {"id": "leclerc", "name": "Charles Leclerc", "team": "Ferrari", "abbr": "CL", "color": "#DC0000"},
    {"id": "russell", "name": "George Russell", "team": "Mercedes", "abbr": "GR", "color": "#00D2BE"},
    {"id": "verstappen", "name": "Max Verstappen", "team": "Red Bull", "abbr": "MV", "color": "#1E41FF"},
]


def driver_image_path(driver_id: str) -> str | None:
    for ext in ("png", "jpg", "jpeg", "webp"):
        p = DRIVER_IMG_DIR / f"{driver_id}.{ext}"
        if p.exists():
            return str(p)
    return None


def img_to_data_uri(path: str) -> str | None:
    try:
        p = Path(path)
        if not p.exists():
            return None
        ext = p.suffix.lower().replace(".", "")
        mime = "image/png" if ext == "png" else ("image/jpeg" if ext in ("jpg", "jpeg") else "image/webp")
        b64 = base64.b64encode(p.read_bytes()).decode("utf-8")
        return f"data:{mime};base64,{b64}"
    except Exception:
        return None


def driver_avatar_uri(driver_id: str) -> str | None:
    p = driver_image_path(driver_id)
    if not p:
        return None
    return img_to_data_uri(p)


# ============================================================
# UI / THEME (premium)
# ============================================================
def style_css():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Inter:wght@400;600;700;900&display=swap');

        :root{
          --papaya:#FF8000;
          --bg: #0A0C12;
          --bd: rgba(255,255,255,0.10);
          --muted: rgba(255,255,255,0.64);
          --card: rgba(255,255,255,0.04);
          --text: rgba(255,255,255,0.92);
          --shadow: 0 18px 50px rgba(0,0,0,0.35);
        }

        html, body, [class*="css"] { font-family: Inter, system-ui, -apple-system, Segoe UI, Roboto, Arial; }
        .block-container { padding-top: 0.9rem; padding-bottom: 2.0rem; max-width: 1220px; }

        .topbar{
          position: sticky;
          top: 0;
          z-index: 9999;
          backdrop-filter: blur(10px);
          background: linear-gradient(180deg, rgba(10,12,18,0.88), rgba(10,12,18,0.75));
          border: 1px solid var(--bd);
          border-radius: 18px;
          padding: 10px 14px;
          margin-bottom: 14px;
          box-shadow: var(--shadow);
        }
        .topbar-row{ display:flex; align-items:center; justify-content:space-between; gap:12px; }
        .brand{
          display:flex; align-items:center; gap:10px;
          font-family: Orbitron, Inter, sans-serif;
          font-weight: 900;
          letter-spacing: -0.02em;
          color: var(--text);
          font-size: 1.05rem;
        }
        .dot{
          width: 10px; height: 10px; border-radius: 999px; background: var(--papaya);
          box-shadow: 0 0 18px rgba(255,128,0,0.6);
        }

        .hero{
          border-radius: 28px;
          padding: 24px;
          border: 1px solid var(--bd);
          background:
            radial-gradient(950px 280px at 18% 0%, rgba(255,128,0,0.22), transparent 60%),
            radial-gradient(600px 260px at 92% 10%, rgba(255,255,255,0.06), transparent 60%),
            linear-gradient(180deg, rgba(255,255,255,0.03), rgba(255,255,255,0.015));
          box-shadow: var(--shadow);
        }
        .hero-title{
          font-family: Orbitron, Inter, sans-serif;
          font-size: 2.55rem;
          font-weight: 900;
          letter-spacing: -0.05em;
          margin: 0;
          color: var(--text);
        }
        .hero-sub{
          margin-top: 8px;
          color: var(--muted);
          font-size: 1.03rem;
          line-height: 1.3rem;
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

        .card{
          border: 1px solid var(--bd);
          border-radius: 18px;
          padding: 14px;
          background: var(--card);
          box-shadow: 0 10px 24px rgba(0,0,0,0.20);
        }
        .label { color: rgba(255,255,255,0.62); font-size: 0.9rem; }
        .kpi { font-size: 1.55rem; font-weight: 950; color: var(--text); }
        .small { color: rgba(255,255,255,0.68); font-size: 0.9rem; }

        .driver-card {
          border-radius: 18px;
          padding: 14px;
          border: 1px solid var(--bd);
          background: linear-gradient(135deg, rgba(255,255,255,0.05), rgba(255,255,255,0.02));
          transition: transform 140ms ease, border-color 140ms ease, box-shadow 140ms ease;
          box-shadow: 0 10px 26px rgba(0,0,0,0.22);
        }
        .driver-card:hover {
          transform: translateY(-3px);
          border-color: rgba(255,128,0,0.30);
          box-shadow: 0 18px 50px rgba(0,0,0,0.35);
        }
        .driver-row{ display:flex; align-items:center; gap:12px; }
        .avatar{
          width: 56px; height: 56px;
          border-radius: 999px;
          border: 2px solid rgba(255,128,0,0.35);
          overflow:hidden;
          background: rgba(255,255,255,0.06);
          box-shadow: 0 0 24px rgba(255,128,0,0.18);
          flex: 0 0 auto;
        }
        .avatar img{ width:100%; height:100%; object-fit:cover; }
        .badge{
          display:inline-flex; align-items:center; justify-content:center;
          width: 44px; height: 44px;
          border-radius: 14px;
          font-weight: 950;
          font-size: 1.05rem;
          color: rgba(0,0,0,0.88);
          box-shadow: 0 10px 26px rgba(0,0,0,0.25);
          margin-left: auto;
        }
        .dname { font-weight: 900; font-size: 1.05rem; color: var(--text); line-height: 1.1rem; }
        .dteam { color: rgba(255,255,255,0.65); font-size: 0.92rem; margin-top: 2px; }

        .how-grid{ display:grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 14px; }
        .how{
          border-radius: 18px; border: 1px solid var(--bd);
          padding: 14px; background: rgba(255,255,255,0.03);
        }
        .how h4{ margin:0; font-size: 1.0rem; color: var(--text); }
        .how p{ margin:7px 0 0 0; color: var(--muted); font-size: 0.92rem; line-height: 1.15rem; }
        .icon{
          width: 34px; height: 34px; border-radius: 12px;
          display:flex; align-items:center; justify-content:center;
          background: rgba(255,128,0,0.12);
          border: 1px solid rgba(255,128,0,0.25);
          margin-bottom: 10px;
          box-shadow: 0 0 18px rgba(255,128,0,0.15);
          font-weight: 900;
        }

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


def topbar():
    st.markdown(
        """
        <div class="topbar">
          <div class="topbar-row">
            <div class="brand"><span class="dot"></span> ARES • Strategy Product</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    c1, c2, c3, c4, c5 = st.columns([1, 1, 1, 1, 2])
    with c1:
        if st.button("Home", key="nav_home"):
            st.session_state["page"] = "Home"
            st.rerun()
    with c2:
        if st.button("Dashboard", key="nav_dash"):
            st.session_state["page"] = "Dashboard"
            st.rerun()
    with c3:
        if st.button("Compare", key="nav_compare"):
            st.session_state["page"] = "Compare"
            st.rerun()
    with c4:
        if st.button("Docs", key="nav_docs"):
            st.session_state["page"] = "Docs"
            st.rerun()
    with c5:
        st.caption("")

def tyre_badge(compound: str | None) -> str:
    c = (compound or "").upper()
    if c == "SOFT":
        return "🟥 SOFT"
    if c == "MEDIUM":
        return "🟨 MEDIUM"
    if c == "HARD":
        return "⬜ HARD"
    return "—"


def get_tyre_plan(final: dict) -> dict | None:
    return (final.get("simulation", {}) or {}).get("tyre_plan")


def tyre_plan_summary(tp: dict | None) -> str:
    if not tp:
        return "—"
    start = tp.get("start_compound")
    stints = tp.get("stints") or []
    if len(stints) >= 2:
        s2 = stints[1].get("compound")
        return f"{(start or '-')} → {(s2 or '-')}"
    return f"{(start or '-')}"


def tyre_plan_detail(tp: dict | None) -> str:
    if not tp:
        return "Sem tyre_plan no relatório."
    start = tp.get("start_compound")
    stints = tp.get("stints") or []
    s2 = stints[1].get("compound") if len(stints) >= 2 else None
    pit = (tp.get("pit_reference") or {}).get("best_pit_lap")
    note = (tp.get("notes") or [])
    note_txt = " • ".join(note[:2]) if note else ""
    base = f"Start: {tyre_badge(start)} | Stint2: {tyre_badge(s2)}"
    if pit:
        base += f" | ref pit: L{pit}"
    if note_txt:
        base += f"\n{note_txt}"
    return base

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


# ============================================================
# Reports / executions
# ============================================================
def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def list_executions(project_root: Path, limit: int = 200) -> list[dict]:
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
                items.append({"label": label, "final_json": frj, "final_md": sim / "final_report.md", "folder": sim})
            except Exception:
                continue

    items.sort(key=lambda x: x["folder"].stat().st_mtime, reverse=True)
    return items[:limit]


def summary(final: dict) -> dict:
    p = final["dataset"]["parameters"]
    sim = final["simulation"]
    top = sim["top3"][0]
    opt = sim.get("pit_optimizer", {})
    rf = final["model"]["rf_summary"]
    return {
        "season": int(p.get("season")),
        "round": int(p.get("round")),
        "driver": str(p.get("driver_id")),
        "recommended": sim.get("recommended_strategy"),
        "alpha": sim.get("alpha", None),
        "p50": float(top.get("p50", 0.0)),
        "p90": float(top.get("p90", 0.0)),
        "score": float(top.get("score", 0.0)),
        "best_pit": opt.get("best_pit_lap", None),
        "win": f"{opt.get('window',{}).get('start','-')}–{opt.get('window',{}).get('end','-')}",
        "rmse": float(rf.get("rmse_mean", 0.0)),
        "mae": float(rf.get("mae_mean", 0.0)),
    }


def pick_runs_by_season_round(execs: list[dict], season: int, round_: int) -> list[dict]:
    out = []
    for e in execs:
        try:
            final = load_json(e["final_json"])
            s = summary(final)
            if s["season"] == int(season) and s["round"] == int(round_):
                out.append({**e, "_final": final, "_s": s})
        except Exception:
            continue
    out.sort(key=lambda x: x["folder"].stat().st_mtime, reverse=True)
    return out


# ============================================================
# Auto-run (muda corrida/piloto)
# ============================================================
def selection_key(season: int, round_: int, driver_id: str) -> str:
    return f"{season}:{round_}:{driver_id}"


def maybe_autorun(
    season: int,
    round_: int,
    driver_id: str,
    mc_n: int,
    mc_seed: int,
    alpha: float,
    sc_prob: float,
    sc_duration: int,
    sc_penalty: float,
    enabled: bool,
):
    key = selection_key(season, round_, driver_id)
    last_key = st.session_state.get("_last_autorun_key")
    if not enabled or last_key == key:
        return

    df = fetch_laps_api(season, round_, driver_id)
    st.session_state["_last_autorun_key"] = key
    if df.empty:
        st.toast("Sem laps para esta combinação. Auto-run não executado.", icon="⚠️")
        return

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
    st.set_page_config(page_title="ARES V5.1", layout="wide")
    style_css()
    topbar()

    if "page" not in st.session_state:
        st.session_state["page"] = "Home"
    if "driver_choice" not in st.session_state:
        st.session_state["driver_choice"] = "norris"

    st.sidebar.header("Navegação")
    st.sidebar.radio("Página", ["Home", "Dashboard", "Compare", "Docs"], key="page")

    # ---------------- HOME ----------------
    if st.session_state["page"] == "Home":
        sel_driver = st.session_state["driver_choice"]
        hero_img = driver_image_path(sel_driver)

        colA, colB = st.columns([1.4, 1])
        with colA:
            st.markdown(
                """
                <div class="hero">
                  <div class="hero-title">ARES — V5.1 Premium</div>
                  <div class="hero-sub">
                    Um produto de engenharia de corrida: seleção de corrida/piloto → pit optimizer → Monte Carlo → Racecraft → histórico e comparação.
                  </div>
                  <div>
                    <span class="pill">Landing + Dashboard</span>
                    <span class="pill">Cache local</span>
                    <span class="pill">Auto-run</span>
                    <span class="pill">Compare pilotos</span>
                  </div>
                  <div class="how-grid">
                    <div class="how">
                      <div class="icon">①</div>
                      <h4>Selecionar</h4>
                      <p>Escolha temporada, corrida e piloto. O ARES valida dados automaticamente.</p>
                    </div>
                    <div class="how">
                      <div class="icon">②</div>
                      <h4>Otimizar & Simular</h4>
                      <p>Pit Optimizer + Monte Carlo com risco (p50/p90), com Safety Car auto por pista.</p>
                    </div>
                    <div class="how">
                      <div class="icon">③</div>
                      <h4>Decidir</h4>
                      <p>Briefing pronto + histórico comparável e validação por comparação.</p>
                    </div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.write("")
            if st.button("Entrar no Dashboard", type="primary"):
                st.session_state["page"] = "Dashboard"
                st.rerun()
            st.caption(f"Cache local: {CACHE_DIR}")

        with colB:
            if hero_img:
                st.image(hero_img, width="stretch")
            else:
                st.info("Coloque imagens em src/app/assets/drivers/ (norris.png, piastri.png...).")

        st.divider()
        st.subheader("Drivers (cards com avatar)")
        cols = st.columns(3)
        for i, d in enumerate(DRIVERS):
            with cols[i % 3]:
                uri = driver_avatar_uri(d["id"])
                img_html = f'<img src="{uri}" />' if uri else ""
                st.markdown(
                    f"""
                    <div class="driver-card">
                      <div class="driver-row">
                        <div class="avatar">{img_html}</div>
                        <div>
                          <div class="dname">{d['name']}</div>
                          <div class="dteam">{d['team']}</div>
                        </div>
                        <div class="badge" style="background:{d['color']}">{d['abbr']}</div>
                      </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button(f"Selecionar {d['name']}", key=f"pick_home_{d['id']}"):
                    st.session_state["driver_choice"] = d["id"]
                    st.rerun()
        return

    # ---------------- COMPARE (PILOTOS / MESMA CORRIDA) ----------------
    if st.session_state["page"] == "Compare":
        st.markdown(
            """
            <div class="hero">
              <div class="hero-title">Compare Pilotos</div>
              <div class="hero-sub">
                Escolha a corrida e compare dois pilotos na mesma corrida, usando as execuções salvas (runs).
              </div>
              <div>
                <span class="pill">A vs B</span>
                <span class="pill">Deltas</span>
                <span class="pill">Mesma corrida</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.write("")

        execs = list_executions(PROJECT_ROOT, limit=220)
        if not execs:
            st.info("Sem execuções ainda. Rode uma corrida no Dashboard.")
            return

        # corrida (season + race)
        colS, colR = st.columns([1, 2])
        with colS:
            season_cmp = st.number_input("Season (compare)", 1950, 2100, 2025, 1, key="cmp_season")

        races_cmp = fetch_races(int(season_cmp))
        if not races_cmp:
            st.warning("Sem corridas para essa temporada (API/cache).")
            return

        race_options = [(int(r["round"]), f"R{r['round']} — {r['raceName']} ({r.get('date','')})") for r in races_cmp]
        labels = [label for _, label in race_options]
        round_by_label = {label: rnd for rnd, label in race_options}

        with colR:
            race_label = st.selectbox("Race (compare)", labels, index=0, key="cmp_race_label")
        round_cmp = int(round_by_label[race_label])

        runs = pick_runs_by_season_round(execs, season_cmp, round_cmp)
        if not runs:
            st.error("Não existem execuções salvas para essa corrida. Rode no Dashboard primeiro.")
            return

        name_map = {d["id"]: d["name"] for d in DRIVERS}
        team_map = {d["id"]: d["team"] for d in DRIVERS}

        available_drivers = sorted(list({r["_s"]["driver"] for r in runs}))
        colA, colB = st.columns(2)
        with colA:
            driverA = st.selectbox(
                "Piloto A",
                available_drivers,
                index=0,
                format_func=lambda x: f"{name_map.get(x, x)} • {team_map.get(x, '')}",
                key="cmp_driverA",
            )
        with colB:
            driverB = st.selectbox(
                "Piloto B",
                available_drivers,
                index=min(1, len(available_drivers) - 1),
                format_func=lambda x: f"{name_map.get(x, x)} • {team_map.get(x, '')}",
                key="cmp_driverB",
            )

        def latest_run_for_driver(runs_: list[dict], driver_id: str) -> dict:
            for r in runs_:
                if r["_s"]["driver"] == driver_id:
                    return r
            return runs_[0]

        runA = latest_run_for_driver(runs, driverA)
        runB = latest_run_for_driver(runs, driverB)

        sA = runA["_s"]
        sB = runB["_s"]

        tpA = get_tyre_plan(runA["_final"])
        tpB = get_tyre_plan(runB["_final"])
        startA = tpA.get("start_compound") if tpA else None
        startB = tpB.get("start_compound") if tpB else None
        planA = tyre_plan_summary(tpA)
        planB = tyre_plan_summary(tpB)

        d_score = sB["score"] - sA["score"]
        d_p50 = sB["p50"] - sA["p50"]
        d_p90 = sB["p90"] - sA["p90"]
        d_risk = (sB["p90"] - sB["p50"]) - (sA["p90"] - sA["p50"])

        def badge(delta: float) -> str:
            return "🟢" if delta < 0 else ("🔴" if delta > 0 else "🟡")

        winner = "A" if sA["score"] < sB["score"] else ("B" if sB["score"] < sA["score"] else "Empate")
        st.success(
            f"Corrida: {sA['season']} • R{sA['round']} | "
            f"A: {name_map.get(driverA, driverA)} vs B: {name_map.get(driverB, driverB)} | "
            f"Vencedor (Score): **{winner}**\n\n"
            f"Tyres: A {tyre_badge(startA)} ({planA})  •  B {tyre_badge(startB)} ({planB})"
        )

        k1, k2, k3, k4 = st.columns(4)
        with k1:
            kpi_card(f"{badge(d_score)} Δ Score (B−A)", f"{d_score:+.2f}", "negativo = B melhor")
        with k2:
            kpi_card(f"{badge(d_p50)} Δ p50 (B−A)", f"{d_p50:+.2f}s", "negativo = B mais rápido")
        with k3:
            kpi_card(f"{badge(d_p90)} Δ p90 (B−A)", f"{d_p90:+.2f}s", "negativo = B mais robusto")
        with k4:
            kpi_card(f"{badge(d_risk)} Δ Risk (B−A)", f"{d_risk:+.2f}s", "negativo = B menos risco")

        st.subheader("Tabela lado a lado")
        df = pd.DataFrame(
            [
                {"metric": "driver", "A": name_map.get(driverA, driverA), "B": name_map.get(driverB, driverB)},
                {"metric": "team", "A": team_map.get(driverA, ""), "B": team_map.get(driverB, "")},
                {"metric": "recommended", "A": sA["recommended"], "B": sB["recommended"]},
                {"metric": "best_pit", "A": sA["best_pit"], "B": sB["best_pit"]},
                {"metric": "pit_window", "A": sA["win"], "B": sB["win"]},
                {"metric": "score", "A": round(sA["score"], 2), "B": round(sB["score"], 2)},
                {"metric": "p50", "A": round(sA["p50"], 2), "B": round(sB["p50"], 2)},
                {"metric": "p90", "A": round(sA["p90"], 2), "B": round(sB["p90"], 2)},
                {"metric": "risk(p90-p50)", "A": round(sA["p90"] - sA["p50"], 2), "B": round(sB["p90"] - sB["p50"], 2)},
                {"metric": "rmse", "A": round(sA["rmse"], 3), "B": round(sB["rmse"], 3)},
                {"metric": "mae", "A": round(sA["mae"], 3), "B": round(sB["mae"], 3)},
                {"metric": "start_tyre", "A": tyre_badge(startA), "B": tyre_badge(startB)},
                {"metric": "tyre_plan", "A": planA, "B": planB},
            ]
        )
        st.dataframe(df, width="stretch", hide_index=True)

        copen1, copen2 = st.columns(2)
        with copen1:
            if st.button("Abrir pasta A no Explorer"):
                os.startfile(str(runA["folder"]))
        with copen2:
            if st.button("Abrir pasta B no Explorer"):
                os.startfile(str(runB["folder"]))

        st.caption("Compare por corrida: só aparecem pilotos que você já rodou para esse R.")
        return

    # ---------------- DOCS ----------------
    if st.session_state["page"] == "Docs":
        st.markdown(
            """
            <div class="hero">
              <div class="hero-title">Docs</div>
              <div class="hero-sub">
                Checklist de documentação + texto pronto para colar no TCC.
              </div>
              <div>
                <span class="pill">Arquitetura</span>
                <span class="pill">Reprodutibilidade</span>
                <span class="pill">Evidências</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.write("")
        st.subheader("Checklist de prints (mínimo perfeito)")
        st.markdown(
            """
            1. **Home (Landing)** — hero + how it works + drivers  
            2. **Dashboard** — sidebar inputs + drivers  
            3. **Briefing** — cards (recommended, pit, p50/p90, risk)  
            4. **Histórico** — execução selecionada + “abrir pasta”  
            5. **Compare Pilotos** — deltas + tabela lado a lado  
            """
        )
        st.subheader("Texto pronto (Implementação)")
        st.code(
            """O ARES (Autonomous Racing Engineering System) foi implementado como um produto interativo
para suporte à decisão estratégica em corridas de Fórmula 1. A aplicação permite selecionar temporada,
corrida e piloto; executar automaticamente um pipeline reprodutível; e apresentar recomendações com
evidências (pit optimizer e Monte Carlo), além de comparação entre pilotos na mesma corrida.

Para aumentar confiabilidade, a coleta de dados utiliza cache local persistente, reduzindo impacto de
instabilidade de API e acelerando execuções repetidas. Os artefatos gerados por execução incluem
relatórios estruturados (JSON/Markdown) e figuras, armazenados por execução, permitindo auditoria,
reprodução e comparação entre resultados.""",
            language="markdown",
        )
        st.caption(f"Cache local: {CACHE_DIR}")
        return

    # ---------------- DASHBOARD ----------------
    st.markdown(
        """
        <div class="hero">
          <div class="hero-title">Dashboard</div>
          <div class="hero-sub">
            Selecione corrida e piloto → Auto-run → Briefing e evidências prontos para documentação.
          </div>
          <div>
            <span class="pill">Briefing Premium</span>
            <span class="pill">Safety Car Auto</span>
            <span class="pill">Cache local</span>
            <span class="pill">Compare Pilotos</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")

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

    st.sidebar.caption(f"Nesta pista: SC≈{suggested:.2f} (eventos {prior.get('n_events',0)}/{prior.get('n_used',0)})")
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

    if autorun and not run_manual:
        try:
            maybe_autorun(
                int(season),
                int(round_),
                driver_choice,
                int(mc_n),
                int(mc_seed),
                float(alpha),
                float(sc_prob),
                int(sc_duration),
                float(sc_penalty),
                enabled=True,
            )
        except Exception as e:
            st.warning(f"Auto-run falhou (não crítico): {e}")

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

    st.subheader("Drivers")
    cols = st.columns(3)
    for i, d in enumerate(DRIVERS):
        with cols[i % 3]:
            uri = driver_avatar_uri(d["id"])
            img_html = f'<img src="{uri}" />' if uri else ""
            st.markdown(
                f"""
                <div class="driver-card">
                  <div class="driver-row">
                    <div class="avatar">{img_html}</div>
                    <div>
                      <div class="dname">{d['name']}</div>
                      <div class="dteam">{d['team']}</div>
                    </div>
                    <div class="badge" style="background:{d['color']}">{d['abbr']}</div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(f"Selecionar {d['name']}", key=f"pick_dash_{d['id']}"):
                st.session_state["driver_choice"] = d["id"]
                st.rerun()

    st.divider()
    st.subheader("Histórico de execuções (para documentação)")
    execs = list_executions(PROJECT_ROOT, limit=120)
    if not execs:
        st.info("Sem execuções ainda. Rode uma corrida.")
        st.stop()

    chosen_label = st.selectbox("Abrir execução", options=[e["label"] for e in execs], index=0)
    chosen_exec = next(e for e in execs if e["label"] == chosen_label)

    cA, cB, cC = st.columns([1, 1, 1])
    with cA:
        if st.button("Abrir pasta no Explorer"):
            os.startfile(str(chosen_exec["folder"]))
    with cB:
        st.caption(f"Pasta: {chosen_exec['folder']}")
    with cC:
        st.caption("Dica: tire prints aqui pro TCC.")

    final = load_json(chosen_exec["final_json"])
    p = final["dataset"]["parameters"]
    top3 = final["simulation"]["top3"]
    best = top3[0]
    opt = final["simulation"].get("pit_optimizer", {})
    pit_lap = opt.get("best_pit_lap", "-")
    risk = float(best["p90"] - best["p50"])

    tp = get_tyre_plan(final)

    st.subheader("Briefing (cards grandes)")
    b1, b2, b3, b4, b5 = st.columns(5)

    with b1:
        kpi_card("Recommended", final["simulation"]["recommended_strategy"], "nominal")
    with b2:
        kpi_card("Best pit", str(pit_lap), f"window {opt.get('window',{}).get('start','-')}–{opt.get('window',{}).get('end','-')}")
    with b3:
        kpi_card("p50 / p90", f"{fmt_s(float(best['p50']))} / {fmt_s(float(best['p90']))}", "mediana vs cauda")
    with b4:
        kpi_card("Risk spread", fmt_s(risk), "p90 - p50")
    with b5:
        # pneus
        start = tp.get("start_compound") if tp else None
        plan = tyre_plan_summary(tp)
        kpi_card("Tyre plan", tyre_badge(start), plan)

    with st.expander("Tyre Advisor (detalhes)", expanded=False):
        st.write(tyre_plan_detail(tp))
        if tp:
            st.caption("Obs.: recomendações são heurísticas (sem composto oficial).")

    tab0, tab1, tab2 = st.tabs(["Resumo", "Monte Carlo", "Relatório"])
    with tab0:
        tp = get_tyre_plan(final)
        st.markdown(
            f"""
            - **Caso:** {p.get('season')} R{p.get('round')} • driver={p.get('driver_id')}
            - **Safety Car (auto):** {st.session_state.get("sc_prob_value", DEFAULT_SC_FALLBACK):.2f}
            - **Recomendação:** {final["simulation"]["recommended_strategy"]} • pit L{pit_lap}
            - **Type plan:** {tyre_plan_summary(tp)} (start {tyre_badge(tp.get("start_compund")if tp else None)})
            """.strip()
        )

    with tab1:
        st.dataframe(
            [{"strategy": it["strategy"], "score": it["score"], "p50": it["p50"], "p90": it["p90"]} for it in top3],
            width="stretch",
            hide_index=True,
        )

    with tab2:
        final_md = chosen_exec["final_md"]
        if final_md.exists():
            st.code(final_md.read_text(encoding="utf-8"), language="markdown")
        else:
            st.warning("final_report.md não encontrado.")


if __name__ == "__main__":
    main()
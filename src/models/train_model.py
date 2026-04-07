import json
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
import joblib
import math


def get_latest_dataset_id(project_root: Path) -> str:
    processed_root = project_root / "data" / "processed"
    ds_dirs = [p for p in processed_root.iterdir() if p.is_dir() and p.name.startswith("ds_")]
    if not ds_dirs:
        raise FileNotFoundError("Nenhum dataset_id encontrado em data/processed/")
    latest = max(ds_dirs, key=lambda p: p.stat().st_mtime)
    return latest.name


def save_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def rmse(y_true, y_pred) -> float:
    return math.sqrt(mean_squared_error(y_true, y_pred))


def evaluate_model_ts(model, X, y, n_splits=5):
    """
    Avaliação com validação temporal (TimeSeriesSplit):
    - treina em blocos anteriores, testa em blocos posteriores
    """
    tscv = TimeSeriesSplit(n_splits=n_splits)
    fold_metrics = []
    residual_rows = []

    for fold, (train_idx, test_idx) in enumerate(tscv.split(X), start=1):
        X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
        y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        m = {
            "fold": fold,
            "mae": float(mean_absolute_error(y_test, y_pred)),
            "rmse": float(rmse(y_test, y_pred)),
            "r2": float(r2_score(y_test, y_pred)),
            "n_train": int(len(train_idx)),
            "n_test": int(len(test_idx)),
        }
        fold_metrics.append(m)

        # resíduos para Monte Carlo (y - y_pred)
        for i, idx in enumerate(test_idx):
            residual_rows.append({
                "fold": fold,
                "row_index": int(idx),
                "y_true": float(y_test.iloc[i]),
                "y_pred": float(y_pred[i]),
                "residual": float(y_test.iloc[i] - y_pred[i]),
            })

    # métricas agregadas
    dfm = pd.DataFrame(fold_metrics)
    summary = {
        "mae_mean": float(dfm["mae"].mean()),
        "mae_std": float(dfm["mae"].std(ddof=0)),
        "rmse_mean": float(dfm["rmse"].mean()),
        "rmse_std": float(dfm["rmse"].std(ddof=0)),
        "r2_mean": float(dfm["r2"].mean()),
        "r2_std": float(dfm["r2"].std(ddof=0)),
    }

    residuals_df = pd.DataFrame(residual_rows)
    return fold_metrics, summary, residuals_df


def main():
    project_root = Path(__file__).resolve().parents[2]  # .../ARES_TCC
    dataset_id = get_latest_dataset_id(project_root)

    processed_dir = project_root / "data" / "processed" / dataset_id
    df = pd.read_csv(processed_dir / "laps_processed.csv")

    # Ordenar por lap (garante sequência temporal)
    df = df.sort_values("lap").reset_index(drop=True)

    # Features (MVP + avançadas que você já calculou)
    feature_cols = [
        "lap",
        "stint",
        "lap_in_stint",
        "delta_prev_lap_s",
        "rolling_mean_s",
        "rolling_std_s",
        "zscore_stint_pace",
        "stint_age_ratio",
    ]

    # Alguns valores iniciais de rolling podem ficar NaN (primeiras voltas)
    df_model = df.dropna(subset=feature_cols + ["lap_time_s"]).copy()

    X = df_model[feature_cols]
    y = df_model["lap_time_s"]

    # ---------
    # MODELO 1: Baseline (Dummy)
    # ---------
    dummy = DummyRegressor(strategy="mean")
    dummy_folds, dummy_summary, dummy_residuals = evaluate_model_ts(dummy, X, y, n_splits=5)

    # ---------
    # MODELO 2: Random Forest (robusto e fácil)
    # ---------
    rf = RandomForestRegressor(
        n_estimators=400,
        random_state=42,
        min_samples_leaf=2,
        n_jobs=-1
    )
    rf_folds, rf_summary, rf_residuals = evaluate_model_ts(rf, X, y, n_splits=5)

    # escolher melhor (menor RMSE médio)
    best = "random_forest" if rf_summary["rmse_mean"] < dummy_summary["rmse_mean"] else "dummy_mean"

    # Treinar modelo final em TODOS os dados (para uso na simulação)
    final_model = rf if best == "random_forest" else dummy
    final_model.fit(X, y)

    # versionamento
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    model_version = f"model_{best}_{ts}"

    model_dir = project_root / "models" / dataset_id / model_version
    model_dir.mkdir(parents=True, exist_ok=True)

    # salvar artefatos
    joblib.dump(final_model, model_dir / "model.pkl")

    # salvar resíduos do modelo escolhido (para Monte Carlo)
    chosen_residuals = rf_residuals if best == "random_forest" else dummy_residuals
    chosen_residuals.to_csv(model_dir / "residuals.csv", index=False, encoding="utf-8")

    metrics = {
        "dataset_id": dataset_id,
        "model_version": model_version,
        "feature_cols": feature_cols,
        "n_rows_raw": int(len(df)),
        "n_rows_used": int(len(df_model)),
        "models": {
            "dummy_mean": {
                "folds": dummy_folds,
                "summary": dummy_summary,
            },
            "random_forest": {
                "folds": rf_folds,
                "summary": rf_summary,
            }
        },
        "selected_model": best,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "validation": {
            "method": "TimeSeriesSplit",
            "n_splits": 5
        }
    }

    save_json(model_dir / "metrics.json", metrics)

    train_manifest = {
        "dataset_id": dataset_id,
        "model_version": model_version,
        "selected_model": best,
        "artifacts": {
            "model_pkl": "model.pkl",
            "residuals_csv": "residuals.csv",
            "metrics_json": "metrics.json",
        },
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    save_json(model_dir / "train_manifest.json", train_manifest)

    # prints
    print("Treinamento concluído!")
    print("dataset_id:", dataset_id)
    print("model_version:", model_version)
    print("rows used:", len(df_model), "/", len(df))
    print("\nDummy summary:", dummy_summary)
    print("RF summary   :", rf_summary)
    print("\n Modelo selecionado:", best)
    print("Salvo em:", model_dir)


if __name__ == "__main__":
    main()
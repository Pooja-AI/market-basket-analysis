"""
MLflow experiment tracking for mining runs. Logs params/metrics so that
support/confidence/lift thresholds and rule counts are comparable across runs.
Fails open (logs a warning, returns None) if the tracking server is unreachable.
"""
from __future__ import annotations

import logging
import os

logger = logging.getLogger("mba.tracking")

MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
EXPERIMENT_NAME = "market-basket-analysis"


def log_run(algorithm: str, params: dict, metrics: dict) -> str | None:
    try:
        import mlflow

        mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
        mlflow.set_experiment(EXPERIMENT_NAME)
        with mlflow.start_run(run_name=f"{algorithm}-run") as run:
            mlflow.log_params(params)
            mlflow.log_metrics(metrics)
            return run.info.run_id
    except Exception as exc:  # noqa: BLE001
        logger.warning("MLflow logging skipped: %s", exc)
        return None

"""Check the shipped models on the entire next-month replay, including early overs."""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import log_loss
from threadpoolctl import threadpool_limits

from ipl_predictor.common import load_models


def test_recompute_live_metrics():
    root = Path(__file__).resolve().parents[1] / "models"
    report = json.loads((root / "deployment_report.json").read_text())
    for name, digest in report["sha256"].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
    data = pd.read_csv(root / "state_holdout.csv")
    assert len(data) == 7452 and data.match.nunique() == 31
    assert report["training"]["last"] < data.date.min() == "2026-05-01"
    assert data.date.max() == "2026-05-31"
    assert set(data.innings) == {1, 2}
    assert data.balls_left.max() >= 119
    score, win = load_models()
    features = data[["innings", "runs", "wickets", "balls_left", "target"]]
    with threadpool_limits(limits=1):
        errors = score.predict(features) - data.total
        probs = win.predict_proba(features)[:, 1]
    assert report["deployment_score_metrics_test"] == pytest.approx(
        dict(mae=abs(errors).mean(), rmse=np.sqrt((errors**2).mean())))
    assert report["deployment_win_metrics_test"] == pytest.approx(
        dict(log_loss=log_loss(data.win, probs), brier=((probs-data.win)**2).mean(),
             accuracy=((probs >= 0.5) == data.win).mean()))
    # Independently gate the current model on difficult situations too.
    death = data.balls_left <= 24
    chase = (data.innings == 2) & (data.balls_left <= 48) & (
        (data.target-data.runs)*6/data.balls_left - data.runs*6/(120-data.balls_left).clip(lower=1) >= 1.25)
    for mask, loss, brier in [(death, 0.95, 0.35), (chase, 1.10, 0.40)]:
        assert mask.sum() >= 50
        assert log_loss(data.win[mask], probs[mask],labels=[0,1]) <= loss
        assert ((data.win[mask]-probs[mask])**2).mean() <= brier

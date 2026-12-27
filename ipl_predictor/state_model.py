"""Adapters shared between training and the web app, CLI and dashboard."""

import numpy as np


def inputs(df):
    x = df[["innings", "runs", "wickets", "balls_left", "target"]].astype(float).copy()
    x["target"] = x.target.where(x.innings == 2, 0)
    x["remaining"] = x.target - x.runs
    x["pace"] = x.runs / (120 - x.balls_left).clip(lower=1)
    x["required"] = x.remaining / x.balls_left.clip(lower=1)
    x["par_gap"] = (
        x.runs
        - (120 - x.balls_left) * 1.6
        + (120 - x.balls_left) * 0.32
        - x.wickets * 6
    )
    return x


class StateScore:
    def __init__(self, model):
        self.model = model

    def predict(self, frame):
        x = inputs(frame)
        return x.runs.to_numpy() + np.maximum(0, self.model.predict(x))


class StateWin:
    def __init__(self, model):
        self.model = model

    def predict_proba(self, frame):
        return self.model.predict_proba(inputs(frame))

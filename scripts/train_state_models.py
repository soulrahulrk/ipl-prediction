"""Train on earlier matches only. No end-of-match fields enter inference."""

import hashlib
import joblib
import sklearn
import json
import os
from pathlib import Path
import sys

os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np
import pandas as pd
from sklearn.ensemble import (
    HistGradientBoostingRegressor,
    HistGradientBoostingClassifier,
)
from sklearn.metrics import log_loss

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def events(path):
    import zipfile

    with zipfile.ZipFile(path) as z:
        for name in sorted(z.namelist()):
            if not name.endswith(".json"):
                continue
            game = json.loads(z.read(name))
            info = game["info"]
            day = info["dates"][0]
            outcome = info["outcome"]
            if (
                day < "2014"
                or day > "2026-05-31"
                or "winner" not in outcome
                or "method" in outcome
                or len(game["innings"]) != 2
            ):
                continue
            target = 0
            for inn, frame in enumerate(game["innings"], 1):
                if frame.get("target", {}).get("overs", 20) != 20:
                    continue
                balls = runs = wickets = 0
                samples = []
                for over in frame["overs"]:
                    for ball in over["deliveries"]:
                        extras = ball.get("extras", {})
                        balls += int("wides" not in extras and "noballs" not in extras)
                        runs += ball["runs"]["total"]
                        wickets += sum(
                            w["kind"] != "retired hurt" for w in ball.get("wickets", [])
                        )
                        if (
                            balls < 120
                            and wickets < 10
                            and (not target or runs < target)
                        ):
                            samples.append(
                                (
                                    name[:-5],
                                    day,
                                    inn,
                                    runs,
                                    wickets,
                                    120 - balls,
                                    target,
                                    int(outcome["winner"] == frame["team"]),
                                )
                            )
                for state in samples:
                    yield (*state, runs)
                target = runs + 1


from ipl_predictor.state_model import inputs, StateScore, StateWin


def metrics(df, pred, prob):
    err = pred - df.total.to_numpy()
    return dict(
        mae=float(np.mean(abs(err))), rmse=float(np.sqrt(np.mean(err**2)))
    ), dict(
        log_loss=float(log_loss(df.win, prob)),
        brier=float(np.mean((prob - df.win) ** 2)),
        accuracy=float(np.mean((prob >= 0.5) == df.win)),
    )


if __name__ == "__main__":
    df = pd.DataFrame(
        events(sys.argv[1]),
        columns="match date innings runs wickets balls_left target win total".split(),
    )
    out = ROOT / "models"

    def write(name, data):
        (out / name).write_text(
            json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf8", newline="\n"
        )

    train = df[df.date < "2026-05"]
    X = inputs(train)
    kw = dict(
        max_iter=90,
        max_leaf_nodes=12,
        min_samples_leaf=120,
        learning_rate=0.075,
        l2_regularization=10,
        random_state=42,
        early_stopping=False,
    )
    weights = np.where(train.date >= "2023", 4.0, 1.0)
    # Estimate interval width on 2025 from a separate fit, before refitting through April.
    prior = train.date < "2025"
    cal = HistGradientBoostingRegressor(**kw).fit(
        X[prior], (train.total - train.runs)[prior], sample_weight=weights[prior]
    )
    error = train.total[~prior].to_numpy() - StateScore(cal).predict(train[~prior])
    reg = StateScore(
        HistGradientBoostingRegressor(**kw).fit(
            X, train.total - train.runs, sample_weight=weights
        )
    )
    clf = StateWin(
        HistGradientBoostingClassifier(**kw).fit(X, train.win, sample_weight=weights)
    )
    test = df[df.date >= "2026-05"].copy()
    assert not set(train.match).intersection(test.match)
    pred = reg.predict(test)
    prob = clf.predict_proba(test)[:, 1]
    score, win = metrics(test, pred, prob)
    print(test.match.nunique(), len(test), score, win, flush=True)
    if not (
        score["mae"] <= 17.5
        and score["rmse"] <= 22
        and win["log_loss"] <= 0.56
        and win["brier"] <= 0.19
        and win["accuracy"] >= 0.64
    ):
        raise SystemExit("Candidate failed release gates. Existing models preserved.")
    for name, model in [("score", reg), ("win", clf)]:
        joblib.dump(model, out / (name + "_model.pkl"), compress=3)
    test.to_csv(out / "state_holdout.csv", index=False, lineterminator="\n")
    write(
        "score_uncertainty.json",
        dict(
            residual_q10=float(np.quantile(error, 0.1)),
            residual_q90=float(np.quantile(error, 0.9)),
            residual_std=float(np.std(error)),
            source="state_hgb:2025_to_2026-04",
        ),
    )
    write(
        "win_stability_profile.json",
        dict(
            enabled=False,
            alpha_death=0.0,
            alpha_high_pressure=0.0,
            pressure_rr_gap_threshold=1.25,
            pressure_balls_left_max=48.0,
            source="state_hgb",
        ),
    )
    assets = [
        "score_model.pkl",
        "win_model.pkl",
        "state_holdout.csv",
        "win_stability_profile.json",
        "score_uncertainty.json",
    ]
    write(
        "deployment_report.json",
        dict(
            deployment_scope="regulation_2014_to_april_2026",
            deployment_score_model="state_hgb_runs_remaining",
            deployment_win_model="state_hgb_batting_side",
            deployment_score_metrics_test=score,
            deployment_win_metrics_test=win,
            training=dict(
                matches=train.match.nunique(),
                rows=len(train),
                first=train.date.min(),
                last=train.date.max(),
            ),
            holdout=dict(
                matches=test.match.nunique(),
                rows=len(test),
                first=test.date.min(),
                last=test.date.max(),
            ),
            sklearn=sklearn.__version__,
            source_sha256=hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest(),
            sha256={
                name: hashlib.sha256((out / name).read_bytes()).hexdigest()
                for name in assets
            },
        ),
    )

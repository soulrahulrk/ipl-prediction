import json
from pathlib import Path
from functools import lru_cache

MODELS = Path(__file__).resolve().parents[1] / "models"


@lru_cache(maxsize=4)
def load(name):
    return json.loads((MODELS / (name + ".json")).read_text(encoding="utf8"))


def ipl(data):
    vals = []
    for k, lo, hi in (("over", 5, 19), ("runs", 0, 500), ("wickets", 0, 9)):
        v = data.get(k)
        if type(v) is not int or v < lo or v > hi:
            raise ValueError(f"Use a whole number between {lo} and {hi} for {k}.")
        vals.append(v)
    n, r, w = vals
    b, rv, wv, sq = load("ipl")[str(n)]
    future = max(0, b + rv * r + wv * w + sq * w * w)
    band = load("ipl_bands")[str(n)]
    projected = round(r + future)
    outside = not (
        band["min_runs"] <= r <= band["max_runs"] and w <= band["max_wickets"]
    )
    return dict(
        projected=projected,
        remaining=projected - r,
        historical_range=None
        if outside
        else [max(r, projected - band["radius"]), projected + band["radius"]],
        outside_history=outside,
        reference_states=band["count"],
        run_rate=round(20 * r / n),
        overs_left=20 - n,
        pace=round(r / n, 2),
        wickets_left=10 - w,
    )


WORKFLOWS = {"ipl": ipl}

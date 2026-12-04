"""Eval C: unit tests for the scoring step. Run with `pytest evals`."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import score
ROOT = Path(__file__).resolve().parent.parent


def job(pro, d, passed, weather=False):
    return dict(pro=pro, d=d, passed=passed, weather=weather, first=False, rebooked=None)
P = dict(id="P1", name="Test Pro", market="Austin")


def test_tier_cutoffs():
    assert score.tier_of(95) == "gold" and score.tier_of(94.9) == "green"
    assert score.tier_of(88) == "green" and score.tier_of(87.9) == "coach" and score.tier_of(None) == "new"


def test_minimum_volume_gives_no_score():
    v = score.pro_view(P, [job("P1", -d, [1] * 10) for d in range(1, 10)], True)
    assert v["n"] == 9 and v["score"] is None and v["tier"] == "new"


def test_score_and_weakest_standard():
    jobs = [job("P1", -d, [1] * 9 + [0 if d % 2 else 1]) for d in range(1, 13)]   # standard 10 fails half the time
    v = score.pro_view(P, jobs, True)
    assert v["ok"] and v["weakest"] == 9 and abs(v["score"] - 95) < 1e-9 and v["tier"] == "gold"


def test_weather_days_left_out_when_asked():
    jobs = [job("P1", -d, [1] * 10) for d in range(1, 11)] + [job("P1", -12, [0] * 10, weather=True)]
    assert score.pro_view(P, jobs, True)["score"] == 100
    assert score.pro_view(P, jobs, False)["score"] < 100


def test_trend_needs_enough_prior_jobs():
    cur = [job("P1", -d, [1] * 10) for d in range(1, 11)]
    assert score.pro_view(P, cur, True)["trend"] is None
    prior = [job("P1", -d, [1] * 5 + [0] * 5) for d in range(30, 40)]
    assert round(score.pro_view(P, cur + prior, True)["trend"]) == 50


def test_output_adds_up():
    card = json.loads((ROOT / "out/scorecard.json").read_text())["variants"]["excl"]
    assert len(card["pros"]) == 60 and all(x["at_risk"] >= 0 for x in card["risk"])
    assert all(0 <= v["score"] <= 100 for v in card["pros"] if v["ok"])
    assert all(v["tier"] == "new" for v in card["pros"] if not v["ok"])

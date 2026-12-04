#!/usr/bin/env python3
"""Step 2. Score every Pro against the ten standards. No LLM: plain, testable code.

Reads data/*.json, writes out/scorecard.json with two variants: weather days
left out of the score (the default) and included.
"""
import json
from pathlib import Path
from standards import STANDARDS, MARKETS, GOLD, GREEN, MIN_JOBS, REPEAT_VALUE

ROOT = Path(__file__).resolve().parent.parent


def rates(jobs):
    n = len(jobs)
    per = [sum(j["passed"][s] for j in jobs) / n if n else 0 for s in range(10)]
    return per, (sum(per) / 10 if n else 0)


def tier_of(score):
    if score is None:
        return "new"
    return "gold" if score >= GOLD else "green" if score >= GREEN else "coach"


def pro_view(p, jobs, exclude_weather):
    mine = [j for j in jobs if j["pro"] == p["id"]]
    pick = lambda lo, hi: [j for j in mine if lo <= j["d"] <= hi and not (exclude_weather and j["weather"])]
    cur, prior = pick(-27, -1), pick(-55, -28)
    per, overall = rates(cur)
    ok = len(cur) >= MIN_JOBS
    score = overall * 100 if ok else None
    trend = (overall - rates(prior)[1]) * 100 if ok and len(prior) >= MIN_JOBS else None
    return dict(id=p["id"], name=p["name"], market=p["market"], n=len(cur), ok=ok,
                score=score, tier=tier_of(score), trend=trend, rates=per,
                weakest=per.index(min(per)) if ok else None,
                weather_jobs=sum(1 for j in mine if -27 <= j["d"] <= -1 and j["weather"]))


def variant(pros, jobs, exclude_weather):
    views = [pro_view(p, jobs, exclude_weather) for p in pros]
    by_id = {v["id"]: v for v in views}
    recent = [j for j in jobs if -27 <= j["d"] <= -1 and not (exclude_weather and j["weather"])]
    market_of = {p["id"]: p["market"] for p in pros}
    heat = {m: rates([j for j in recent if market_of[j["pro"]] == m])[0] for m in MARKETS}
    heat["Network"] = rates(recent)[0]
    scored = [v for v in views if v["ok"]]
    network = sum(v["score"] * v["n"] for v in scored) / sum(v["n"] for v in scored)
    # rebook rate by tier, from jobs old enough to know the answer
    rebook = {}
    for t in ("gold", "green", "coach"):
        js = [j for j in jobs if j["rebooked"] is not None and by_id[j["pro"]]["tier"] == t]
        rebook[t] = dict(n=len(js), rate=sum(j["rebooked"] for j in js) / len(js) if js else 0)
    gold = rebook["gold"]["rate"]
    risk = []
    for v in views:
        if v["tier"] in ("green", "coach"):
            gap = max(0, gold - rebook[v["tier"]]["rate"])
            risk.append(dict(id=v["id"], customers=v["n"], at_risk=v["n"] * REPEAT_VALUE * gap))
    risk.sort(key=lambda x: -x["at_risk"])
    by_market = {m: sum(x["at_risk"] for x in risk if by_id[x["id"]]["market"] == m) for m in MARKETS}
    return dict(pros=views, network_score=network, heat=heat, rebook=rebook, risk=risk,
                risk_total=sum(x["at_risk"] for x in risk), risk_by_market=by_market,
                jobs_scored=sum(v["n"] for v in views))


def main():
    pros = json.loads((ROOT / "data/pros.json").read_text())
    jobs = json.loads((ROOT / "data/jobs.json").read_text())
    as_of, pros = pros["as_of"], pros["pros"]
    excl = variant(pros, jobs, True)
    tier_of_pro = {v["id"]: v["tier"] for v in excl["pros"]}
    name_of = {p["id"]: p["name"] for p in pros}
    first_jobs = [dict(id=j["id"], customer=j["customer"], pro=j["pro"], d=j["d"], met=sum(j["passed"]), rebooked=j["rebooked"])
                  for j in jobs if j["first"] and j["d"] >= -27]
    calls = [dict(id=j["id"], customer=j["customer"], pro=j["pro"], d=j["d"], missed=[i for i, x in enumerate(j["passed"]) if not x])
             for j in jobs if j["d"] >= -3 and j["passed"].count(0) >= 3]
    out = dict(as_of=as_of, standards=[dict(name=s[0], short=s[1], meaning=s[2]) for s in STANDARDS], markets=MARKETS,
               params=dict(gold=GOLD, green=GREEN, min_jobs=MIN_JOBS, repeat_value=REPEAT_VALUE),
               variants=dict(excl=excl, incl=variant(pros, jobs, False)), first_jobs=first_jobs, calls=calls[:12])
    (ROOT / "out").mkdir(exist_ok=True)
    (ROOT / "out/scorecard.json").write_text(json.dumps(out))
    t = [v["tier"] for v in excl["pros"]]
    print(f"scored {excl['jobs_scored']} jobs: gold {t.count('gold')}, green {t.count('green')}, coach {t.count('coach')}, not enough data {t.count('new')}")


if __name__ == "__main__":
    main()

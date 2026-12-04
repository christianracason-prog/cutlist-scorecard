#!/usr/bin/env python3
"""Step 1. Make synthetic Pros, jobs and today's schedule.

Stand-in for the real feed (job events, app check-ins, photo review, claims).
Fixed seed, so the same run gives the same data. Writes data/pros.json,
data/jobs.json and data/today.json.
"""
import datetime as dt, json, random, sys
from pathlib import Path
from standards import MARKETS

SEED = 20261204
FIRST = "Alicia Marcus Priya Tom Grace Devon Lena Omar Rosa Ben Hannah Jamal Chloe Victor Nina Sam Erin Raj Kim Luis Maya Owen Tara Gabe Ivy Noah Zoe Eli June Paul".split()
LAST = "Nguyen Patel Brooks Garcia Kim Okafor Schmidt Rivera Cole Huang Bennett Diaz Foster Moreno Shah Lopez Ward Price Ellis Grant Reyes Hart Boyd Lane".split()
OFFSET = [-.03, 0, .01, .02, .02, .03, -.06, .01, -.05, 0]   # some standards are harder everywhere
clamp = lambda x, a, b: max(a, min(b, x))


def main(as_of: dt.date, out: Path):
    r = random.Random(SEED)
    name = lambda: f"{r.choice(FIRST)} {r.choice(LAST)}"
    weather = {(m, d): r.random() < .13 for m in MARKETS for d in range(-56, 1)}
    pros = []
    for i in range(60):
        pros.append(dict(id=f"P{100+i}", name=name(), market=MARKETS[i % 5],
                         base=.78 + .21 * r.random() ** .6, weak=r.randrange(10), penalty=.10 + r.random() * .15,
                         drift=(r.random() - .5) * .08, start=-r.randint(5, 18) if i % 12 == 0 else -90))
    jobs, n = [], 1
    for p in pros:
        for d in range(max(-55, p["start"]), 0):
            day = as_of + dt.timedelta(days=d)
            if day.weekday() == 6 or r.random() > .72:
                continue
            wx, first = weather[(p["market"], d)], r.random() < .14
            passed = []
            for s in range(10):
                q = p["base"] + OFFSET[s] - (p["penalty"] if s == p["weak"] else 0) + (p["drift"] if d >= -27 else 0)
                q += -.12 if wx and s in (0, 2, 5) else 0
                q += -.02 if first else 0
                passed.append(1 if r.random() < clamp(q, .35, .995) else 0)
            fails = 10 - sum(passed)
            rebooked = (r.random() < clamp(.8 - .075 * fails - (.08 if first else 0), .05, .92)) if d <= -14 else None
            jobs.append(dict(id=f"J{5000+n}", pro=p["id"], date=day.isoformat(), d=d, weather=wx, first=first,
                             passed=passed, customer=name(), price=45 + r.randrange(96), rebooked=rebooked))
            n += 1
    today = []
    for k in range(44):
        p, start = r.choice(pros), 7 + r.randrange(9)
        status = "done" if start + 1.5 <= 13.5 else "in-progress" if start <= 13.5 else "scheduled"
        late = 10 + r.randrange(35) if status != "done" and r.random() < .22 else 0
        today.append(dict(id=f"T{k+1}", pro=p["id"], customer=name(), start=start, status=status,
                          first=r.random() < .16, late_min=late,
                          service=r.choice(["Mow + edge", "Lawn mowing", "Leaf cleanup", "Hedge trimming"])))
    out.mkdir(exist_ok=True)
    (out / "pros.json").write_text(json.dumps(dict(as_of=as_of.isoformat(), pros=pros), indent=1))
    (out / "jobs.json").write_text(json.dumps(jobs))
    (out / "today.json").write_text(json.dumps(today, indent=1))
    print(f"generated {len(pros)} pros, {len(jobs)} jobs, {len(today)} jobs today for {as_of}")


if __name__ == "__main__":
    day = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.date.today()
    main(day, Path(__file__).resolve().parent.parent / "data")

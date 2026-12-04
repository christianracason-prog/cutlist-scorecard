#!/usr/bin/env python3
"""Step 4. Write coaching briefs with Claude Code (headless), one per Pro who needs coaching,
plus a short weekly summary for leadership. Uses `claude -p`, so it needs Claude Code
installed and signed in (or ANTHROPIC_API_KEY set).

Usage: briefs.py [--max 8] [--model <name>]
"""
import argparse, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from standards import STANDARDS

ROOT = Path(__file__).resolve().parent.parent


def ask(prompt, model):
    cmd = ["claude", "-p", "--output-format", "text"] + (["--model", model] if model else [])
    res = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=240)
    if res.returncode != 0 or not res.stdout.strip():
        raise RuntimeError(res.stderr.strip() or "empty response")
    return res.stdout.strip()


def context(v, card):
    w, net = v["weakest"], card["variants"]["excl"]["heat"]["Network"]
    order = sorted(range(10), key=lambda i: v["rates"][i])
    return dict(pro=v["name"], market=v["market"], score=round(v["score"]), tier="Needs coaching",
                trend_points_vs_prior_4_weeks=None if v["trend"] is None else round(v["trend"], 1),
                scored_jobs_last_4_weeks=v["n"],
                standard_to_work_on=dict(name=STANDARDS[w][0], meaning=STANDARDS[w][2], pass_rate_percent=round(v["rates"][w] * 100),
                                         network_pass_rate_percent=round(net[w] * 100),
                                         market_pass_rate_percent=round(card["variants"]["excl"]["heat"][v["market"]][w] * 100)),
                next_weakest=dict(name=STANDARDS[order[1]][0], pass_rate_percent=round(v["rates"][order[1]] * 100)))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--max", type=int, default=8); ap.add_argument("--model")
    a = ap.parse_args()
    card = json.loads((ROOT / "out/scorecard.json").read_text())
    ex = card["variants"]["excl"]
    coach = sorted([v for v in ex["pros"] if v["tier"] == "coach"], key=lambda v: v["score"])[:a.max]
    head = (ROOT / "briefs/coaching_prompt.md").read_text()
    jobs = []
    for v in coach:
        ctx = context(v, card)
        jobs.append((v["id"], ctx, head + json.dumps(ctx, indent=1)))
    def run(j):
        try: return j[0], j[1], ask(j[2], a.model), None
        except Exception as e: return j[0], j[1], None, str(e)
    with ThreadPoolExecutor(4) as ex_pool: res = list(ex_pool.map(run, jobs))
    briefs = [dict(pro=i, context=c, text=t, error=e) for i, c, t, e in res]
    (ROOT / "out/briefs").mkdir(exist_ok=True)
    for b in briefs:
        if b["text"]: (ROOT / f"out/briefs/{b['pro']}.md").write_text(b["text"] + "\n")
    tiers = [v["tier"] for v in ex["pros"]]
    lead_ctx = dict(network_score=round(ex["network_score"], 1), total_pros=len(ex["pros"]), pros_gold=tiers.count("gold"), pros_green=tiers.count("green"),
                    pros_needs_coaching=tiers.count("coach"), pros_not_enough_data=tiers.count("new"),
                    network_pass_rates_percent={STANDARDS[i][0]: round(r * 100) for i, r in enumerate(ex["heat"]["Network"])},
                    repeat_revenue_at_risk_dollars=round(ex["risk_total"]),
                    repeat_revenue_at_risk_by_market={m: round(x) for m, x in ex["risk_by_market"].items()},
                    assumed_repeat_value_per_rebooking_customer=card["params"]["repeat_value"])
    try: lead = ask((ROOT / "briefs/leadership_prompt.md").read_text() + json.dumps(lead_ctx, indent=1), a.model)
    except Exception as e: lead = None; print("leadership summary failed:", e, file=sys.stderr)
    out = dict(as_of=card["as_of"], coaching=briefs, leadership=dict(context=lead_ctx, text=lead))
    (ROOT / "out/briefs.json").write_text(json.dumps(out, indent=1))
    print(f"wrote {sum(1 for b in briefs if b['text'])} of {len(briefs)} coaching briefs, leadership summary {'ok' if lead else 'failed'}")
    if any(b["error"] for b in briefs): sys.exit(1)


if __name__ == "__main__":
    main()

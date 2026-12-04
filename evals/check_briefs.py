#!/usr/bin/env python3
"""Eval A: rule checks on every brief. Fast, no LLM. Catches wrong numbers,
invented names, gendered pronouns, missing sections and rambling."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
PRONOUNS = re.compile(r"\b(he|she|him|her|his|hers|himself|herself)\b", re.I)


def numbers_in(obj):
    return {int(round(float(x))) for x in re.findall(r"-?\d+(?:\.\d+)?", json.dumps(obj))}


def check_coaching(b, all_names):
    c, t, fails = b["context"], b["text"] or "", []
    if not t: return ["no text generated"]
    w = c["standard_to_work_on"]
    if not t.startswith(f"{c['pro']}, {c['market']}. Score {c['score']}"): fails.append("opening line is not 'Name, Market. Score N'")
    if w["name"].lower() not in t.lower(): fails.append("does not name the standard to work on")
    if f"{w['pass_rate_percent']}%" not in t: fails.append("missing the Pro's pass rate")
    if f"{w['network_pass_rate_percent']}%" not in t: fails.append("missing the network pass rate")
    if "Say this:" not in t or "Check next week:" not in t: fails.append("missing 'Say this:' or 'Check next week:'")
    if len(t.split()) > 130: fails.append(f"too long ({len(t.split())} words)")
    if PRONOUNS.search(t): fails.append("uses gendered pronouns")
    others = [n for n in all_names if n != c["pro"] and n in t]
    if others: fails.append(f"mentions other Pros: {others}")
    allowed = numbers_in(c)
    bad = [p for p in re.findall(r"(\d+)%", t) if int(p) not in allowed]
    if bad: fails.append(f"percentages not in the data: {bad}")
    if re.search(r"[#*•]|[\U0001F300-\U0001FAFF]", t): fails.append("has markdown or emoji")
    return fails


def check_leadership(l):
    t, c, fails = l["text"] or "", l["context"], []
    if not t: return ["no text generated"]
    if len(t.split()) > 150: fails.append(f"too long ({len(t.split())} words)")
    if str(c["network_score"]) not in t: fails.append("missing network score")
    if "assum" not in t.lower(): fails.append("does not say the dollar figure rests on an assumption")
    allowed = numbers_in(c)
    nums = [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*(?:\.\d+)?", t)]
    bad = [n for n in nums if round(n) not in allowed and n not in allowed and abs(n - c["repeat_revenue_at_risk_dollars"]) > 2]
    if bad: fails.append(f"numbers not in the data: {bad}")
    if re.search(r"[#*•]", t): fails.append("has markdown")
    return fails


def run():
    data = json.loads((ROOT / "out/briefs.json").read_text())
    names = [p["name"] for p in json.loads((ROOT / "data/pros.json").read_text())["pros"]]
    res = {b["pro"]: check_coaching(b, names) for b in data["coaching"]}
    res["leadership"] = check_leadership(data["leadership"])
    return res


if __name__ == "__main__":
    r = run()
    for k, v in r.items(): print(("PASS " if not v else "FAIL ") + k + ("" if not v else ": " + "; ".join(v)))
    print(f"{sum(1 for v in r.values() if not v)} of {len(r)} passed")
    raise SystemExit(1 if any(r.values()) else 0)

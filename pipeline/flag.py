#!/usr/bin/env python3
"""Step 3. Flag today's jobs likely to go wrong and suggest one action each.

Rules for now. Every flag is logged to out/at_risk.json so the outcome can be
compared with a control group later.
"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent


def main():
    card = json.loads((ROOT / "out/scorecard.json").read_text())["variants"]["excl"]["pros"]
    view = {v["id"]: v for v in card}
    flagged = []
    for t in json.loads((ROOT / "data/today.json").read_text()):
        if t["status"] == "done":
            continue
        v = view[t["pro"]]
        risk, why = (1 - (v["score"] / 100 if v["ok"] else .9)) * 4, []
        if v["tier"] == "coach": why.append("Pro is in Needs coaching")
        if t["first"]: risk += .35; why.append("first-time customer")
        if t["late_min"] >= 10: risk += .4; why.append(f"running {t['late_min']} min behind")
        if v["trend"] is not None and v["trend"] < -2: risk += .2; why.append("score slipping")
        if not v["ok"]: risk += .25; why.append("new Pro")
        if risk < .7: continue
        action = ("Re-dispatch" if t["late_min"] >= 25 else "Nudge the Pro" if t["late_min"] >= 10
                  else "Text customer" if t["first"] else "Nudge the Pro" if v["tier"] == "coach" else "Escalate to a person")
        flagged.append(dict(job=t["id"], service=t["service"], start=t["start"], pro=t["pro"], customer=t["customer"],
                            risk=round(risk, 2), reasons=why, action=action))
    flagged.sort(key=lambda x: -x["risk"])
    (ROOT / "out/at_risk.json").write_text(json.dumps(flagged[:8], indent=1))
    print(f"flagged {min(8, len(flagged))} of {len(flagged)} at-risk jobs")


if __name__ == "__main__":
    main()

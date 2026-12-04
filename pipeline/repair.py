#!/usr/bin/env python3
"""Step 5b. If a brief failed an eval, ask Claude to rewrite it once, showing the reason."""
import json
from pathlib import Path
from briefs import ask
ROOT = Path(__file__).resolve().parent.parent
rep = json.loads((ROOT / "out/eval_report.json").read_text())
data = json.loads((ROOT / "out/briefs.json").read_text())
fix = {r["item"]: "; ".join(r["rule_failures"] + ([r["judge"]["reason"]] if r["judge"] and not r["judge_pass"] else [])) for r in rep["rows"] if r["rule_failures"] or r["judge_pass"] is False}
head = (ROOT / "briefs/coaching_prompt.md").read_text()
for b in data["coaching"]:
    if b["pro"] in fix:
        b["text"] = ask(head + json.dumps(b["context"], indent=1) + f"\n\nA reviewer rejected your previous draft: {fix[b['pro']]}\nWrite the brief again and fix that. Stay within the facts.", None)
        (ROOT / f"out/briefs/{b['pro']}.md").write_text(b["text"] + "\n")
lead = data["leadership"]
if "leadership" in fix:
    from briefs import ROOT as _r
    lead["text"] = ask((ROOT / "briefs/leadership_prompt.md").read_text() + json.dumps(lead["context"], indent=1) + f"\n\nA reviewer rejected your previous draft: {fix['leadership']}\nWrite it again and fix that.", None)
(ROOT / "out/briefs.json").write_text(json.dumps(data, indent=1))
print(f"rewrote {len(fix)} item(s): {', '.join(fix) or 'none'}")

#!/usr/bin/env python3
"""Run both brief evals and write out/eval_report.json for the dashboard."""
import datetime as dt, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import check_briefs, judge
ROOT = Path(__file__).resolve().parent.parent
rules, graded = check_briefs.run(), judge.run()
rows = []
for pro, fails in rules.items():
    g = graded.get(pro)
    rows.append(dict(item=pro, rule_failures=fails, judge=g, judge_pass=None if g is None else all(g.get(k) for k in judge.KEYS)))
ok = all(not r["rule_failures"] and r["judge_pass"] in (True, None) for r in rows)
rep = dict(run_at=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), passed=ok,
           rule_pass=sum(1 for r in rows if not r["rule_failures"]), judge_pass=sum(1 for r in rows if r["judge_pass"]),
           total=len(rows), judged=len(graded), rows=rows)
(ROOT / "out/eval_report.json").write_text(json.dumps(rep, indent=1))
print(f"rule checks {rep['rule_pass']}/{rep['total']}, judge {rep['judge_pass']}/{rep['judged']} -> {'PASS' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)

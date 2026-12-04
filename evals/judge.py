#!/usr/bin/env python3
"""Eval B: a second Claude call reads each brief against its facts and grades it
with a fixed rubric (evals/judge_prompt.md). Uses `claude -p`."""
import json, re, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
KEYS = ["grounded", "specific", "respectful", "one_clear_check", "human"]


def grade(b):
    prompt = (ROOT / "evals/judge_prompt.md").read_text() + "\nCONTEXT:\n" + json.dumps(b["context"], indent=1) + "\n\nBRIEF:\n" + b["text"]
    res = subprocess.run(["claude", "-p", "--output-format", "text"], input=prompt, capture_output=True, text=True, timeout=240)
    m = re.search(r"\{.*\}", res.stdout, re.S)
    try: return json.loads(m.group(0))
    except Exception: return {k: False for k in KEYS} | {"reason": "judge reply was not valid JSON"}


def run():
    data = json.loads((ROOT / "out/briefs.json").read_text())
    todo = [b for b in data["coaching"] if b["text"]]
    with ThreadPoolExecutor(4) as pool: grades = list(pool.map(grade, todo))
    return {b["pro"]: g for b, g in zip(todo, grades)}


if __name__ == "__main__":
    r = run()
    for k, g in r.items(): print(("PASS " if all(g.get(x) for x in KEYS) else "FAIL ") + k + ": " + g.get("reason", ""))
    raise SystemExit(0 if all(all(g.get(x) for x in KEYS) for g in r.values()) else 1)

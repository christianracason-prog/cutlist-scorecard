# Cut List pipeline

Scores every Pro against the ten Cut List standards, flags at-risk jobs, writes coaching briefs with Claude Code,
and checks the briefs with evals. The data is made up (`pipeline/generate_data.py`); swap that step for the real feed.

Run it all: `bash run_all.sh 2026-12-04` (date optional). Needs Python 3, `pytest`, and Claude Code (`claude`) signed in or `ANTHROPIC_API_KEY` set.

| Step | File | Uses an LLM? |
|---|---|---|
| 1. Make data | `pipeline/generate_data.py` | no |
| 2. Score Pros, tiers, markets, rebook rate, money | `pipeline/score.py` | no |
| 3. Flag at-risk jobs today | `pipeline/flag.py` | no (rules; log is `out/at_risk.json`) |
| 4. Coaching briefs + leadership summary | `pipeline/briefs.py`, prompts in `briefs/` | yes, `claude -p` |
| 5. Evals | `evals/test_scoring.py`, `check_briefs.py`, `judge.py`, `run_evals.py` | judge only |
| 5b. Rewrite failed briefs (up to twice) | `pipeline/repair.py` | yes |

Evals: unit tests on the scoring, rule checks on every brief (numbers must come from the data, names, length, no gendered pronouns, no other Pros), and a Claude judge with a fixed rubric (`evals/judge_prompt.md`). Results land in `out/eval_report.json`.

Schedule: `.github/workflows/weekly.yml` runs Mondays at 11:00 UTC once this folder is in a repository with an `ANTHROPIC_API_KEY` secret.

Assumptions to replace: tier cutoffs (Gold 95, Green 88), 10 scored jobs minimum, $480 repeat business per rebooking customer (`pipeline/standards.py`).
Not built yet: an agent that picks the intervention for each flagged job, and control groups to test whether interventions work.

## Public facts used as reference
From LawnStarter's public home page (https://www.lawnstarter.com), read 2026-12-04, used only as background for the standards and the call window. This project is independent and is not made by or affiliated with LawnStarter.
- Done Right Guarantee: customers can report a problem within 5 days and get a re-mow or refund.
- Page says 95% of services satisfy the customer, and only about 1 in 30 Pros pass vetting. Pros must keep minimum ratings.
- Customers pay per job, with no contracts.

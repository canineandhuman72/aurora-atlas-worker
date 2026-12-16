# Task T001: calibration run on Deep Ideation

- Paper: arXiv 2511.02238, **version 1** (pin v1 even if a later version exists; record what the abstract
  page lists).
- Run folder: `runs/T001_2511.02238v1`
- Tier: FULL (every stage S0 to S8).
- Branch: `run/T001-2511.02238v1`. Commit message: `T001 2511.02238v1: G8 PASS`.
- Drive folder for the zip: `Atlas Worker Runs` (id `1Pt970qjVU2XyrTT-x1dQZcqDHKCYc-dM`) (skip this step if no Google Drive connector is available,
  and say so in your final message).
- Required claim kinds in `claims.tsv`: method, setting, data, baseline, result, eval_protocol, human_eval,
  limitation, release, ethics. Use `NONE-FOUND` rows where the paper has nothing for a kind.
- Repo and release pages (S7): fetch every code, data, model or project link the paper or its abstract page
  gives, plus that repository's issues page and commits page.
- Installs allowed: `pip install "pymupdf==1.26.*" "pdfminer.six==20250506"`.

This is a calibration run: Leo already audited this paper by hand and will score your output against that
audit. Work exactly as you would on a new paper. Do not look for or use anyone else's notes on this paper.

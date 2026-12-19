# Run queue (Leo; kit v1.2, 2026-12-19)

Before anything else in a session: `git fetch origin main && git merge origin/main`, then read CLAUDE.md
again in full (sections 1.4, 6 and 8 changed in kit v1.2; section 3 changed in kit v1.3: the number log now
also covers any appendix after References, declared in logs/scope.tsv). Kit v1.3 applies to every run whose
G3 has not yet passed. Runs whose G3 already passed keep their earlier scope: do not rerun G3 on them.

## Order of work

1. **Finish T008** (it is mid-run: G0 to G4 and G3 passed; continue at S5).
2. **RESUME** these runs, which stopped at S7 under kit v1.1 because repository pages were refused or
   off the allowlist. That was a kit defect, not your error, and your BLOCKED reports were exactly right.
   For each one: reopen its run folder, write `logs/repo_facts.tsv` under the new section 6 rules
   (`fetch_refused` rows for every non-200 page fetch already in provenance.tsv; `link_off_allowlist` rows
   for off-allowlist links; normal fact rows for any status-200 page), run G7 (attempts count from zero
   under kit v1.2), then S8 / G8, then the Drive upload step, then append a DONE line.
   Do not refetch the refused pages and do not try any other route to them.
   - [ ] T001  runs/T001_2511.02238v1
   - [ ] T002  runs/T002_2511.04921v1
   - [ ] T004  runs/T004_2506.11763v1
   - [ ] T006  runs/T006_2607.22693v2
   - [ ] T007  runs/T007_2602.15871v1
3. **New runs**, top to bottom, every stage:
   - [ ] T009  tasks/T009_2510.26887.md
   - [ ] T010  tasks/T010_2411.02429.md
   - [ ] T011  tasks/T011_2504.14191.md
   - [ ] T012  tasks/T012_2412.17596.md
   - [ ] T013  tasks/T013_2510.21603.md
   - [ ] T014  tasks/T014_2406.06769.md
   - [ ] T015  tasks/T015_2610.10468.md
   - [ ] T016  tasks/T016_2510.23045.md

Done already (do not redo): T003, T005.

Do not tick boxes in this file (tasks/ is read-only for you). Record progress only in `runs/QUEUE_LOG.md`,
as section 8 of CLAUDE.md says.

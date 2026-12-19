# T001 2511.02238v1: G4 block resolved

- BLOCKED.md (first G4 FAIL, attempt 1, 28 problem lines) was caused by the LOOSE number pattern in scripts/gates.py: its trailing lookahead made the glued Improvement row of Table 1 read as 7.37, 5.75, ... without the percent sign.
- origin/main commit 6ec25b6 removes that lookahead. The session branch merged origin/main (merge commit a3c3dc3), as tasks/QUEUE.md asks before a run.
- tables/T1.tsv is the attempt-1 table exactly as printed (committed in 1932aef) and was not edited again.
- The attempt-2 workaround (percent signs removed from 14 cells) is superseded and not used. Its table copy is gates/superseded_workaround_G4/T1.tsv and its report is gates/G4_20261215T223641Z.txt.
- Attempt-1 report: gates/G4_20261215T220546Z.txt. Attempt-1 table copy: gates/attempt1_G4/T1.tsv.
- Re-run on the unchanged tables with the fixed pattern: gates/G4_20261216T044333Z.txt (GATE G4 PASS).
- The four FINDING lines in that report are avg-rule findings for Leo (IMPOSSIBLE), not failures.
- BLOCKED.md stays as history. This note supersedes it.

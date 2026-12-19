# BLOCKED at gate G4 (stage S3): T001 2511.02238v1

Status: stopped at gate G4, attempt 1 of 3. Gates G0, G1 and G2 printed PASS. Stages S4 to S8 were not started, because CLAUDE.md section 2 forbids starting stage N+1 before gate N prints PASS. Gates G3, G5, G6, G7 and G8 were not run.

## The gate report

- File: `gates/G4_20261215T220546Z.txt`
- Verdict line: `GATE G4 FAIL 28`
- Problem lines (all 28, verbatim from the report):

```
T1.tsv: Improvement↑ cell 7.37% not in E1 lines 471-615
T1.tsv: Improvement↑ cell 7.37% not in E2 lines 425-495
T1.tsv: Improvement↑ cell 5.75% not in E1 lines 471-615
T1.tsv: Improvement↑ cell 5.75% not in E2 lines 425-495
T1.tsv: Improvement↑ cell 10.92% not in E1 lines 471-615
T1.tsv: Improvement↑ cell 10.92% not in E2 lines 425-495
T1.tsv: Improvement↑ cell 4.52% not in E1 lines 471-615
T1.tsv: Improvement↑ cell 4.52% not in E2 lines 425-495
T1.tsv: Improvement↑ cell 6.23% not in E1 lines 471-615
T1.tsv: Improvement↑ cell 6.23% not in E2 lines 425-495
T1.tsv: Improvement↑ cell 9.48% not in E1 lines 471-615
T1.tsv: Improvement↑ cell 9.48% not in E2 lines 425-495
T1.tsv: Improvement↑ cell 9.48% not in E1 lines 471-615
T1.tsv: Improvement↑ cell 9.48% not in E2 lines 425-495
T1.tsv: Improvement↑ cell 6.58% not in E1 lines 471-615
T1.tsv: Improvement↑ cell 6.58% not in E2 lines 425-495
T1.tsv: Improvement↑ cell 13.91% not in E1 lines 471-615
T1.tsv: Improvement↑ cell 13.91% not in E2 lines 425-495
T1.tsv: Improvement↑ cell 7.80% not in E1 lines 471-615
T1.tsv: Improvement↑ cell 7.80% not in E2 lines 425-495
T1.tsv: Improvement↑ cell 9.24% not in E1 lines 471-615
T1.tsv: Improvement↑ cell 9.24% not in E2 lines 425-495
T1.tsv: Improvement↑ cell 9.48% not in E1 lines 471-615
T1.tsv: Improvement↑ cell 9.48% not in E2 lines 425-495
T1.tsv: Improvement↑ cell 8.67% not in E1 lines 471-615
T1.tsv: Improvement↑ cell 8.67% not in E2 lines 425-495
T1.tsv: Improvement↑ cell 8.68% not in E1 lines 471-615
T1.tsv: Improvement↑ cell 8.68% not in E2 lines 425-495
```

## Why this is a defect in the gate, not in the transcription

1. Every failing cell is in the Improvement↑ row of Table 1. In `text/E1.txt` line 615, and in `text/E2.txt` line 454, that row is one unbroken string: `Improvement↑7.37%5.75%10.92%4.52%6.23%9.48%9.48%6.58%13.91%7.80%9.24%9.48%8.67%8.68%10.25%`. The printed `%` signs are present in both extractions.
2. The number pattern in `scripts/gates.py` (`LOOSE = (?<![\d.,])\d[\d,]*(?:\.\d+)?%?(?!\d)`) does not keep a `%` that is directly followed by a digit: `%?` gives way and the number is read as `7.37`. Run with the gate's own `tokens_in()` on E1 line 615, it returns `4.52, 5.75, 6.23, 6.58, 7.37, 7.80, 8.67, 8.68, 9.24, 9.48, 10.92, 13.91, 10.25%`. The string `7.37%` is never found. Only `10.25%`, which ends the line, keeps its `%`.
3. The transcription is not the cause. For each table, the printed numbers in its E1 window, read in order, equal the transcribed numbers: T1 135 of 135, T2 120 of 120, T3 45 of 45. This was a pre-check made with the gate's own helper functions; it was not a gate attempt. T2 and T3 pass the cell check in both windows.

## What I did, and what I did not do

- Wrote T1, T2 and T3 exactly as printed, percent signs included.
- Did not drop the percent signs to get a pass, because the cells must be exactly as printed.
- Did not change `scripts/`, `tasks/`, `CLAUDE.md`, `text/`, `raw/`, the table windows, or any other gate.
- Did not use attempts 2 and 3. The same tables give the same result, and every change that would pass either drops printed characters or edits the gate.

## What would unblock the run (a decision for Shawn or Leo)

1. Fix the number pattern in `scripts/gates.py` so that a `%` followed by a digit still ends a number (for example, split the string at `%` before tokenising). The worker then reruns G4 on the unchanged tables. Whether the attempt count restarts is Leo's call.
2. Or approve a documented exception for these 14 cells, with the percent sign recorded outside the cell. This changes what the cell says, so it needs an explicit yes from Shawn or Leo, not a worker choice.

Rerunning G4 on the current files cannot pass.

## Checkable facts for Leo (from the transcription; these are not gate results)

- G4 average findings, reported as FINDING lines and not as failures:
  - T1 Accepted Papers, CV Avg. printed 3.78; mean of its Nov. and Fea. is 3.795.
  - T1 Scimon, NLP Avg. printed 3.24; mean of Nov./Fea. is 3.48.
  - T1 Scimon, CV Avg. printed 3.76; mean of Nov./Fea. is 2.76.
  - T2 MOOSE-Chem, General AI Avg. printed 3.39; mean of Nov./Fea. is 3.415.
- Improvement row, worker arithmetic (not a gate result). The printed Nov. and Fea. values (10 of 10) equal Deep Ideation divided by the best non-Accepted baseline in that column, minus 1, rounded to 2 decimals. The five Avg. values do not match that definition using the printed numbers. The NLP Avg. (9.48%) and CV Avg. (13.91%) match exactly if Scimon's printed Avg. cells (3.24 and 3.76) are replaced by their Nov./Fea. means (3.48 and 2.76). E1 does not state the paper's definition of "improvement", so this is an inference.
- Abstract (E1 line 37) gives "10.67%"; the introduction (E1 line 95) and the Table 1 Overall Avg. (E1 line 615) give "10.25%".

## Not covered by this run

- The appendix (E1 lines 961 to 1635, after the References heading) is outside the gated body, and it was not read in this session. No numbers or claims were logged from it.
- Not produced, because they come after G4: `logs/numbers.tsv`, `logs/numbers_skipped.tsv`, `logs/claims.tsv`, `logs/repo_facts.tsv`, `logs/negative_checks.tsv`, `MANIFEST.tsv`, and `runs/T001_2511.02238v1.zip`. The Google Drive upload was not attempted, because no zip exists.

## Candidate fix, tested in scratch space and not applied

- Proposed change to `scripts/gates.py`: in `LOOSE`, remove the trailing `(?!\d)`, so the pattern becomes `(?<![\d.,])\d[\d,]*(?:\.\d+)?%?`.
- Test: a copy of the pattern was run against the same text; `scripts/gates.py` was not changed. On E1 body lines 1 to 960 only line 615 changes its token set. There, the 12 distinct values that were read without their `%` (4.52 to 13.91, as listed above) now carry it. Rerunning the G4 presence logic with the copy gives 0 failures in place of 28, in both the E1 and the E2 windows.
- Not tested: G3, G5, G7 and G8, which were not run. Applying the change is Leo's decision.

---

## S7 block: repo and release pages not fetched (G7 and G8 not run)

- Stages S0 to S6 passed and are committed: G0, G1, G2, G4 (rerun on unchanged tables after the upstream fix), G3, G5, G6.
- Links the paper or its abstract page gives: one code link, `https://github.com/kyZhao-1/Deep-Ideation` (abstract, E1 lines 41-42; also in the arXiv HTML). No data or model URL appears in the paper. Other links on the abstract page and the arXiv HTML (Hugging Face docs, DagsHub, Replicate, arXiv tool links) are arXiv page tools, not this paper's resources, so they were not fetched. The three arXiv URLs in the references are at E1 lines 1000 and up, outside the body.
- Tried: `scripts/fetch_arxiv.py page` for the repository, its issues page and its commits page. GitHub answered HTTP 403 for all three with the message that GitHub access to this repository is not enabled for this session. The rows are the last three rows of provenance.tsv. The 403 bodies are kept as raw/repo.html, raw/issues.html and raw/commits.html, as evidence.
- Tried: `add_repo` for kyZhao-1/Deep-Ideation with read access, the attach step that GitHub's message names. The permission check denied the call. Per the tool's rule, the same repository was not retried, and no other route to it was used.
- Not done: logs/repo_facts.tsv (no fact can be written without a saved repository page), G7, G8, MANIFEST.tsv, the zip, and the Drive upload.
- What unblocks it: GitHub read access to kyZhao-1/Deep-Ideation for this session (attach it, or allow the call). Then rerun the three page fetches under new short names (fetch_arxiv.py never overwrites an existing file, and the 403 files must stay), write logs/repo_facts.tsv from the new pages, run G7 and G8, and finish the run.

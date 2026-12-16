# BLOCKED: T007 2602.15871v1 at S7 (repository and project facts)

Stopped at: **S7**. Gates passed: G0, G1, G2, G3, G4, G5, G6. Gate not run: **G7**, so **G8 was not run**.
Result: the run is not done. There is no `logs/repo_facts.tsv`, no `MANIFEST.tsv`, no `runs/T007_2602.15871v1.zip`,
no Google Drive upload, and no DONE line in `runs/QUEUE_LOG.md`.

## What S7 requires

CLAUDE.md §6 and the task card: fetch every code, data, model or project link that the paper or its arXiv
abstract page gives, plus the issues and commits pages of each code repository. Then write
`logs/repo_facts.tsv` and pass G7.

## The links the paper gives, and what happened to each

| Link | Where it appears | Result |
|---|---|---|
| https://zabbonat.github.io/References-Validation/ (the tool's project page, given as its availability URL) | `text/E1.txt` L41 (footnote 1, "Available at"), L441–442 (Availability: "The tool is released under the MIT License and is available at: …"); `raw/paper.html` L197 and L680 | **Not fetched.** `fetch_arxiv.py page` refused it before any request: `REFUSED: host not allowed: https://zabbonat.github.io/References-Validation/` (exit 1). The host is GitHub Pages (`github.io`), not `github.com`. The script's allowlist is `arxiv.org`, `export.arxiv.org`, `github.com`, `huggingface.co`, `openreview.net` (`scripts/fetch_arxiv.py` line 18). |

No `github.com` repository URL is given by the paper or by its arXiv abstract page. The source-code repository,
if one exists, is not named in any saved page, so there is no repository whose repository, issues or commits pages
can be fetched from a link the paper gives.

## Links checked and set aside, with reasons

- `raw/abs.html` and `raw/abs_latest.html` (arXiv abstract page): no paper-specific code, model, dataset or space
  link. Their only Hugging Face links are the arXiv page's labels "What is Huggingface?" (abs.html line 408) and
  "What is Spaces?" (line 470). The Submission history lists `[v1]` only (abs.html line 157), which matches the
  card's v1 pin.
- `raw/paper.html` lines 939, 945 and 947: `github.com/arXiv/html_feedback/issues`,
  `github.com/brucemiller/LaTeXML/wiki/Porting-LaTeX-packages-for-LaTeXML` and `github.com/brucemiller/LaTeXML/issues`.
  These are the arXiv HTML renderer's feedback text, not this paper's resources. They were not fetched.

## What was tried

1. `python3 scripts/fetch_arxiv.py page https://zabbonat.github.io/References-Validation/ runs/T007_2602.15871v1 project`
   Refused by the host allowlist before any request. No file was written to `raw/`, and `provenance.tsv` still
   holds its four fetch rows (abs, abs_latest, pdf, html).

## Not done, on purpose

- No guessing of a `github.com` repository URL for the project. The paper and abstract page do not give one, and
  CLAUDE.md §6 limits fetches to links they give.
- No `curl`, `wget`, `git clone`, `gh api` or other download route (CLAUDE.md §1.4).
- No `add_repo` call, because the paper names no repository to attach.
- No edit to `scripts/fetch_arxiv.py` (CLAUDE.md §1.1).

## The conflict (CLAUDE.md §1.10)

The card and CLAUDE.md §6 require fetching the project page. CLAUDE.md §1.4 and `scripts/fetch_arxiv.py` allow only
`arxiv.org`, `export.arxiv.org`, `github.com`, `huggingface.co` and `openreview.net`. GitHub Pages (`*.github.io`)
is none of these, so for this paper the two rules cannot both be met. I did not resolve it by fetching outside the
script, and I did not write a `no_links` row: the paper does give a project link, so that row would be false.

## What would unblock it

- Either add the project host (`zabbonat.github.io`, or `github.io` generally) to the fetch allowlist, which is a
  `scripts/` change outside this worker's permissions, or confirm that a project page on a host outside the
  allowlist is out of scope for S7. S7 then resumes at the fetch step under a new short name.
- If the project page links a `github.com` repository, that repository's repository, issues and commits pages can
  be fetched through the script. Earlier runs (T001, T002, T004, T006) got HTTP 403 for GitHub repository pages in
  this session, so that path may fail the same way.
- Decision needed: whether the run counts as done without repository facts.

## Notes for Leo from S0–S6

These are checkable facts about the artifacts. They are not judgments of the paper.

- The arXiv abstract page lists `[v1]` only (abs.html line 157). The run is pinned to v1 as the card says.
- Table 1 (E1 L316–400) is symbol-only: 34 check marks and 31 en dashes, no numeric cells. G4 therefore checks
  0 numeric cells in it. `tables/T1.tsv` was built from E1 and checked against the E2 window (lines 468–556) by
  symbol order.
- Numbers: 25 logged and 59 skipped, covering 84 qualifying occurrences in E1 lines 1–442 outside the Table 1
  window. Two arXiv stamp tokens (`27` and `2026`, E1 L43) are logged as `ID`, because pdfminer splits the rotated
  stamp into single characters and no E2 line holds them intact. The `80%` flowchart label (E1 L231) is logged as
  `SECTION` with a note: the E1 lines around it hold fewer than 5 words, and no reason code fits exactly.
- Claims: 67 quoted and 6 NONE-FOUND rows. G5 reported `numbered section headings found 0`. E1 prints section
  numbers on their own lines (for example `3` at L117 before "System Architecture" at L118), which the gate's
  one-line heading regex does not match, so that gate check is vacuous on this extraction. Section coverage was
  checked by `build_claims_T007.py` against the E1 headings, and every section has at least one quoted claim.
- The footnote at E1 L295–297 states that threshold and penalty values were "empirically calibrated". It gives no
  data or procedure (claim C041). E1 L139–140 states "higher recall than any single-source approach while
  maintaining precision", and E1 L21, L76 and L291 state "within seconds". E1 contains no measured result for
  either (claims C024 and C003).
- G6 (negative checks): `ethics_irb_consent` matches only a reference-list line (E1 L486). `limitations` matches
  once, at L134, in a motivation sentence about single-database validation.
- G4 history, disclosed: commit `5d6a8a2` printed `GATE G4 PASS` while no table file existed. That pass was vacuous,
  because the gate passes when no tables are declared. The real G4 pass is `ff8a99b`, and its commit message states
  the correction.

## Gate record

| Gate | Result | Commit |
|---|---|---|
| G0 | PASS | e222bf0 |
| G1 | PASS | aa618d4 |
| G2 | PASS | 3b25b23 |
| G3 | PASS | 68b93f3 |
| G4 | PASS (real pass; the earlier 5d6a8a2 pass was vacuous) | ff8a99b |
| G5 | PASS (67 quoted, 6 NONE-FOUND; heading check vacuous, see notes) | 2db761c |
| G6 | PASS | 20709b4 |
| G7 | not run (blocked at S7) | — |
| G8 | not run | — |

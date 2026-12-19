# BLOCKED: T006 2607.22693v2 at S7 (repository and code facts)

Stopped at: **S7**. Gates passed: G0, G1, G2, G3, G4, G5, G6. Gate not run: **G7**, so **G8 was not run**.
Result: the run is not done. There is no `logs/repo_facts.tsv`, no `MANIFEST.tsv`, no zip, no Google Drive upload, and no DONE line.

## What S7 requires

CLAUDE.md §6 and the task card: fetch every code, data, model or project link that the paper or its arXiv abstract page gives, plus the issues and commits pages of each code repository, then write `logs/repo_facts.tsv` and pass G7.

## The links the paper gives, and what happened to each

| Link | Where it appears | Result |
|---|---|---|
| https://doi.org/10.5281/zenodo.21457492 (the manually verified dataset, Badalova & Mayr 2026) | `text/E1.txt` L480–481 (Data Availability) and L502 (reference) | **Not fetched.** `fetch_arxiv.py` refused it before any request: `REFUSED: host not allowed`. doi.org and zenodo.org are not on the script's allowlist. |
| https://github.com/gianlucasb/hallucinator (Hallucinator, Bianchini 2026) | E1 L503–504 | **Not fetched.** Repository, issues and commits pages all returned HTTP 403 with the body "GitHub access to this repository is not enabled for this session" (`raw/hallucinator_repo.html`, `raw/hallucinator_issues.html`, `raw/hallucinator_commits.html`). `add_repo` for this repository was **denied by the auto-mode permission classifier** (`[Unauthorized Access]`). |
| https://github.com/davidjurgens/hallucinated-reference-finder (HalRef, Jurgens 2026) | E1 L525–526 | **Not fetched.** Same 403 on repository, issues and commits (`raw/halref_repo.html`, `raw/halref_issues.html`, `raw/halref_commits.html`). `add_repo` **denied by the same classifier**. |
| https://github.com/markrussinovich/refchecker (RefChecker, Russinovich 2026) | E1 L535–536 | **Not fetched.** Same 403 on repository, issues and commits (`raw/refchecker_repo.html`, `raw/refchecker_issues.html`, `raw/refchecker_commits.html`), and again on a retry under new names (`raw/refchecker_repo_2.html`, `raw/refchecker_issues_2.html`, `raw/refchecker_commits_2.html`). `add_repo` returned `status: read_available` with nothing attached, plus a clone command. **The clone was not run**: CLAUDE.md §1.4 says never clone a repository. |

Links checked and set aside, with reasons:
- `raw/abs.html` (arXiv abstract page): no paper-specific code, model or data link. Its Hugging Face, Replicate, DagsHub and CatalyzeX mentions are arXiv page labels.
- `raw/paper.html`: two GitHub links (`arXiv/html_feedback/issues`, `brucemiller/LaTeXML`) are arXiv/LaTeXML page boilerplate, not paper resources.
- Other external links (pangram.com, gptzero.me, nature.com, springer, orcid) are cited sources or people's profiles, not code, data, model or project pages. They were not fetched.

## What was tried

1. `fetch_arxiv.py page` for the three repositories' repository, issues and commits pages: 9 attempts, all 403 (the rows are in `provenance.tsv`).
2. `fetch_arxiv.py page` for the Zenodo DOI: refused by the host allowlist before any request.
3. `add_repo` (read) for the three repositories: two denied by the classifier; one returned `read_available` with no repository attached.
4. A retry of the refchecker pages through `fetch_arxiv.py` under new names, because `add_repo` reported read access: 3 attempts, all 403.

Not done, on purpose:
- No `git clone` (CLAUDE.md §1.4), including the clone command in the `add_repo` output.
- No `gh api`, `curl` or other download route (CLAUDE.md §1.4 limits downloads to `fetch_arxiv.py`).
- No repeat of the two denied `add_repo` calls, and no other route to attach those repositories.

## What would unblock it

- Either allow `add_repo` (read) for `gianlucasb/hallucinator` and `davidjurgens/hallucinated-reference-finder`, or confirm that the refchecker pages should be reachable through the fetch script. Then S7 resumes at the fetch step with new short names (existing files are never overwritten), and G7 and G8 follow.
- For the Zenodo dataset: allow zenodo.org and doi.org in the fetch allowlist (a `scripts/` change I cannot make), or accept that the dataset's licence, size and file list are recorded as not retrieved.
- If repository facts cannot be retrieved at all, the card needs a decision on whether the run counts as done without them.

## Notes for Leo from S0–S6

- The arXiv abstract page lists **v1, v2 and v3**. The run is pinned to v2 as the card says.
- Table 3 in E1 has a stray "3" after its Total row (E1 L406; E2 L430). It is absent from the HTML table. Both lines are excluded from the table window, and `tables/T3.tsv` records this in a `#note`.
- The E2 text (pdfminer) reorders the cell text of Tables 1 and 2. The table transcriptions were checked cell by cell against the HTML tables in `raw/paper.html`, not against E2 alone.
- G4 checks only cells that are purely numeric. Numbers inside sentence cells (Tables 1 and 2) are checked only by the builder, against E1, E2 and the HTML.
- G3 has no reason code for grant numbers. The grant numbers (101086321 at E1 L493; MA 3964/15-3 at L497) are logged as skipped under reason `ID`, and the note says so.
- G5 reported `numbered section headings found 0`: in this E1 extraction the section numbers sit on their own lines, so the gate's heading regex matches nothing. Section coverage was checked by the builder instead (every section has at least one claim starting inside it). This is the same gate gap as T005.
- G5 ran twice. The first passing version had NONE-FOUND notes that listed the line before some search hits. The file was regenerated with corrected notes and G5 passed again on the committed file. Both reports are kept in `gates/`.

## Gate record

| Gate | Result | Commit |
|---|---|---|
| G0 | PASS | 73fd8da |
| G1 | PASS | 8f27443 |
| G2 | PASS | 6a2862b |
| G3 | PASS | d232f44 |
| G4 | PASS | 2bf27e7 |
| G5 | PASS | 40203ea |
| G6 | PASS | 83006531 |
| G7 | not run (blocked at S7) | — |
| G8 | not run | — |

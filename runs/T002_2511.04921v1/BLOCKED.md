# BLOCKED at S7 (repo and release pages)

Run: runs/T002_2511.04921v1 (arXiv 2511.04921 v1, AgentExpt)
Stages passed: S0 (G0), S1 (G1), S2 (G2), S3 (G4, tables), S4 (G3, number log), S5 (G5, claims), S6 (G6, negative checks).
Stopped at: S7 (repo and release pages). G7, G8, MANIFEST.tsv, the run zip and the Drive upload were not produced.

## What the paper gives that S7 must fetch

- The paper's own text has no code, data or model link for AgentExpt. The arXiv abstract pages (raw/abs.html,
  raw/abs_latest.html) list no code link. The arXiv HTML (raw/paper.html) has no project page.
- The reference list names one code repository: https://github.com/kermitt2/datastet (DataStet, reference [37],
  which the method section uses for dataset identification: "we used the DataStet [37] model").
- The reference list also links platform homepages (huggingface.co, kaggle.com, paperswithcode.com, openreview.net)
  and arXiv tool pages. Those are not fetched here; see "Decision for Leo" below.

## What was tried (exact results)

1. `python3 scripts/fetch_arxiv.py page https://github.com/kermitt2/datastet runs/T002_2511.04921v1 datastet`
   -> HTTP 403, 736 bytes, saved as raw/datastet.html. Body: "GitHub access to this repository is not enabled for
   this session. If this session has an add_repo tool ... use it to request access to the repository you need,
   then retry."
2. The same command for https://github.com/kermitt2/datastet/issues (short name datastet_issues) -> HTTP 403,
   raw/datastet_issues.html.
3. The same command for https://github.com/kermitt2/datastet/commits (short name datastet_commits) -> HTTP 403,
   raw/datastet_commits.html.
4. `mcp__claude-code-remote__add_repo` with owner kermitt2, repo datastet, access read -> denied by the auto-mode
   permission check ("[Unauthorized Access]"). The denial is the session's answer; this repository was not retried
   and no other route to it was used.

The three 403 rows are recorded in provenance.tsv (status 403). The 403 files are kept as history.

## Why this blocks the run

CLAUDE.md section 6 and the T002 card require the code repository's facts (licence, stars, forks, commit count, last
commit date, releases, open issues with titles and dates, code/data/weights present), each tied to a saved page.
Without read access to kermitt2/datastet, none of those facts can be saved from a page, so logs/repo_facts.tsv cannot
honestly be written. Writing a repo-facts file that omits the repository would make G7 and G8 pass on an incomplete
S7 and would be a silent skip (CLAUDE.md section 0.5).

## Decision for Leo

1. Whether the DataStet reference counts as "a code link the paper gives". This note treats it as yes, because the
   method section names it as a tool the authors used.
2. Whether reference-list platform homepages (Hugging Face, Kaggle, Papers with Code, OpenReview) count as data or
   model links. This note did not fetch them. If they count, they need separate fetches, and the same GitHub-style
   access question does not arise for them (they are on the allowed host list only where github.com, huggingface.co
   and openreview.net are listed; kaggle.com and paperswithcode.com are not on the fetch_arxiv.py allow list).

## Unblock

Grant read access to kermitt2/datastet for this session (for example, the user attaches it with add_repo). Then
rerun the three fetch commands above under new short names (fetch_arxiv.py never overwrites), write
logs/repo_facts.tsv from the new raw pages, and continue at G7, G8, the zip, commit and push, and the DONE line.

## Other notes

- E1 body: lines 1-1083 (G2). The References heading is line 1084; E1 has no appendix after the references.
- Two G3 attempts are kept in gates/: the first FAIL (2 quote-length problems on the Table 2 caption tail, line 866)
  and the PASS after the Table 2 window was changed to start at line 866 (see the #note in tables/T2.tsv).
- Two G4 reports are kept in gates/: the first PASS (window 867-959) and the PASS after the window change.

# BLOCKED at G7 (stage S7): T004 2506.11763v1

Status: stopped at S7 (repo and release pages). Gates G0, G1, G2, G3, G4, G5 and G6 printed PASS and are committed. G7, G8, MANIFEST.tsv, the run zip, the Google Drive upload and the DONE line were not produced.

Passed gate reports (in gates/): G0_20261216T054032Z.txt, G1_20261216T054100Z.txt, G2_20261216T054111Z.txt, G4_20261216T054452Z.txt, G3_20261216T054934Z.txt, G5_20261216T060114Z.txt (106 claims, 106 quoted, floor 14, all gate rules satisfied), G6_20261216T060131Z.txt.

## Code, data and project links the paper or its abstract page gives

- Paper text, E1 lines 17-18: "We have open-sourced DeepResearch Bench and key components of these frameworks at https://github.com/Ayanami0730/deep_research_bench".
- The same URL appears in raw/abs.html, raw/abs_latest.html and raw/paper.html. No data, model or weights URL appears in the paper body or on the abstract page.
- raw/abs.html lines 412 and 474 show "Hugging Face" and "Hugging Face Spaces" labels with "What is Huggingface?" and "What is Spaces?" links. These are arXiv page labels, not resources of this paper, so they were not fetched.
- E1 lines 377-378 say the generated articles and scores are on "the leaderboard hosted on Hugging Face Spaces", but the paper gives no URL for it, so there is nothing to fetch.
- raw/paper.html links to github.com/brucemiller/LaTeXML and github.com/arXiv/html_feedback. These are arXiv rendering-tool pages, not this paper's resources, so they were not fetched.

## What was tried (exact results)

1. `python3 scripts/fetch_arxiv.py page https://github.com/Ayanami0730/deep_research_bench runs/T004_2506.11763v1 repo` gave HTTP 403, 736 bytes, saved as raw/repo.html.
2. The same command for `https://github.com/Ayanami0730/deep_research_bench/issues` (short name repo_issues) gave HTTP 403, saved as raw/repo_issues.html.
3. The same command for `https://github.com/Ayanami0730/deep_research_bench/commits` (short name repo_commits) gave HTTP 403, saved as raw/repo_commits.html.
   All three bodies are identical (sha256 bed0a592eb3a63e0454e66e8f0ae81a568cca800a893f61cc8161c26dd9e6219). They read: "GitHub access to this repository is not enabled for this session. If this session has an add_repo tool ... use it to request access to the repository you need, then retry."
4. `mcp__claude-code-remote__add_repo` with owner Ayanami0730, repo deep_research_bench, access read, the attach step the 403 body names: denied by the auto-mode permission check ("[Unauthorized Access]"). Not retried in this session. No other route was used: no clone, no `gh api`, no other host, and no repeat fetch. /root/.ccr/README.md says not to retry a policy denial (403/407).

The three 403 rows are in provenance.tsv (status 403). The 403 files are kept as history (CLAUDE.md section 1.6).

## Why this blocks the run

CLAUDE.md section 6 and the T004 card require each repository fact (licence, stars, forks, commit count, last commit date, releases, open issues with titles and dates, code, data or weights present) to be tied to a saved page. None of those pages was saved, so logs/repo_facts.tsv cannot honestly be written. A repo-facts file that left the repository out would let G7 and G8 pass on an incomplete S7, which would be a silent skip (CLAUDE.md section 0.5).

## Unblock

Read access to Ayanami0730/deep_research_bench for this session (attach it with add_repo, or allow the call). Then rerun the three page fetches under new short names (fetch_arxiv.py does not overwrite existing files, and the 403 files stay), write logs/repo_facts.tsv from the new pages, run G7 and G8, build the zip, upload it to Drive folder 1Pt970qjVU2XyrTT-x1dQZcqDHKCYc-dM, and append the DONE line.

## Note for Leo

- The arXiv HTML's GitHub links to LaTeXML and arXiv html_feedback are rendering-tool pages. This note does not count them as the paper's links.
- The paper's only code or project link is the Ayanami0730 repository above. The body has no Limitations section heading. The limitation rows in claims.tsv are the authors' own statements at E1 lines 200-202, 358 and 366-367.
- A keyword scan of E1 body lines 1-581 found no ethics-approval, IRB, informed-consent or compensation statement. The only ethics row is the privacy-anonymisation statement at E1 lines 73-74.

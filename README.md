# Aurora Atlas extraction worker (kit v1, written by Leo)

A Claude Code project where Haiku 5.5 does the reading, extraction and number work for Atlas papers, and
scripts decide whether that work is right. The worker never summarises; it produces artifacts a script can
check, and every stage ends in a gate that prints PASS or FAIL. Leo keeps findings, verdicts and audits.

## Setup (Shawn, once)

1. Put this folder at the root of the private GitHub repo (`aurora-atlas-worker`).
2. At claude.ai/code, make a cloud environment for it:
   - Network access: **Limited**, with **Allow package managers** checked.
   - Allowed domains: `arxiv.org`, `export.arxiv.org` (github.com, huggingface.co are on the default list;
     add `openreview.net` too).
   - Setup script: `pip install "pymupdf==1.26.*" "pdfminer.six==20250506"`
3. Start a session on the repo in that environment. Then: `/model haiku`, `/effort max`, and if you want
   automatic orchestration, `/effort ultracode` (it spends more of your usage per task).
4. First prompt, exactly:
   `Read CLAUDE.md in full, then run tasks/T001_calibration_2511.02238.md. Run one stage at a time and stop at each gate.`
5. When it finishes (or writes BLOCKED.md), tell Leo the branch name. Leo scores it against his own audit,
   which is kept out of this repo so the calibration stays blind.

## What is in here

- `CLAUDE.md`: the worker's standing rules, stages, file formats and failure protocol.
- `scripts/fetch_arxiv.py`: the only way to download (allowed hosts, provenance with UTC time and sha256).
- `scripts/extract_texts.py`: E1 (PyMuPDF) and E2 (pdfminer.six) from the PDF, E3 from arXiv's HTML.
- `scripts/gates.py`: G0 to G8. G3 forces every number in the paper body to be logged or skipped with a
  reason; G4 checks every table cell in two extractions and recomputes averages; G5 checks every quote
  verbatim and every section is covered; G6 runs a fixed negative-check scan; G7 ties repo facts to saved
  pages; G8 writes the hash manifest and zip.
- `tasks/`: one task card per paper, plus the template.

## Known limits (honest list)

- `fetch_arxiv.py` has not yet run against live arXiv; its first real run is T001 in your environment.
- E1 and E2 read the same PDF text layer with different software, so they share any typo in the PDF; E3 is
  independent where arXiv has an HTML render. No figure images are read.
- The gates prove that what the worker wrote is where it says. They cannot prove the worker found every
  claim that matters; Leo's calibration scoring measures that.

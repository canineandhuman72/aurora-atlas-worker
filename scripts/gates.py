"""Gate scripts for the Atlas extraction worker. Standard library only.

  python3 scripts/gates.py init runs/<RUN> <TASK_FILE>
  python3 scripts/gates.py g1|g2|g3|g4|g5|g6|g7|g8 runs/<RUN>

Each gate writes its full report to runs/<RUN>/gates/<GATE>_<UTC>.txt and prints the report, ending with
"GATE <G> PASS" or "GATE <G> FAIL <n>". Line numbers are 1-based lines of text/E*.txt.
"""
import datetime
import glob
import hashlib
import os
import re
import sys
import unicodedata
import urllib.parse
import zipfile

NUM = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?%?(?![\w])")
DASHES = dict.fromkeys(map(ord, "−‐‑‒–—﹣－"), "-")
NEG_GROUPS = [
    ("ethics_irb_consent", r"ethic|\birb\b|institutional review|informed consent|consent form|compensat"),
    ("seed_randomness", r"\bseed|random(ly|ness)?\b"),
    ("variance_ci_tests", r"varian|std\b|standard deviation|confidence interval|p-value|p ?< ?0|t-test|bootstrap"),
    ("significance_words", r"significan"),
    ("rater_agreement", r"inter-rater|interrater|agreement|kappa|krippendorff"),
    ("sampling_params", r"temperature|top-p|top_p|nucleus|sampling"),
    ("cost_tokens_gpu", r"\bcost|\btokens?\b|\bgpu|dollar|\$\d"),
    ("leakage_contamination", r"leak|contaminat|data overlap|training cutoff|knowledge cutoff"),
    ("release_availability", r"github|release|open-source|open source|publicly available|available at|hugging ?face"),
    ("limitations", r"limitation"),
    ("judges_rubric", r"\bjudge|rubric|llm-as-a-judge|evaluator"),
    ("prior_art_search", r"prior art|web search|literature search|novelty check|search engine"),
    ("stop_budget", r"\bstop|threshold|budget|max(imum)? (number of )?(rounds|iterations|steps)"),
    ("time_window", r"cutoff|time window|published (after|before)|between 20\d\d|from 20\d\d"),
    ("human_participants", r"participant|annotator|volunteer|recruit|expert(s)? (were|rated)"),
    ("version_pins", r"version|checkpoint|snapshot|-\d{4}-\d{2}-\d{2}|\d{4}-\d{2}-\d{2}"),
]


def utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def norm(s):
    s = unicodedata.normalize("NFKC", s).translate(DASHES).replace("­", "")
    return re.sub(r"\s+", " ", s).strip()


def numtok(s):
    return norm(s).rstrip("*").strip()


def sig2(tok):
    return len(re.sub(r"[^0-9]", "", tok).lstrip("0")) >= 2


def lines(run, name):
    p = os.path.join(run, "text", name + ".txt")
    return open(p, encoding="utf-8").read().split("\n") if os.path.exists(p) else None


LOOSE = re.compile(r"(?<![\d.,])\d[\d,]*(?:\.\d+)?%?")


def tokens_in(line):
    """Numeric tokens bounded by non-digits, so text glued by an extractor ("by10.67%com") still counts."""
    return {m.group(0).rstrip(",") for m in LOOSE.finditer(norm(line))}


def read_tsv(path, header):
    if not os.path.exists(path):
        return None, [f"missing file {os.path.relpath(path)}"]
    rows, probs = [], []
    raw = [ln for ln in open(path, encoding="utf-8").read().split("\n") if ln.strip()]
    if not raw or raw[0].split("\t") != header:
        return None, [f"{os.path.basename(path)}: header must be exactly: " + "\\t".join(header)]
    for i, ln in enumerate(raw[1:], start=2):
        parts = ln.split("\t")
        if len(parts) != len(header):
            probs.append(f"{os.path.basename(path)} row {i}: {len(parts)} columns, need {len(header)}")
            continue
        rows.append(dict(zip(header, parts)))
    return rows, probs


def parse_range(s, nmax):
    m = re.fullmatch(r"\s*(\d+)\s*(?:-\s*(\d+))?\s*", s or "")
    if not m:
        return None
    a = int(m.group(1))
    b = int(m.group(2) or a)
    return (a, b) if 1 <= a <= b <= nmax else None


def canon(s):
    """Drop hyphens inside words (line-break hyphenation) on both sides of a comparison."""
    return re.sub(r"(?<=[A-Za-z])-\s*(?=[a-z])", "", norm(s))


def found(q, ls, a, b):
    text = " ".join(ls[a - 1:b])
    return norm(q) in norm(text) or canon(q) in canon(text)


def body_end(e1):
    for i, ln in enumerate(e1, start=1):
        if re.fullmatch(r"\s*(\d+\s*)?(References|REFERENCES|Bibliography)\s*", ln):
            return i - 1
    return len(e1)


def finish(run, gate, report, probs):
    os.makedirs(os.path.join(run, "gates"), exist_ok=True)
    verdict = f"GATE {gate} PASS" if not probs else f"GATE {gate} FAIL {len(probs)}"
    text = "\n".join(report + ["PROBLEMS:"] + (probs or ["none"]) + [verdict]) + "\n"
    with open(os.path.join(run, "gates", f"{gate}_{utc()}.txt"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text[-6000:] if len(text) > 6000 else text)
    sys.exit(0 if not probs else 1)


def g0(run, task):
    probs = [] if os.path.exists(task) else [f"task file not found: {task}"]
    for d in ("raw", "text", "logs", "tables", "gates"):
        os.makedirs(os.path.join(run, d), exist_ok=True)
    if not probs:
        with open(os.path.join(run, "run.txt"), "a", encoding="utf-8") as f:
            f.write(f"init_utc\t{utc()}\ntask_file\t{task}\ntask_sha256\t"
                    f"{hashlib.sha256(open(task, 'rb').read()).hexdigest()}\n")
    finish(run, "G0", [f"run folder: {run}"], probs)


def g1(run):
    probs, rep = [], []
    prov = os.path.join(run, "provenance.tsv")
    if not os.path.exists(prov):
        finish(run, "G1", rep, ["provenance.tsv missing: run fetch_arxiv.py first"])
    rows = [ln.split("\t") for ln in open(prov, encoding="utf-8").read().split("\n")[1:] if ln.strip()]
    for r in rows:
        if r[7] == "NA":
            rep.append(f"not saved: {r[1]} {r[2]} status {r[4]}")
            continue
        p = os.path.join(run, r[7])
        if not os.path.exists(p) or hashlib.sha256(open(p, "rb").read()).hexdigest() != r[6]:
            probs.append(f"hash mismatch or missing file: {r[7]}")
        else:
            rep.append(f"ok {r[7]} {r[5]} bytes status {r[4]}")
    pdf = os.path.join(run, "raw", "paper.pdf")
    if not os.path.exists(pdf) or open(pdf, "rb").read(5) != b"%PDF-":
        probs.append("raw/paper.pdf missing or not a PDF")
    absf = os.path.join(run, "raw", "abs.html")
    if os.path.exists(absf):
        a = open(absf, encoding="utf-8", errors="replace").read()
        vers = sorted(set(re.findall(r"\[v(\d+)\]", a)), key=int)
        rep.append(f"versions listed on abstract page: {', '.join('v' + v for v in vers) or 'none found'}")
        if not vers:
            probs.append("could not find the version list on raw/abs.html")
    else:
        probs.append("raw/abs.html missing")
    finish(run, "G1", rep, probs)


def shingles(ls, k=8):
    w = re.findall(r"[a-z0-9]+", norm(" ".join(ls)).lower())
    return {" ".join(w[i:i + k]) for i in range(len(w) - k + 1)}


def g2(run):
    probs, rep = [], []
    e1, e2, e3 = lines(run, "E1"), lines(run, "E2"), lines(run, "E3")
    if not e1 or not e2:
        finish(run, "G2", rep, ["text/E1.txt or text/E2.txt missing: run extract_texts.py"])
    s1, s2 = shingles(e1), shingles(e2)
    ov12 = len(s1 & s2) / max(1, len(s1))
    rep.append(f"E1 lines {len(e1)}, E2 lines {len(e2)}, E3 lines {len(e3) if e3 else 'absent'}")
    rep.append(f"E1/E2 8-word shingle overlap {ov12:.3f} (need >= 0.80)")
    if ov12 < 0.80:
        probs.append("E1 and E2 disagree too much: tell Leo (do not re-extract)")
    if e3:
        ov13 = len(s1 & shingles(e3)) / max(1, len(s1))
        rep.append(f"E1/E3 8-word shingle overlap {ov13:.3f} (report only)")
    rep.append(f"E1 body ends at line {body_end(e1)} (References heading)")
    finish(run, "G2", rep, probs)


def table_windows(run):
    wins = []
    for p in sorted(glob.glob(os.path.join(run, "tables", "T*.tsv"))):
        for ln in open(p, encoding="utf-8"):
            if ln.startswith("#e1_lines"):
                m = re.search(r"(\d+)\s*-\s*(\d+)", ln)
                if m:
                    wins.append((int(m.group(1)), int(m.group(2))))
    return wins


APPX_STRONG = re.compile(r"\s*(A\s?PPENDI(X|CES)|APPENDI(X|CES)|Appendi(x|ces)|SUPPLEMENTARY|Supplementary)\b")


def appendix_scope(run, e1, end):
    """Kit v1.3: the number log also covers any appendix after the References list.
    logs/scope.tsv (header: item, e1_line, note) must hold one row `appendix_start` whose e1_line is the
    appendix heading line, or `none` if the paper has no appendix after References."""
    probs = []
    rows, p = read_tsv(os.path.join(run, "logs", "scope.tsv"), ["item", "e1_line", "note"])
    if rows is None:
        return None, p + ["kit v1.3 needs logs/scope.tsv with an appendix_start row (a line number or none)"]
    probs += p
    r = [x for x in rows if x["item"] == "appendix_start"]
    if len(r) != 1:
        return None, probs + ["scope.tsv needs exactly one appendix_start row"]
    val = r[0]["e1_line"].strip()
    after = [i for i in range(end + 2, len(e1) + 1) if APPX_STRONG.match(e1[i - 1])]
    if val == "none":
        if after:
            probs.append("scope.tsv says no appendix, but E1 line(s) " + ", ".join(map(str, after[:5]))
                         + " look like an appendix heading after References")
        return None, probs
    if not val.isdigit() or not end + 1 < int(val) <= len(e1):
        return None, probs + [f"appendix_start {val!r} must be an E1 line number after the References heading"]
    a = int(val)
    here = e1[a - 1]
    nxt = e1[a] if a < len(e1) else ""
    if not (APPX_STRONG.match(here) or re.fullmatch(r"\s*A(\.\d+)?\s*", here) and APPX_STRONG.match(nxt)
            or re.match(r"\s*A(\.\d+)?\s+[A-Z]", here)):
        probs.append(f"E1 line {a} does not look like an appendix heading: {here[:60]!r}")
    early = [i for i in after if i < a - 1]
    if early:
        probs.append(f"an earlier appendix-like heading is at E1 line {early[0]}; start the appendix there")
    return a, probs


def g3(run):
    probs, rep = [], []
    e1, e2, e3 = lines(run, "E1"), lines(run, "E2"), lines(run, "E3")
    hdr = ["num_id", "value", "e1_line", "e2_line", "e3_line", "kind", "quote"]
    rows, p1 = read_tsv(os.path.join(run, "logs", "numbers.tsv"), hdr)
    skipped, p2 = read_tsv(os.path.join(run, "logs", "numbers_skipped.tsv"), ["value", "e1_line", "reason", "note"])
    probs += p1 + p2
    if rows is None or skipped is None:
        finish(run, "G3", rep, probs)
    kinds = {"result", "setting", "count", "data", "cost", "date", "other"}
    covered = set()
    for r in rows:
        v, tag = numtok(r["value"]), r["num_id"]
        for col, ls, nm in (("e1_line", e1, "E1"), ("e2_line", e2, "E2"), ("e3_line", e3, "E3")):
            if col == "e3_line" and r[col] == "NA":
                continue
            if ls is None or not r[col].isdigit() or not 1 <= int(r[col]) <= len(ls):
                probs.append(f"{tag}: bad {col} {r[col]!r}")
            elif v not in tokens_in(ls[int(r[col]) - 1]):
                probs.append(f"{tag}: value {v} not on {nm} line {r[col]}")
        if r["kind"] not in kinds:
            probs.append(f"{tag}: kind {r['kind']!r} not allowed")
        if r["e1_line"].isdigit() and 1 <= int(r["e1_line"]) <= len(e1):
            a = int(r["e1_line"])
            q = norm(r["quote"])
            nw = len(q.split())
            if v not in tokens_in(q):
                probs.append(f"{tag}: quote does not contain the value")
            if not 5 <= nw <= 25:
                probs.append(f"{tag}: quote has {nw} words (need 5 to 25)")
            if not found(q, e1, a, min(len(e1), a + 1)):
                probs.append(f"{tag}: quote not found verbatim at E1 lines {a}-{a + 1}")
            covered.add((a, v))
    reasons = {"CITE", "REFNUM", "SECTION", "ID", "NAME", "DUP"}
    for s in skipped:
        if s["reason"] not in reasons:
            probs.append(f"skipped {s['value']}@{s['e1_line']}: reason {s['reason']!r} not allowed")
        if s["e1_line"].isdigit():
            ln = int(s["e1_line"])
            if 1 <= ln <= len(e1) and numtok(s["value"]) in tokens_in(e1[ln - 1]):
                covered.add((ln, numtok(s["value"])))
            else:
                probs.append(f"skipped {s['value']}: not on E1 line {s['e1_line']}")
    wins, end = table_windows(run), body_end(e1)
    astart, ap = appendix_scope(run, e1, end)
    probs += ap
    scope_lines = list(range(1, end + 1)) + (list(range(astart, len(e1) + 1)) if astart else [])
    missing = []
    for i in scope_lines:
        if any(a <= i <= b for a, b in wins):
            continue
        for t in tokens_in(e1[i - 1]):
            if sig2(t) and (i, t) not in covered:
                missing.append(f"E1 line {i}: {t}")
    rep.append(f"logged {len(rows)}, skipped {len(skipped)}, table lines exempt {sum(b - a + 1 for a, b in wins)}, "
               f"body lines 1-{end}" + (f" and appendix lines {astart}-{len(e1)}" if astart else ", no appendix")
               + f", uncovered tokens {len(missing)}")
    probs += [f"not logged or skipped: {m}" for m in missing]
    finish(run, "G3", rep, probs)


def g4(run):
    probs, rep = [], []
    e1, e2 = lines(run, "E1"), lines(run, "E2")
    files = sorted(glob.glob(os.path.join(run, "tables", "T*.tsv")))
    if not files:
        rep.append("no tables declared (allowed only if the paper has none; Leo checks this)")
    for p in files:
        name = os.path.basename(p)
        meta, body = {}, []
        for ln in open(p, encoding="utf-8").read().split("\n"):
            if ln.startswith("#"):
                k, _, v = ln[1:].partition("\t")
                meta.setdefault(k, []).append(v)
            elif ln.strip():
                body.append(ln.split("\t"))
        w1 = parse_range((meta.get("e1_lines") or [""])[0], len(e1))
        w2 = parse_range((meta.get("e2_lines") or [""])[0], len(e2))
        if not w1 or not w2 or not body:
            probs.append(f"{name}: needs #e1_lines, #e2_lines and a header row plus data rows")
            continue
        t1 = set().union(*[tokens_in(x) for x in e1[w1[0] - 1:w1[1]]])
        t2 = set().union(*[tokens_in(x) for x in e2[w2[0] - 1:w2[1]]])
        cols, n = body[0], 0
        for r in body[1:]:
            if len(r) != len(cols):
                probs.append(f"{name}: row {r[0]!r} has {len(r)} cells, header has {len(cols)}")
                continue
            for c in r[1:]:
                v = numtok(c)
                if v == "NA" or not NUM.fullmatch(v):
                    continue
                n += 1
                if v not in t1:
                    probs.append(f"{name}: {r[0]} cell {v} not in E1 lines {w1[0]}-{w1[1]}")
                if v not in t2:
                    probs.append(f"{name}: {r[0]} cell {v} not in E2 lines {w2[0]}-{w2[1]}")
        rep.append(f"{name}: {len(body) - 1} rows, {n} numeric cells checked")
        for rule in meta.get("avg_rule", []):
            parts = rule.split("\t")
            if any(x not in cols for x in parts):
                probs.append(f"{name}: avg_rule columns not in header: {rule}")
                continue
            ia, ip = cols.index(parts[0]), [cols.index(x) for x in parts[1:]]
            for r in body[1:]:
                try:
                    avg = float(numtok(r[ia]))
                    vals = [float(numtok(r[i])) for i in ip]
                except (ValueError, IndexError):
                    continue
                d = abs(avg - sum(vals) / len(vals))
                tag = "IMPOSSIBLE" if d > 0.0100001 else "OFF-MEAN" if d > 0.0050001 else "ok"
                if tag != "ok":
                    rep.append(f"FINDING {name} {r[0]} {parts[0]}={avg} vs mean {sum(vals) / len(vals):.4f}: {tag}")
    finish(run, "G4", rep, probs)


def g5(run):
    probs, rep = [], []
    e1 = lines(run, "E1")
    rows, p = read_tsv(os.path.join(run, "logs", "claims.tsv"), ["claim_id", "kind", "e1_lines", "quote", "note"])
    probs += p
    if rows is None:
        finish(run, "G5", rep, probs)
    kinds = {"method", "setting", "data", "baseline", "result", "eval_protocol", "human_eval", "limitation",
             "release", "ethics", "other"}
    hit = set()
    for r in rows:
        tag = r["claim_id"]
        if r["kind"] not in kinds:
            probs.append(f"{tag}: kind {r['kind']!r} not allowed")
        if norm(r["quote"]) == "NONE-FOUND":
            if not r["note"].strip():
                probs.append(f"{tag}: NONE-FOUND needs the search terms in note")
            continue
        rg = parse_range(r["e1_lines"], len(e1))
        if not rg:
            probs.append(f"{tag}: bad e1_lines {r['e1_lines']!r}")
            continue
        q = norm(r["quote"])
        nw = len(q.split())
        if not 8 <= nw <= 60:
            probs.append(f"{tag}: quote has {nw} words (need 8 to 60)")
        if not found(q, e1, *rg):
            probs.append(f"{tag}: quote not found verbatim in E1 lines {rg[0]}-{rg[1]}")
        hit.update(range(rg[0], rg[1] + 1))
    heads = [i for i, ln in enumerate(e1[:body_end(e1)], start=1)
             if re.fullmatch(r"\s*\d+(\.\d+)*\.?\s+[A-Z][A-Za-z ,:&\-]{2,80}", ln)]
    for j, h in enumerate(heads):
        nxt = heads[j + 1] - 1 if j + 1 < len(heads) else body_end(e1)
        if not any(h <= x <= nxt for x in hit):
            probs.append(f"no claim inside section starting E1 line {h}: {norm(e1[h - 1])[:60]}")
    real = sum(1 for r in rows if norm(r["quote"]) != "NONE-FOUND")
    floor = body_end(e1) // 40
    if real < floor:
        probs.append(f"only {real} claims for {body_end(e1)} body lines; the floor is {floor} (one per 40 lines)")
    rep.append(f"claims {len(rows)} ({real} quoted, floor {floor}), numbered section headings found {len(heads)}")
    finish(run, "G5", rep, probs)


def g6(run):
    rep = ["group\tE1_count\tE2_count\tE3_count\tE1_lines"]
    for name, rx in NEG_GROUPS:
        cre = re.compile(rx, re.I)
        out = []
        for e in ("E1", "E2", "E3"):
            ls = lines(run, e)
            out.append([i for i, ln in enumerate(ls, start=1) if cre.search(norm(ln))] if ls else None)
        cnt = [str(len(x)) if x is not None else "NA" for x in out]
        rep.append(f"{name}\t" + "\t".join(cnt) + "\t" + ",".join(map(str, out[0] or []))[:400])
    with open(os.path.join(run, "logs", "negative_checks.tsv"), "w", encoding="utf-8") as f:
        f.write("\n".join(rep) + "\n")
    finish(run, "G6", rep, [])


ALLOWED_HOSTS = {"arxiv.org", "export.arxiv.org", "github.com", "huggingface.co", "openreview.net"}


def _host_allowed(url):
    h = (urllib.parse.urlparse(url).hostname or "").lower()
    return h in ALLOWED_HOSTS or (h.startswith("www.") and h[4:] in ALLOWED_HOSTS)


def g7(run):
    """Repo facts. Kit v1.2: a refused fetch and a link whose host is off the allowlist are recorded as
    facts (fetch_refused, link_off_allowlist) instead of blocking the run; Leo fetches those himself."""
    probs, rep = [], []
    rows, p = read_tsv(os.path.join(run, "logs", "repo_facts.tsv"), ["fact", "value", "raw_file", "note"])
    probs += p
    rows = rows or []
    prov_path = os.path.join(run, "provenance.tsv")
    prov, pp = read_tsv(prov_path, ["utc", "kind", "url", "final_url", "http_status", "bytes", "sha256",
                                    "saved_as"]) if os.path.exists(prov_path) else ([], [])
    probs += pp
    pages = [r for r in (prov or []) if r["kind"] == "page"]
    ok_urls = {r["url"] for r in pages if r["http_status"] == "200"}
    cited, refused, offlist = set(), set(), set()
    for r in rows:
        fact, val, rf = r["fact"], r["value"], r["raw_file"]
        if fact == "fetch_refused":
            match = [x for x in pages if x["url"] == val]
            if rf != "provenance.tsv":
                probs.append(f"fetch_refused {val!r}: raw_file must be provenance.tsv")
            elif not match:
                probs.append(f"fetch_refused {val!r}: no page fetch of that exact URL in provenance.tsv")
            elif val in ok_urls:
                probs.append(f"fetch_refused {val!r}: that URL was also fetched with status 200; cite that page instead")
            else:
                refused.add(val)
                rep.append(f"REFUSED (Leo fetches): {val} status " + ",".join(x["http_status"] for x in match))
            continue
        if fact == "link_off_allowlist":
            f = os.path.join(run, rf)
            if not (rf.startswith("raw/") or rf.startswith("text/")) or not os.path.exists(f):
                probs.append(f"link_off_allowlist {val!r}: raw_file {rf!r} must be an existing raw/ or text/ file")
            elif not re.match(r"https?://", val):
                probs.append(f"link_off_allowlist {val!r}: value must be the full URL")
            elif _host_allowed(val):
                probs.append(f"link_off_allowlist {val!r}: host is on the allowlist; fetch it with fetch_arxiv.py page")
            elif norm(val).lower() not in norm(open(f, encoding="utf-8", errors="replace").read()).lower():
                probs.append(f"link_off_allowlist {val!r}: URL not found in {rf}")
            else:
                offlist.add(val)
                rep.append(f"OFF-ALLOWLIST (Leo fetches): {val}")
            continue
        f = os.path.join(run, rf)
        if not rf.startswith("raw/") or not os.path.exists(f):
            probs.append(f"{fact}: raw_file {rf!r} missing")
            continue
        cited.add(rf)
        if norm(val).lower() not in norm(open(f, encoding="utf-8", errors="replace").read()).lower():
            probs.append(f"{fact}: value {val!r} not found in {rf}")
    for x in pages:
        if x["http_status"] == "200":
            if x["saved_as"] not in cited:
                probs.append(f"page {x['url']} was saved as {x['saved_as']} but no repo_facts row cites it")
        elif x["url"] not in ok_urls and x["url"] not in refused:
            probs.append(f"page {x['url']} returned {x['http_status']}; add a fetch_refused row for it")
    rep.append(f"repo facts {len(rows)} (refused {len(refused)}, off-allowlist {len(offlist)})")
    finish(run, "G7", rep, probs)


def latest(run, gate):
    fs = sorted(glob.glob(os.path.join(run, "gates", f"{gate}_*.txt")))
    return open(fs[-1], encoding="utf-8").read().strip().split("\n")[-1] if fs else f"GATE {gate} MISSING"


def g8(run):
    probs, rep = [], []
    pattern = os.path.exists(os.path.join(run, "tables", "SKIPPED_BY_TIER"))
    for g in ("G0", "G1", "G2", "G3", "G4", "G5", "G6", "G7"):
        if pattern and g in ("G3", "G4"):
            rep.append(f"{g} skipped: PATTERN tier (tables/SKIPPED_BY_TIER present)")
            continue
        line = latest(run, g)
        rep.append(line)
        if not line.endswith("PASS"):
            probs.append(f"{g} has no PASS as its latest report")
    man = []
    for root, _, files in os.walk(run):
        for fn in sorted(files):
            p = os.path.join(root, fn)
            data = open(p, "rb").read()
            man.append(f"{len(data)}\t{hashlib.sha256(data).hexdigest()}\t{os.path.relpath(p, run)}")
    with open(os.path.join(run, "MANIFEST.tsv"), "w", encoding="utf-8") as f:
        f.write("bytes\tsha256\tpath\n" + "\n".join(sorted(man, key=lambda x: x.split("\t")[2])) + "\n")
    rep.append(f"manifest: {len(man)} files")
    if not probs:
        z = run.rstrip("/") + ".zip"
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            for root, _, files in os.walk(run):
                for fn in files:
                    p = os.path.join(root, fn)
                    zf.write(p, os.path.relpath(p, os.path.dirname(run.rstrip("/"))))
        rep.append(f"zip: {z}")
    finish(run, "G8", rep, probs)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "init" and len(sys.argv) == 4:
        g0(sys.argv[2], sys.argv[3])
    elif cmd in {"g1", "g2", "g3", "g4", "g5", "g6", "g7", "g8"} and len(sys.argv) == 3:
        globals()[cmd](sys.argv[2])
    else:
        sys.exit(__doc__)

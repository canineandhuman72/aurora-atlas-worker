"""Fetch a paper or a page into a run folder, recording provenance.

  python3 scripts/fetch_arxiv.py paper <ARXIV_ID> <VERSION> runs/<RUN>
  python3 scripts/fetch_arxiv.py page <URL> runs/<RUN> <short_name>

Only allowed hosts are fetched. Every fetch appends a row to runs/<RUN>/provenance.tsv:
utc, kind, url, final_url, http_status, bytes, sha256, saved_as. Existing files are never overwritten.
"""
import datetime
import hashlib
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

ALLOWED = {"arxiv.org", "export.arxiv.org", "github.com", "huggingface.co", "openreview.net"}
UA = "aurora-atlas-worker/1.0 (research provenance fetch)"


def utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def host_ok(url):
    h = (urllib.parse.urlparse(url).hostname or "").lower()
    return h in ALLOWED or h.startswith("www.") and h[4:] in ALLOWED


def fetch(url, run, saved_as, kind):
    if not host_ok(url):
        sys.exit(f"REFUSED: host not allowed: {url}")
    dest = os.path.join(run, "raw", saved_as)
    if os.path.exists(dest):
        sys.exit(f"REFUSED: {dest} exists; never overwrite. Use a new short_name.")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    status, final, data = None, url, b""
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            status, final, data = r.status, r.geturl(), r.read()
    except urllib.error.HTTPError as e:
        status, final, data = e.code, url, e.read() or b""
    except Exception as e:  # network error: record it, save nothing
        status = f"ERROR:{type(e).__name__}"
    if not host_ok(final):
        sys.exit(f"REFUSED: redirected to a host not allowed: {final}")
    if data:
        with open(dest, "wb") as f:
            f.write(data)
    prov = os.path.join(run, "provenance.tsv")
    new = not os.path.exists(prov)
    with open(prov, "a", encoding="utf-8") as f:
        if new:
            f.write("utc\tkind\turl\tfinal_url\thttp_status\tbytes\tsha256\tsaved_as\n")
        f.write("\t".join([utc(), kind, url, final, str(status), str(len(data)),
                           hashlib.sha256(data).hexdigest() if data else "NA",
                           f"raw/{saved_as}" if data else "NA"]) + "\n")
    print(f"{kind}: {url} -> status {status}, {len(data)} bytes")


def main():
    if len(sys.argv) >= 5 and sys.argv[1] == "paper":
        aid, ver, run = sys.argv[2], sys.argv[3].lstrip("v"), sys.argv[4]
        if not re.fullmatch(r"\d{4}\.\d{4,5}", aid) or not ver.isdigit():
            sys.exit("usage: paper <ARXIV_ID like 2511.02238> <VERSION like 1> runs/<RUN>")
        fetch(f"https://arxiv.org/abs/{aid}v{ver}", run, "abs.html", "abs")
        fetch(f"https://arxiv.org/abs/{aid}", run, "abs_latest.html", "abs_latest")
        fetch(f"https://arxiv.org/pdf/{aid}v{ver}", run, "paper.pdf", "pdf")
        fetch(f"https://arxiv.org/html/{aid}v{ver}", run, "paper.html", "html")
    elif len(sys.argv) >= 5 and sys.argv[1] == "page":
        url, run, name = sys.argv[2], sys.argv[3], sys.argv[4]
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", name):
            sys.exit("short_name: letters, digits, _ and - only")
        fetch(url, run, name + ".html", "page")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

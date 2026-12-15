"""Make three independent text extractions of a fetched paper.

  python3 scripts/extract_texts.py runs/<RUN>

E1 = PyMuPDF text of raw/paper.pdf; E2 = pdfminer.six text of the same PDF; E3 = text of arXiv's HTML render
(raw/paper.html), if it exists. E1 and E2 read the same PDF text layer with different software; E3 comes from
a different source. Also writes text/E1_numbered.txt and text/extraction_info.tsv. Never overwrites.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

BLOCK = {"p", "div", "br", "li", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "table", "section",
         "figcaption", "caption", "td", "th", "article", "header", "footer", "dd", "dt", "pre", "blockquote"}
SKIP = {"script", "style", "nav", "head"}


class HtmlText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip += 1
        elif tag in BLOCK:
            self.out.append("\n")
        if tag == "math" and not self.skip:
            alt = dict(attrs).get("alttext")
            if alt:
                self.out.append(" " + alt + " ")
                self.skip += 1  # use alttext instead of the MathML token soup
                self._math = True

    def handle_endtag(self, tag):
        if tag in SKIP or (tag == "math" and getattr(self, "_math", False)):
            self.skip = max(0, self.skip - 1)
            if tag == "math":
                self._math = False
        elif tag in BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def tidy(text):
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.splitlines()]
    out, blank = [], 0
    for ln in lines:
        blank = blank + 1 if not ln else 0
        if blank <= 1:
            out.append(ln)
    return "\n".join(out).strip() + "\n"


def write_new(path, text):
    if os.path.exists(path):
        sys.exit(f"REFUSED: {path} exists; extraction is done once per run.")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def main():
    run = sys.argv[1]
    pdf, html = os.path.join(run, "raw", "paper.pdf"), os.path.join(run, "raw", "paper.html")
    tdir = os.path.join(run, "text")
    os.makedirs(tdir, exist_ok=True)
    import fitz  # PyMuPDF
    from pdfminer.high_level import extract_text
    doc = fitz.open(pdf)
    e1 = tidy("\n".join(page.get_text("text") for page in doc))
    e2 = tidy(extract_text(pdf))
    write_new(os.path.join(tdir, "E1.txt"), e1)
    write_new(os.path.join(tdir, "E2.txt"), e2)
    info = [("E1", "pymupdf " + fitz.VersionBind, len(doc)), ("E2", "pdfminer.six", len(doc))]
    page = open(html, encoding="utf-8", errors="replace").read() if os.path.exists(html) else ""
    if "ltx_" in page:  # arXiv's LaTeXML render; error pages have no ltx_ classes
        p = HtmlText()
        p.feed(page)
        write_new(os.path.join(tdir, "E3.txt"), tidy("".join(p.out)))
        info.append(("E3", "html.parser of arXiv HTML", "NA"))
    numbered = "".join(f"L{i:04d}| {ln}\n" for i, ln in enumerate(e1.split("\n")[:-1], start=1))
    write_new(os.path.join(tdir, "E1_numbered.txt"), numbered)
    rows = ["name\ttool\tpages\tlines\tbytes\tsha256"]
    for name, tool, pages in info:
        path = os.path.join(tdir, name + ".txt")
        data = open(path, "rb").read()
        n_lines = data.count(b"\n")
        rows.append(f"{name}\t{tool}\t{pages}\t{n_lines}\t{len(data)}\t{hashlib.sha256(data).hexdigest()}")
    write_new(os.path.join(tdir, "extraction_info.tsv"), "\n".join(rows) + "\n")
    print("\n".join(rows))


if __name__ == "__main__":
    main()

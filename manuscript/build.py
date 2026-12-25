"""Build the manuscript and supplement: insert generated tables, then Markdown -> HTML (pandoc) -> PDF (Chromium).

    python manuscript/build.py            # needs pandoc, Node.js and the playwright npm package

Outputs in manuscript/build/: manuscript.pdf, supplement.pdf, competition.pdf (the manuscript with the title block
required by the research fair), and the resolved Markdown sources (*_resolved.md) that the PDFs were made from.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"
CSS = HERE / "style.css"


def resolve(md: str) -> str:
    def sub(m):
        return (HERE / "tables" / f"{m.group(1)}.md").read_text(encoding="utf-8")
    out = re.sub(r"<!-- TABLE:(\w+) -->", sub, md)
    assert "<!-- TABLE:" not in out
    return out


def html(src: Path, name: str) -> Path:
    res = BUILD / f"{name}_resolved.md"
    res.write_text(resolve(src.read_text(encoding="utf-8")), encoding="utf-8")
    out = BUILD / f"{name}.html"
    subprocess.run(["pandoc", str(res), "-f", "markdown-smart", "-s", "--embed-resources", "--resource-path", str(HERE),
                    "--css", str(CSS), "--mathml", "-o", str(out),
                    "--metadata", f"pagetitle={name}"], check=True, cwd=HERE)
    return out


NODE_PDF = r"""
const { chromium } = require('playwright');
(async () => {
  const [src, out] = process.argv.slice(2);
  const b = await chromium.launch();
  const pg = await b.newPage();
  await pg.goto('file://' + src, { waitUntil: 'load' });
  await pg.pdf({ path: out, format: 'A4', printBackground: true,
    margin: { top: '20mm', bottom: '20mm', left: '18mm', right: '18mm' },
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-size:8px;width:100%;text-align:center;color:#555">' +
      '<span class="pageNumber"></span> / <span class="totalPages"></span></div>' });
  await b.close();
})();
"""


def pdf(src: Path, out: Path):
    """HTML -> PDF with Node Playwright (Chromium). Set NODE_PATH if playwright is installed globally."""
    js = BUILD / "_pdf.js"
    js.write_text(NODE_PDF, encoding="utf-8")
    subprocess.run(["node", str(js), str(src), str(out)], check=True)
    js.unlink()


COMPETITION_HEAD = """---
title: "Does the apostrophe matter? Uzbek oʻ/gʻ spelling and the answers of a large language model"
author:
  - "Rustamjonov Mirafzal (team captain), 11th grade, Angren specialized school, Uzbekistan"
date: "Category 5: Informatics / Artificial intelligence · Version 2.0, December 2026"
lang: en
---
"""


def competition_md() -> Path:
    """The manuscript with the fair's title block; the body is identical to manuscript.md."""
    md = (HERE / "manuscript.md").read_text(encoding="utf-8")
    end = md.index("\n---\n", 4) + 5
    out = BUILD / "competition_src.md"
    out.write_text(COMPETITION_HEAD + md[end:], encoding="utf-8")
    return out


def main():
    BUILD.mkdir(exist_ok=True)
    jobs = [(HERE / "manuscript.md", "manuscript"), (HERE / "supplement.md", "supplement"), (competition_md(), "competition")]
    for src, name in jobs:
        if src.exists():
            h = html(src, name)
            pdf(h, BUILD / f"{name}.pdf")
            print("built", BUILD / f"{name}.pdf")
    (BUILD / "competition_src.md").unlink()


if __name__ == "__main__":
    main()

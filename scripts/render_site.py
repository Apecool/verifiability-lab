#!/usr/bin/env python3
"""Render repository Markdown into static HTML with GitHub-Pages-safe relative links.

Run from anywhere:  python3 scripts/render_site.py
The script resolves every relative link against the HTML page that contains it,
so nested pages (docs/, data/, verdicts/) keep working on both a project site
(https://USER.github.io/REPO/) and a local http.server.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
MD_EXT = ("tables", "fenced_code", "toc", "sane_lists")

CSS = """
:root{--bg:#0d1117;--card:#161b22;--fg:#e6edf3;--muted:#8b949e;--accent:#58a6ff;--border:#30363d;--warn:#d29922;--red:#f85149}
@media (prefers-color-scheme: light){:root{--bg:#fff;--card:#f6f8fa;--fg:#1f2328;--muted:#656d76;--accent:#0969da;--border:#d0d7de;--warn:#9a6700;--red:#cf222e}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.7 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",Helvetica,Arial,sans-serif}
.wrap{max-width:900px;margin:0 auto;padding:40px 22px 90px}
.banner{background:var(--card);border:1px solid var(--warn);border-radius:10px;padding:14px 18px;margin-bottom:28px;font-size:14px;color:var(--muted)}
.banner b{color:var(--warn)}
h1{font-size:2em;line-height:1.25;border-bottom:1px solid var(--border);padding-bottom:12px}
h2{font-size:1.45em;margin-top:2em;border-bottom:1px solid var(--border);padding-bottom:8px}
h3{font-size:1.15em;margin-top:1.6em}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
code{background:var(--card);border:1px solid var(--border);border-radius:5px;padding:1px 6px;font-size:.9em;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
pre{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:16px;overflow:auto;line-height:1.5}
pre code{border:0;padding:0;background:none}
table{border-collapse:collapse;width:100%;margin:1.2em 0;font-size:.95em;display:block;overflow-x:auto}
th,td{border:1px solid var(--border);padding:9px 12px;text-align:left;vertical-align:top}
th{background:var(--card)}
blockquote{border-left:4px solid var(--accent);margin:1.2em 0;padding:8px 18px;color:var(--muted);background:var(--card);border-radius:0 8px 8px 0}
hr{border:0;border-top:1px solid var(--border);margin:2.5em 0}
.foot{margin-top:60px;padding-top:18px;border-top:1px solid var(--border);color:var(--muted);font-size:13px}
"""

BANNER = ('<div class="banner">📌 <b>Disclosure：</b>'
          'Samples by GLM-5.3; task specs authored & analysis/adjudication performed by Hy4 flash '
          '(author = analyzer, <b>not</b> an independent third-party evaluation). '
          'Credibility comes from a public dual-window comparison + adjudication trail. '
          '<a href="@@DISCLOSURE@@">Full disclosure →</a></div>')

FOOT = ('<div class="foot">A reproducible experiment on the verifiability of AI-generated code. '
        'Code: MIT · Text/data: CC BY-NC-SA 4.0 · '
        '<a href="@@README@@">English</a> · <a href="@@README_ZH@@">中文</a></div>')

DIR_INDEX = {
    "verdicts/": "verdicts/valid-conclusion-index.html",
    "docs/": "docs/findings.html",
    "data/": "README.html",
}


def _target(href: str) -> str:
    """Normalize a repository-relative href (strip fragment, .md -> .html)."""
    path, sep, frag = href.partition("#")
    if path in DIR_INDEX:
        path = DIR_INDEX[path]
    elif path.endswith("/") and path + "index.html" not in DIR_INDEX:
        path = path.rstrip("/") + "/index.html"
    if path.endswith(".md"):
        path = path[:-3] + ".html"
    return path + (("#" + frag) if sep else "")


def resolve_href(href: str, page: Path) -> str:
    """Resolve links written as repo-root-relative or page-relative, safely for nested pages."""
    if not href or href.startswith(("#", "http://", "https://", "mailto:", "data:")):
        return href
    path, sep, frag = href.partition("#")
    path = _target(path)
    file_part, _, frag2 = path.partition("#")
    if not file_part:
        return href
    candidate = page.parent / file_part
    if candidate.exists():
        rel = file_part
    else:
        root_candidate = ROOT / file_part
        if root_candidate.exists():
            rel = os.path.relpath(root_candidate, page.parent).replace(os.sep, "/")
        else:
            rel = file_part  # keep unchanged; validator reports it
    suffix = frag2 or frag
    return rel + (("#" + suffix) if suffix else "")


def render(md_path: Path) -> Path:
    text = md_path.read_text(encoding="utf-8")
    body = markdown.markdown(text, extensions=MD_EXT)
    out = (f'<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">'
           f'<meta name="viewport" content="width=device-width,initial-scale=1">'
           f'<title>{re.sub(r"<[^>]+>", "", (re.search(r"<h1>(.*?)</h1>", body) or [md_path.stem, md_path.stem])[1])} · Verifiability Experiment</title>'
           f'<style>{CSS}</style></head><body><div class="wrap">'
           f'{BANNER}{body}{FOOT}</div></body></html>')
    dest = md_path.with_suffix(".html")

    out = (out.replace("@@DISCLOSURE@@", "DISCLOSURE.html")
              .replace("@@README@@", "README.html")
              .replace("@@README_ZH@@", "README.zh.html"))

    def fix(m: re.Match[str]) -> str:
        return 'href="' + resolve_href(m.group(1), dest) + '"'

    out = re.sub(r'href="([^"]+)"', fix, out)
    dest.write_text(out, encoding="utf-8")
    return dest


def main() -> None:
    mds = sorted(ROOT.rglob("*.md"))
    for p in mds:
        d = render(p)
        print("rendered", p.relative_to(ROOT), "->", d.relative_to(ROOT))
    (ROOT / "index.html").write_text((ROOT / "README.html").read_text(encoding="utf-8"), encoding="utf-8")
    print("index.html <- README.html")
    print("total md:", len(mds))


if __name__ == "__main__":
    main()

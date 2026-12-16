# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""Turn docs/GUIDE.md into self-contained pages bundled with the module:
guide.html in American English (as written) and guide-en-GB.html in British spelling,
shown to people who use webtrees in English (United Kingdom) or English (Australia)."""
import os
import re
import sys

import markdown

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spelling import to_british  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'docs', 'GUIDE.md')
OUT_DIR = os.path.join(ROOT, 'resources', 'docs')



def british(md):
    # Leave code spans, links' addresses and webtrees' own names (the Colors theme) alone.
    parts = re.split(r'(`[^`]*`|\]\([^)]*\)|\bColors\b)', md)
    return ''.join(p if i % 2 else to_british(p) for i, p in enumerate(parts))


def build(md, lang, name):
    body = markdown.markdown(md, extensions=['tables', 'toc', 'sane_lists'])
    page = PAGE.replace('{lang}', lang).replace('{body}', body)
    out = os.path.join(OUT_DIR, name)
    open(out, 'w', encoding='utf-8').write(page)
    print('wrote', out, len(page))


PAGE = '''<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MBL Charts — User Guide</title>
<style>
:root{color-scheme:light dark;--bg:light-dark(#fbfaf7,#16181b);--ink:light-dark(#22211e,#ebe9e4);--muted:light-dark(#6a665e,#a6a29a);--line:light-dark(#e3dfd6,#30343a);--accent:light-dark(#2563c9,#7aa7ee);--card:light-dark(#ffffff,#1f2226)}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:820px;margin:0 auto;padding:32px 20px 64px}
h1{font-size:clamp(28px,5vw,40px);line-height:1.1;margin:0 0 12px}
h2{font-size:24px;margin:44px 0 10px;padding-top:12px;border-top:1px solid var(--line)}
a{color:var(--accent)}
blockquote{margin:20px 0;padding:14px 18px;border-left:4px solid var(--accent);background:var(--card);border-radius:0 12px 12px 0}
blockquote p{margin:0}
table{width:100%;border-collapse:collapse;margin:14px 0;font-size:15px;background:var(--card);border-radius:12px;overflow:hidden}
th,td{text-align:left;vertical-align:top;padding:9px 12px;border-bottom:1px solid var(--line)}
th{font-size:13px;color:var(--muted);font-weight:600}
code{background:var(--card);padding:1px 6px;border-radius:6px;border:1px solid var(--line);overflow-wrap:anywhere}
hr{border:0;border-top:1px solid var(--line);margin:28px 0}
@media(max-width:600px){table{font-size:14px}th,td{padding:7px 8px}}
</style></head><body><main>
{body}
</main></body></html>'''

md = open(SRC, encoding='utf-8').read()
build(md, 'en-US', 'guide.html')
build(british(md), 'en-GB', 'guide-en-GB.html')

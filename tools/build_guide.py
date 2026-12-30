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



# The guide's symbols are the app's own icons, read from resources/js/tree.js so the two can't
# drift apart. GUIDE.md shows them as docs/images/icons/*.svg (written here, for GitHub); the
# bundled page has no image files, so there they're drawn inline in the text's own color.
JS = open(os.path.join(ROOT, 'resources', 'js', 'tree.js'), encoding='utf-8').read()
ICONS = dict(re.findall(r"^    (\w+): '<svg viewBox=\"0 0 24 24\">(.*)</svg>',$", JS, re.M))
RINGS = re.search(r"const RINGS = '<svg [^>]*>(.*)</svg>'", JS).group(1)
# The marks on the timeline are drawn in tree.css: a diamond for a marriage, a dot for a birth.
MARKS = {'marriageMark': '<path d="M12 5l7 7-7 7-7-7z" fill="currentColor"/>',
         'childMark': '<circle cx="12" cy="12" r="4.5" fill="currentColor"/>'}
NAMES = {'rings': 'marriage rings', 'gear': 'Preferences', 'people': 'people icon', 'home': 'target',
         'search': 'magnifier', 'dots': 'three dots', 'close': 'close', 'up': 'up arrow', 'gaps': 'Research gaps',
         'fit': 'fit', 'full': 'full screen', 'print': 'printer', 'help': 'question mark', 'plus': 'plus',
         'minus': 'minus', 'treeView': 'tree', 'timeline': 'timeline', 'relate': 'path', 'target': 'target',
         'marriageMark': 'diamond', 'childMark': 'dot'}
ACCENT = {'people', 'up', 'marriageMark'}   # blue on the tree's cards; the rest are the text's color
IMG = re.compile(r'<img src="images/icons/(\w+)\.svg" alt="[^"]*" width="\d+" height="\d+"\s*/?>')


LOGO = open(os.path.join(ROOT, 'resources', 'images', 'menu-icon.svg'), encoding='utf-8').read().strip()
NAMES['logo'] = 'MBL Charts'


def shape(name):
    """viewBox and drawing of one symbol."""
    if name == 'rings':
        return '0 0 24 16', RINGS
    return '0 0 24 24', MARKS.get(name) or ICONS[name]


def write_icons(md):
    """The icon files GitHub shows, in colors that read on its light and dark pages."""
    folder = os.path.join(ROOT, 'docs', 'images', 'icons')
    os.makedirs(folder, exist_ok=True)
    used = set(IMG.findall(md))
    for old in os.listdir(folder):
        if old[:-4] not in used:
            os.remove(os.path.join(folder, old))
    for name in sorted(used):
        if name == 'logo':
            open(os.path.join(folder, 'logo.svg'), 'w', encoding='utf-8').write(LOGO + '\n')
            continue
        box, body = shape(name)
        color = '#b8860b' if name == 'rings' else '#3b7dd8' if name in ACCENT else '#737b85'
        w, h = box.split()[2:]
        open(os.path.join(folder, name + '.svg'), 'w', encoding='utf-8').write(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}" width="{w}" height="{h}" fill="none" stroke="{color}" color="{color}" '
            f'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{body}</svg>\n')


def inline(m):
    name = m.group(1)
    if name == 'logo':
        return LOGO.replace('<svg ', '<svg class="logo" role="img" aria-label="MBL Charts" ', 1)
    box, body = shape(name)
    cls = 'ic' + (' rings' if name == 'rings' else ' ac' if name in ACCENT else '')
    return f'<svg class="{cls}" viewBox="{box}" role="img" aria-label="{NAMES[name]}">{body}</svg>'


def british(md):
    # Leave code spans, links' addresses and webtrees' own names (the Colors theme) alone.
    parts = re.split(r'(`[^`]*`|<img[^>]*>|\]\([^)]*\)|\bColors\b)', md)
    return ''.join(p if i % 2 else to_british(p) for i, p in enumerate(parts))


def build(md, lang, name):
    body = markdown.markdown(md, extensions=['tables', 'toc', 'sane_lists'])
    body = IMG.sub(inline, body)
    if '<img' in body:
        sys.exit('guide: an image was left in the bundled page')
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
.logo{width:1.05em;height:1.05em;vertical-align:-.12em;margin-right:.3em}
.ic{width:17px;height:17px;vertical-align:-3px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.ic.ac{color:var(--accent)}
.ic.rings{width:18px;height:12px;vertical-align:-1px;stroke:light-dark(#b8860b,#e6b422);stroke-width:2.4}
hr{border:0;border-top:1px solid var(--line);margin:28px 0}
@media(max-width:600px){table{font-size:14px}th,td{padding:7px 8px}}
</style></head><body><main>
{body}
</main></body></html>'''

md = open(SRC, encoding='utf-8').read()
write_icons(md)
build(md, 'en-US', 'guide.html')
build(british(md), 'en-GB', 'guide-en-GB.html')

# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
import asyncio, subprocess, sys
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
SCEN = [
    ('a-default', ['SHOW_HIGHLIGHT_IMAGES=1', 'USE_SILHOUETTE=1']),
    ('b-nophotos', ['SHOW_HIGHLIGHT_IMAGES=0', 'USE_SILHOUETTE=1']),
    ('c-nosil', ['SHOW_HIGHLIGHT_IMAGES=1', 'USE_SILHOUETTE=0']),
]


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1200, 'height': 860}, user_agent=UA)
        pg = await ctx.new_page()
        await pg.add_init_script("try { localStorage.setItem('ftv-tour', '1') } catch (e) {}")
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(B + '?route=%2Flogin%2Ffamily')
        await pg.wait_for_timeout(1200)
        await pg.fill('input[name=username]', 'admin')
        await pg.fill('input[name=password]', 'admin12345')
        await pg.press('input[name=password]', 'Enter')
        await pg.wait_for_load_state('networkidle')
        for name, prefs in SCEN:
            subprocess.run(['php', '/home/claude/test/setpref.php', 'CHART_BOX_TAGS=OCCU', 'SHOW_PARENTS_AGE=1', *prefs], check=True)
            await pg.goto(B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref=I1')
            await pg.wait_for_timeout(1200)
            await pg.click('.ftv-focus')
            await pg.wait_for_timeout(900)
            await pg.screenshot(path=f'/home/claude/test/shots/pref-{name}.png', clip={'x': 0, 'y': 200, 'width': 1200, 'height': 660})
        subprocess.run(['php', '/home/claude/test/setpref.php', 'SHOW_HIGHLIGHT_IMAGES=1', 'USE_SILHOUETTE=1'], check=True)
        print('errors', errs)
        await b.close()

asyncio.run(main())

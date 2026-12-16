# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
CHART = B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref='


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1300, 'height': 860}, user_agent=UA)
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
        await pg.goto(CHART + 'I1')   # the admin account is linked to Walter (I1)
        await pg.wait_for_timeout(1400)
        for xref in ['I7', 'I11', 'I4', 'I1', 'I22', 'I3', 'I27']:
            await pg.evaluate("(x) => document.getElementById('ftv')._ftv.openPanel(x)", xref)
            await pg.wait_for_timeout(1000)
            line = await pg.evaluate("() => { const r = document.querySelector('.ftv-panel-rel'); return r ? r.innerText : '(none)'; }")
            btn = await pg.evaluate("() => { const b = document.querySelector('[data-relme]'); return b ? b.innerText.trim() : '(no button)'; }")
            print(xref, '|', line, '|', btn)
        await pg.evaluate("() => document.getElementById('ftv')._ftv.openPanel('I11')")
        await pg.wait_for_timeout(1000)
        await pg.screenshot(path='/home/claude/test/shots/reltome.png', clip={'x': 880, 'y': 200, 'width': 420, 'height': 320})
        await pg.click('[data-relme]')
        await pg.wait_for_timeout(1000)
        print('show on tree ->', await pg.inner_text('.ftv-relbar-text'), '| path cards', await pg.evaluate("() => document.querySelectorAll('.ftv-card.ftv-path').length"))
        print('errors', errs)
        await b.close()

asyncio.run(main())

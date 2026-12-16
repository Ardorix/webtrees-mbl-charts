# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'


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
        for x in ['I6', 'I1', 'I18']:   # died aged ~88; living; death date but no birth date
            await pg.goto(B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref=' + x)
            await pg.wait_for_timeout(1300)
            await pg.click('.ftv-focus')
            await pg.wait_for_timeout(1200)
            facts = await pg.eval_on_selector_all('.ftv-panel-fact', 'e => e.map(x => x.innerText.replace(/\\s+/g, " "))')
            ev = await pg.eval_on_selector_all('.ftv-events li', 'e => e.map(x => x.innerText.replace(/\\s+/g, " "))')
            print(x, facts, ev)
        await pg.goto(B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref=I6')
        await pg.wait_for_timeout(1300)
        await pg.click('.ftv-focus')
        await pg.wait_for_timeout(1200)
        await pg.screenshot(path='/home/claude/test/shots/v092-panel.png', clip={'x': 880, 'y': 200, 'width': 420, 'height': 420})
        print('errors', errs)
        await b.close()

asyncio.run(main())

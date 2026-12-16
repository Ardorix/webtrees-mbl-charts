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
        # Grace (I30) is the daughter of Gordon (I3) and his second wife Dorothy.
        await pg.goto(CHART + 'I30')
        await pg.evaluate("() => localStorage.setItem('ftv-settings', JSON.stringify({layout:'family', up:2, down:1, siblings:true, allSpouses:false, compact:true}))")
        await pg.reload(); await pg.wait_for_timeout(1400)
        badge = await pg.evaluate("() => { const c = document.querySelector('.ftv-card[data-id=\"I3\"]'); const b = c && c.querySelector('.ftv-swap'); return b ? b.innerText + ' / ' + b.title : '(none)'; }")
        print('Gordon as an ancestor, button:', badge)
        await pg.click('.ftv-card[data-id="I3"] .ftv-swap')
        await pg.wait_for_timeout(1500)
        print('after tap -> focus:', await pg.evaluate("() => document.getElementById('ftv')._ftv.focus"),
              '| spouses shown:', await pg.evaluate("() => [...document.querySelectorAll('.ftv-card')].filter(c => /Barbara|Dorothy/.test(c.innerText)).map(c => c.innerText.split(/\\s+/)[0])"),
              '| his button now:', await pg.evaluate("() => { const b = document.querySelector('.ftv-card[data-id=\"I3\"] .ftv-swap'); return b ? b.innerText : '(none)'; }"))
        await pg.screenshot(path='/home/claude/test/shots/anc-spouses.png')
        print('errors', errs)
        await b.close()

asyncio.run(main())

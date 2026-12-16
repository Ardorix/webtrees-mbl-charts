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

        async def settings(**kw):
            await pg.evaluate("kw => localStorage.setItem('ftv-settings', JSON.stringify(Object.assign({layout:'family', up:2, down:2, siblings:false, allSpouses:false, dark:false}, kw)))", kw)

        # Gordon: one spouse at a time, then all spouses
        await pg.goto(CHART + 'I3')
        await settings(allSpouses=False)
        await pg.reload(); await pg.wait_for_timeout(1300)
        print('one-at-a-time cards', await pg.eval_on_selector_all('.ftv-card', 'e=>e.map(x=>x.innerText.split("\\n").slice(0,2).join(" "))'))
        await pg.screenshot(path='/home/claude/test/shots/v14-one.png')
        await settings(allSpouses=True)
        await pg.reload(); await pg.wait_for_timeout(1300)
        print('all-spouses cards', await pg.eval_on_selector_all('.ftv-card', 'e=>e.map(x=>x.innerText.split("\\n").slice(0,2).join(" "))'))
        await pg.screenshot(path='/home/claude/test/shots/v14-all.png')

        # Michael: adopted + birth parents
        await settings(allSpouses=False, up=3)
        await pg.goto(CHART + 'I28'); await pg.wait_for_timeout(1300)
        names = lambda: pg.eval_on_selector_all('.ftv-card:not(.ftv-ghost)', 'e=>e.map(x=>x.innerText.split("\\n").slice(0,2).join(" "))')
        print('default parents', await names())
        await pg.screenshot(path='/home/claude/test/shots/v14-birth.png')
        await pg.click('.ftv-focus .ftv-parents-badge'); await pg.wait_for_timeout(1300)
        print('switched parents', await names())
        await pg.screenshot(path='/home/claude/test/shots/v14-adopted.png')
        await pg.click('.ftv-focus'); await pg.wait_for_timeout(1000)
        print('panel subheads', await pg.eval_on_selector_all('.ftv-subhead', 'e=>e.map(x=>x.innerText)'))
        await pg.screenshot(path='/home/claude/test/shots/v14-panel.png')
        # pedigree layout with the switch
        await settings(layout='pedigree-right', up=3)
        await pg.reload(); await pg.wait_for_timeout(1300)
        await pg.screenshot(path='/home/claude/test/shots/v14-ped.png')
        print('errors', errs)
        await b.close()

asyncio.run(main())

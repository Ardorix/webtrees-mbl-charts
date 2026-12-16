# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
from playwright.async_api import async_playwright
B='http://127.0.0.1:8080/index.php'
UA='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':1400,'height':900},user_agent=UA); pg=await ctx.new_page(); await pg.add_init_script("try { localStorage.setItem('ftv-tour', '1') } catch (e) {}")
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(B+'?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(1200)
        await pg.fill('input[name=username]','admin'); await pg.fill('input[name=password]','admin12345'); await pg.press('input[name=password]','Enter'); await pg.wait_for_load_state('networkidle')
        await pg.goto(B+'?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref=I1'); await pg.wait_for_timeout(1200)
        n=lambda: pg.eval_on_selector_all('.ftv-card','e=>e.length')
        print('cards', await n(), 'ups', await pg.eval_on_selector_all('.ftv-more-up','e=>e.length'), 'ghosts', await pg.eval_on_selector_all('.ftv-ghost','e=>e.length'))
        # set ancestors to 2 and expand up on a frontier
        await pg.click('.ftv-tools .ftv-gear'); await pg.select_option('select[data-k=up]','2'); await pg.wait_for_timeout(900)
        print('after up=2 cards', await n(), 'ups', await pg.eval_on_selector_all('.ftv-more-up','e=>e.length'))
        await pg.mouse.click(5,600)
        await pg.eval_on_selector('.ftv-more-up', 'e=>e.click()'); await pg.wait_for_timeout(1200)
        print('after expand cards', await n())
        await pg.click('.ftv-btn >> nth=1'); await pg.wait_for_timeout(600)
        await pg.screenshot(path='/home/claude/test/shots/fit.png')
        await pg.fill('.ftv-search-input','honora'); await pg.wait_for_timeout(800)
        print('results', await pg.eval_on_selector_all('.ftv-sr','e=>e.map(x=>x.innerText.replace(/\\n/g," "))'))
        await pg.click('.ftv-sr >> nth=0'); await pg.wait_for_timeout(1500)
        print('url', pg.url[-40:], 'focus', await pg.inner_text('.ftv-focus'))
        await pg.go_back(); await pg.wait_for_timeout(1500)
        print('back focus', (await pg.inner_text('.ftv-focus')).replace('\n',' '))
        await pg.click('.ftv-tools .ftv-gear'); await pg.check('input[data-k=dark]'); await pg.mouse.click(5,600); await pg.wait_for_timeout(400)
        await pg.screenshot(path='/home/claude/test/shots/dark.png')
        print('errors', errs)
        await b.close()
asyncio.run(main())

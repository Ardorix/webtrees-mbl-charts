# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
CHART = B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref='
SIZE = "() => { const c = document.querySelector('.ftv-focus'); const r = c.getBoundingClientRect(); return [c.offsetWidth, c.offsetHeight, 'on screen', Math.round(r.width), document.getElementById('ftv').classList.contains('ftv-detailed') ? 'detailed' : 'compact', document.querySelectorAll('.ftv-dl').length]; }"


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
        for theme in ['webtrees']:
            await pg.evaluate("""async (th) => { const t = document.querySelector('meta[name=csrf]').content;
                await fetch('index.php?route=' + encodeURIComponent('/theme/' + th), {method: 'POST', headers: {'X-CSRF-TOKEN': t}, credentials: 'same-origin'}); }""", theme)
            await pg.goto(CHART + 'I1')
            await pg.evaluate("() => localStorage.removeItem('ftv-settings')")
            await pg.reload(); await pg.wait_for_timeout(1300)
            print(theme, 'default', await pg.evaluate(SIZE))
            await pg.click('.ftv-tools .ftv-gear')
            await pg.uncheck('input[data-k=compact]'); await pg.wait_for_timeout(900)
            print(theme, 'compact off (detailed)', await pg.evaluate(SIZE))
            await pg.mouse.click(5, 700); await pg.click('.ftv-btn >> nth=1'); await pg.wait_for_timeout(700)
            await pg.screenshot(path='/home/claude/test/shots/v09-detailed.png')
            await pg.click('.ftv-tools .ftv-gear'); await pg.check('input[data-k=compact]'); await pg.wait_for_timeout(900)
            print(theme, 'compact on', await pg.evaluate(SIZE))
            await pg.evaluate("() => { const s = JSON.parse(localStorage.getItem('ftv-settings')); s.compact = false; s.layout = 'pedigree-right'; localStorage.setItem('ftv-settings', JSON.stringify(s)); }")
            await pg.reload(); await pg.wait_for_timeout(1300)
            await pg.screenshot(path='/home/claude/test/shots/v09-detailed-ped.png')
            print('ped detailed', await pg.evaluate(SIZE))
        print('errors', errs)
        await b.close()

asyncio.run(main())

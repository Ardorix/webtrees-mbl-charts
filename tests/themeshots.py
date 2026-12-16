# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
THEMES = ['webtrees', 'clouds', 'colors', 'fab', 'minimal', 'xenea']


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
        for th in THEMES:
            await pg.evaluate("""async (th) => {
                const t = document.querySelector('meta[name=csrf]').content;
                await fetch('index.php?route=' + encodeURIComponent('/theme/' + th), {method: 'POST', headers: {'X-CSRF-TOKEN': t}, credentials: 'same-origin'});
            }""", th)
            await pg.goto(B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref=I1')
            await pg.evaluate("() => localStorage.setItem('ftv-settings', JSON.stringify({layout: 'family', up: 3, down: 2, siblings: true, dark: false}))")
            await pg.reload()
            await pg.wait_for_timeout(1400)
            await pg.click('.ftv-focus')
            await pg.wait_for_timeout(700)
            vars_ = await pg.evaluate("() => ['--ftv-accent','--ftv-m','--ftv-f','--ftv-bg'].map(n => n + '=' + document.getElementById('ftv').style.getPropertyValue(n)).join(' ')")
            print(th, vars_)
            await pg.screenshot(path=f'/home/claude/test/shots/theme-{th}.png')
        await pg.evaluate("() => localStorage.setItem('ftv-settings', JSON.stringify({layout: 'family', up: 3, down: 2, siblings: true, dark: true}))")
        await pg.reload()
        await pg.wait_for_timeout(1400)
        await pg.screenshot(path='/home/claude/test/shots/theme-xenea-dark.png')
        # back to default theme
        await pg.evaluate("""async () => {
            const t = document.querySelector('meta[name=csrf]').content;
            await fetch('index.php?route=' + encodeURIComponent('/theme/webtrees'), {method: 'POST', headers: {'X-CSRF-TOKEN': t}, credentials: 'same-origin'});
        }""")
        print('errors', errs)
        await b.close()

asyncio.run(main())

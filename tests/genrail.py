# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""Generation rail, row bands and the show-another-row buttons."""
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
CHART = B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref='
RAIL = "() => [...document.querySelectorAll('.ftv-rail-item')].map(e => e.querySelector('b').innerText + ' / ' + e.querySelector('small').innerText)"
PILLS = "() => [...document.querySelectorAll('.ftv-genmore button')].map(b => b.innerText.trim() || b.getAttribute('aria-label'))"
SET = "() => { const s = document.getElementById('ftv')._ftv.settings; return 'up=' + s.up + ' down=' + s.down; }"


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, vp in [('desk', {'width': 1400, 'height': 900}), ('phone', {'width': 390, 'height': 844})]:
            ctx = await b.new_context(viewport=vp, user_agent=UA, is_mobile=name == 'phone')
            pg = await ctx.new_page()
            await pg.add_init_script("try { localStorage.setItem('ftv-tour', '1'); localStorage.setItem('ftv-settings', JSON.stringify({up: 2, down: 1, siblings: true, compact: true})) } catch (e) {}")
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(B + '?route=%2Flogin%2Ffamily')
            await pg.wait_for_timeout(800)
            await pg.fill('input[name=username]', 'admin')
            await pg.fill('input[name=password]', 'admin12345')
            await pg.press('input[name=password]', 'Enter')
            await pg.wait_for_load_state('networkidle')
            await pg.goto(CHART + 'I1')
            await pg.wait_for_timeout(1600)
            print(name, await pg.evaluate(SET), '| rail:', await pg.evaluate(RAIL))
            print(name, 'buttons:', await pg.evaluate(PILLS))
            await pg.screenshot(path=f'/tmp/gen-{name}.png')
            if name == 'desk':
                await pg.evaluate("() => document.querySelector('.ftv-genmore-add').click()")
                await pg.wait_for_timeout(1500)
                print('after show more up:', await pg.evaluate(SET), await pg.evaluate(RAIL))
                print('buttons:', await pg.evaluate(PILLS))
                await pg.screenshot(path='/tmp/gen-desk-more.png')
                await pg.evaluate("() => document.querySelector('.ftv-genmore-less').click()")
                await pg.wait_for_timeout(1500)
                print('after fewer up:', await pg.evaluate(SET))
                # Open Walter's father's siblings: they should be on the parents' row
                for lay in ['pedigree-right', 'pedigree-down']:
                    await pg.evaluate(f"() => {{ const f = document.getElementById('ftv')._ftv; f.settings.layout = '{lay}'; f.saveSettings(); f.renderSettings(); f.layout(); f.render(false); f.centerOnFocus(false); }}")
                    await pg.wait_for_timeout(900)
                    print(lay, '| rail:', await pg.evaluate(RAIL), '| buttons:', await pg.evaluate(PILLS))
                    await pg.screenshot(path=f'/tmp/gen-{lay}.png')
                await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; f.settings.layout = 'family'; f.saveSettings(); }")
            print(name, 'errors', errs)
            await ctx.close()
        await b.close()

asyncio.run(main())

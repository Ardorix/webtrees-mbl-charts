# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""Narrow screens: search is an icon that expands to the full bar; the tools fold into a ⋯ menu."""
import asyncio
from playwright.async_api import async_playwright
B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, vp in [('phone', {'width': 390, 'height': 844}), ('desk', {'width': 1400, 'height': 900})]:
            ctx = await b.new_context(viewport=vp, user_agent=UA, is_mobile=name == 'phone', has_touch=name == 'phone', device_scale_factor=2)
            pg = await ctx.new_page()
            await pg.add_init_script("try { localStorage.setItem('ftv-tour', '1') } catch (e) {}")
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(B + '?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(800)
            await pg.fill('input[name=username]', 'admin'); await pg.fill('input[name=password]', 'admin12345'); await pg.press('input[name=password]', 'Enter')
            await pg.wait_for_load_state('networkidle')
            await pg.goto(B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref=I1'); await pg.wait_for_timeout(1500)
            vis = await pg.evaluate("() => [...document.querySelectorAll('.ftv-tools > *')].filter(e => getComputedStyle(e).display !== 'none').map(e => e.getAttribute('aria-label') || e.className)")
            over = await pg.evaluate("() => { const t = document.querySelector('.ftv-tools').getBoundingClientRect(), r = document.getElementById('ftv').getBoundingClientRect(); return Math.round(t.right - r.right); }")
            print(name, '| toolbar shows:', vis, '| sticks out past the right edge by', over, 'px')
            if name == 'phone':
                await pg.screenshot(path='/mnt/user-data/outputs/phone-toolbar-1.png', clip={'x': 0, 'y': 0, 'width': 390, 'height': 420})
                await pg.click('.ftv-search'); await pg.wait_for_timeout(250)
                w = await pg.evaluate("() => Math.round(document.querySelector('.ftv-search-input').getBoundingClientRect().width)")
                await pg.keyboard.type('Whitford'); await pg.wait_for_timeout(900)
                n = await pg.evaluate("() => document.querySelectorAll('.ftv-sr').length")
                print('  search tapped: input is', w, 'px wide;', n, 'results for "Whitford"')
                await pg.screenshot(path='/mnt/user-data/outputs/phone-toolbar-2-search.png', clip={'x': 0, 'y': 0, 'width': 390, 'height': 420})
                await pg.click('.ftv-sr >> nth=0'); await pg.wait_for_timeout(1500)
                print('  picked a result: still searching?', await pg.evaluate("() => document.getElementById('ftv').classList.contains('ftv-searching')"))
                await pg.click('.ftv-more-tools'); await pg.wait_for_timeout(250)
                items = await pg.evaluate("() => [...document.querySelectorAll('.ftv-toolmenu-item')].map(i => i.innerText)")
                print('  ⋯ menu:', items)
                await pg.screenshot(path='/mnt/user-data/outputs/phone-toolbar-3-menu.png', clip={'x': 0, 'y': 0, 'width': 390, 'height': 520})
                await pg.click('.ftv-toolmenu-item >> text=Preferences'); await pg.wait_for_timeout(300)
                print('  Preferences from the menu opens settings:', await pg.evaluate("() => !document.querySelector('.ftv-settings').hidden"), '| menu closed:', await pg.evaluate("() => document.querySelector('.ftv-toolmenu').hidden"))
            print(name, 'errors', errs)
            await ctx.close()
        await b.close()

asyncio.run(main())

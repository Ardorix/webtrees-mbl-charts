# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
UAM = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
CHART = B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref=I1'


async def run(p, name, vw, vh, mobile):
    b = await p.chromium.launch()
    ctx = await b.new_context(viewport={'width': vw, 'height': vh}, user_agent=UAM if mobile else UA, is_mobile=mobile, has_touch=mobile, device_scale_factor=2 if mobile else 1)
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
    await pg.goto(CHART)
    await pg.evaluate("() => localStorage.setItem('ftv-settings', JSON.stringify({layout:'family', up:3, down:1, siblings:true, compact:true, gaps:false}))")
    await pg.reload(); await pg.wait_for_timeout(1400)
    print(name, 'off: badges', await pg.evaluate("() => document.querySelectorAll('.ftv-gapcount').length"), '| legend', await pg.evaluate("() => document.querySelectorAll('.ftv-gaps-legend').length"))
    # turn on with the toolbar button
    await pg.evaluate("() => document.querySelector('.ftv-tools .ftv-btn[aria-label=\"Research gaps\"]').click()")
    await pg.wait_for_timeout(700)
    counts = await pg.evaluate("() => ({ g0: document.querySelectorAll('.ftv-card.ftv-g0').length, g1: document.querySelectorAll('.ftv-card.ftv-g1').length, g2: document.querySelectorAll('.ftv-card.ftv-g2').length })")
    tip = await pg.evaluate("() => { const b = document.querySelector('.ftv-card[data-id=\"I8\"] .ftv-gapcount'); return b ? b.title : '(none)'; }")
    print(name, 'on:', counts, '| Frederick Otto badge:', tip, '| legend', await pg.evaluate("() => document.querySelectorAll('.ftv-gaps-legend').length"))
    await pg.evaluate("() => document.getElementById('ftv')._ftv.fit(false)")
    await pg.wait_for_timeout(300)
    await pg.screenshot(path=f'/home/claude/test/shots/gaps-{name}.png')
    await pg.evaluate("() => document.getElementById('ftv')._ftv.openPanel('I22')")
    await pg.wait_for_timeout(1100)
    print(name, 'panel gaps:', await pg.eval_on_selector_all('.ftv-gaplist span', 'e => e.map(x => x.innerText)'))
    await pg.reload(); await pg.wait_for_timeout(1300)
    print(name, 'remembered after reload:', await pg.evaluate("() => document.getElementById('ftv').classList.contains('ftv-gaps-on')"))
    print(name, 'errors', errs)
    await b.close()


async def main():
    async with async_playwright() as p:
        await run(p, 'desk', 1400, 900, False)
        await run(p, 'phone', 390, 844, True)

asyncio.run(main())

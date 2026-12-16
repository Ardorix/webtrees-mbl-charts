# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
import asyncio, json
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
UAM = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'


async def login(pg):
    await pg.goto(B + '?route=%2Flogin%2Ffamily')
    await pg.wait_for_timeout(1200)
    await pg.fill('input[name=username]', 'admin')
    await pg.fill('input[name=password]', 'admin12345')
    await pg.press('input[name=password]', 'Enter')
    await pg.wait_for_load_state('networkidle')


async def run(p, name, vw, vh, mobile, layouts):
    b = await p.chromium.launch()
    ctx = await b.new_context(viewport={'width': vw, 'height': vh}, user_agent=UAM if mobile else UA, is_mobile=mobile, has_touch=mobile, device_scale_factor=2 if mobile else 1)
    pg = await ctx.new_page()
    await pg.add_init_script("try { localStorage.setItem('ftv-tour', '1') } catch (e) {}")
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await login(pg)
    for lay in layouts:
        await pg.goto(B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref=I1')
        await pg.evaluate("l => { const s = JSON.parse(localStorage.getItem('ftv-settings') || '{}'); s.layout = l; s.up = 4; localStorage.setItem('ftv-settings', JSON.stringify(s)); }", lay)
        await pg.reload()
        await pg.wait_for_timeout(1500)
        await pg.screenshot(path=f'/home/claude/test/shots/ped-{name}-{lay}.png')
        info = await pg.evaluate("() => ({cards: document.querySelectorAll('.ftv-card').length, wide: document.querySelectorAll('.ftv-wide').length, more: document.querySelectorAll('.ftv-more').length})")
        print(name, lay, info)
    # switch via the settings menu, then use "fit"
    await pg.evaluate("() => { const s = JSON.parse(localStorage.getItem('ftv-settings')); s.layout = 'family'; localStorage.setItem('ftv-settings', JSON.stringify(s)); }")
    await pg.reload()
    await pg.wait_for_timeout(1200)
    await pg.evaluate("() => document.querySelector('.ftv-tools .ftv-gear').click()")
    await pg.select_option('select[data-k=layout]', 'pedigree-right')
    await pg.wait_for_timeout(1200)
    print(name, 'switched', await pg.evaluate("() => document.querySelectorAll('.ftv-wide').length"))
    await pg.evaluate("() => document.querySelectorAll('.ftv-tools .ftv-btn')[1].click()")
    await pg.wait_for_timeout(700)
    await pg.screenshot(path=f'/home/claude/test/shots/ped-{name}-fit.png')
    print(name, 'errors', errs)
    await b.close()


async def main():
    async with async_playwright() as p:
        await run(p, 'desk', 1300, 860, False, ['pedigree-right', 'pedigree-left', 'pedigree-up', 'pedigree-down'])
        await run(p, 'phone', 390, 844, True, ['pedigree-right'])

asyncio.run(main())

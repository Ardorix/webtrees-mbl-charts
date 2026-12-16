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
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(CHART)          # signed out: a visitor's first time
    await pg.wait_for_timeout(1800)
    shown = await pg.evaluate("() => !!document.querySelector('.ftv-tour.on')")
    rows = await pg.eval_on_selector_all('.ftv-tour li', 'e => e.map(x => x.innerText)')
    await pg.screenshot(path=f'/home/claude/test/shots/tour-{name}.png')
    guide = await pg.get_attribute('.ftv-tour-link', 'href')
    await pg.click('.ftv-tour [data-go]')
    await pg.wait_for_timeout(500)
    await pg.reload(); await pg.wait_for_timeout(1500)
    again = await pg.evaluate("() => !!document.querySelector('.ftv-tour')")
    if await pg.evaluate("() => document.getElementById('ftv').classList.contains('ftv-narrow')"):
        await pg.click('.ftv-more-tools'); await pg.wait_for_timeout(200)
        await pg.click('.ftv-toolmenu-item >> nth=4')   # Help, from the ⋯ menu on phones
    else:
        await pg.click('.ftv-tools .ftv-help')
    await pg.wait_for_timeout(500)
    reopened = await pg.evaluate("() => !!document.querySelector('.ftv-tour.on')")
    r = await ctx.request.get(guide)
    print(name, '| first visit shows tour:', shown, '| after closing, shows again on reload:', again, '| ? reopens:', reopened)
    print('   rows:', rows)
    print('   guide link:', r.status, r.headers.get('content-type'), len(await r.text()), 'bytes')
    print('   errors', errs)
    await b.close()


async def main():
    async with async_playwright() as p:
        await run(p, 'desk', 1300, 860, False)
        await run(p, 'phone', 390, 844, True)

asyncio.run(main())

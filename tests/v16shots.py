# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
UAM = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'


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
    await pg.evaluate("() => localStorage.removeItem('ftv-settings')")
    await pg.goto(B + '?route=%2Ftree%2Ffamily%2Findividual%2FI1')
    await pg.wait_for_timeout(1000)
    tabs = await pg.eval_on_selector_all('[role=tab], .nav-link', 'e => e.map(x => x.innerText.trim()).filter(Boolean)')
    print(name, 'tabs', tabs)
    await pg.click('a[role=tab][href="#_mbl-charts_"]')
    await pg.wait_for_timeout(1500)
    el = await pg.query_selector('.ftv-embed')
    await el.scroll_into_view_if_needed()
    await pg.wait_for_timeout(500)
    print(name, 'embed cards', await pg.evaluate("() => document.querySelectorAll('.ftv-embed .ftv-card').length"),
          'focus visible', await pg.evaluate("() => { const f = document.querySelector('.ftv-embed .ftv-focus').getBoundingClientRect(); const v = document.querySelector('.ftv-embed .ftv-vp').getBoundingClientRect(); return f.left >= v.left && f.right <= v.right && f.top >= v.top && f.bottom <= v.bottom; }"))
    await el.screenshot(path=f'/home/claude/test/shots/v16-tab-{name}.png')
    await pg.click('.ftv-embed .ftv-focus')
    await pg.wait_for_timeout(1300)
    print(name, 'chart links', await pg.eval_on_selector_all('.ftv-embed .ftv-chip', 'e => e.map(x => x.innerText)'))
    await el.screenshot(path=f'/home/claude/test/shots/v16-panel-{name}.png')
    url0 = pg.url
    await pg.click('.ftv-embed .ftv-tools .ftv-btn >> text=""', timeout=1000) if False else None
    print(name, 'url unchanged', pg.url == url0, 'errors', errs)
    await b.close()


async def main():
    async with async_playwright() as p:
        await run(p, 'desk', 1300, 900, False)
        await run(p, 'phone', 390, 844, True)

asyncio.run(main())

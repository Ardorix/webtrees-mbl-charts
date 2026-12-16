# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
UAM = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
CHART = B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref='


async def touch(cdp, kind, x, y):
    pts = [] if kind == 'touchEnd' else [{'x': x, 'y': y}]
    await cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': pts})


async def center_of(pg, xref):
    return await pg.evaluate("(x) => { const r = document.querySelector('.ftv-card[data-id=\"' + x + '\"]').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", xref)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, user_agent=UAM, is_mobile=True, has_touch=True, device_scale_factor=2)
        pg = await ctx.new_page()
        await pg.add_init_script("try { localStorage.setItem('ftv-tour', '1') } catch (e) {}")
        cdp = await ctx.new_cdp_session(pg)
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(B + '?route=%2Flogin%2Ffamily')
        await pg.wait_for_timeout(1200)
        await pg.fill('input[name=username]', 'admin')
        await pg.fill('input[name=password]', 'admin12345')
        await pg.press('input[name=password]', 'Enter')
        await pg.wait_for_load_state('networkidle')
        await pg.goto(CHART + 'I4')
        await pg.evaluate("() => localStorage.setItem('ftv-settings', JSON.stringify({layout:'family', up:2, down:1, siblings:false, compact:true}))")
        await pg.reload(); await pg.wait_for_timeout(1600)
        await pg.evaluate("() => { const t = document.querySelector('.ftv-tips'); if (t) t.remove(); }")
        await pg.evaluate("() => document.getElementById('ftv')._ftv.fit(false)")
        await pg.wait_for_timeout(300)

        # 1. quick drag on a card = pan
        a = await center_of(pg, 'I4')
        x0 = await pg.evaluate("() => document.getElementById('ftv')._ftv.view.x")
        await touch(cdp, 'touchStart', *a)
        for i in range(1, 6):
            await touch(cdp, 'touchMove', a[0] + i * 12, a[1])
            await pg.wait_for_timeout(16)
        await touch(cdp, 'touchEnd', 0, 0)
        await pg.wait_for_timeout(300)
        x1 = await pg.evaluate("() => document.getElementById('ftv')._ftv.view.x")
        print('quick drag pans by', round(x1 - x0), '| banner on?', await pg.evaluate("() => document.querySelector('.ftv-relbar').classList.contains('on')"))

        # 2. long-press Dennis Wayne, then drag onto Agnes Louise (I7)
        a = await center_of(pg, 'I4')
        c = await center_of(pg, 'I7')
        await touch(cdp, 'touchStart', *a)
        await pg.wait_for_timeout(650)
        ghost_on = await pg.evaluate("() => document.querySelector('.ftv-relghost').classList.contains('on')")
        for i in range(1, 11):
            await touch(cdp, 'touchMove', a[0] + (c[0] - a[0]) * i / 10, a[1] + (c[1] - a[1]) * i / 10)
            await pg.wait_for_timeout(20)
        ghost = await pg.inner_text('.ftv-relghost')
        await touch(cdp, 'touchEnd', 0, 0)
        await pg.wait_for_timeout(1300)
        print('after hold: ghost shown?', ghost_on, '| ghost text:', ghost)
        print('banner:', await pg.evaluate("() => { const t = document.querySelector('.ftv-relbar-text'); return t ? t.innerText : '(none)'; }"))
        print('panel opened by mistake?', await pg.evaluate("() => document.querySelector('.ftv-panel').classList.contains('open')"))
        await pg.screenshot(path='/home/claude/test/shots/longpress.png')
        # 3. a plain tap still opens the profile
        await pg.evaluate("() => document.getElementById('ftv')._ftv.clearRel()")
        a = await center_of(pg, 'I1')
        await touch(cdp, 'touchStart', *a); await pg.wait_for_timeout(80); await touch(cdp, 'touchEnd', 0, 0)
        await pg.wait_for_timeout(900)
        print('tap opens panel?', await pg.evaluate("() => document.querySelector('.ftv-panel').classList.contains('open')"))
        print('errors', errs)
        await b.close()

asyncio.run(main())

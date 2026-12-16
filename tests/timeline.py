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
    await pg.evaluate("() => localStorage.setItem('ftv-settings', JSON.stringify({layout:'family', up:3, down:1, siblings:true, compact:true, view:'tree', events:true}))")
    await pg.reload(); await pg.wait_for_timeout(1400)
    await pg.click('.ftv-vs[data-view="timeline"]')
    await pg.wait_for_timeout(900)
    info = await pg.evaluate("""() => ({
        rows: document.querySelectorAll('.ftv-tl-row').length,
        gens: [...document.querySelectorAll('.ftv-tl-gen')].map(g => g.innerText),
        bars: document.querySelectorAll('.ftv-tl-bar').length,
        marriages: document.querySelectorAll('.ftv-tl-marr').length,
        kids: document.querySelectorAll('.ftv-tl-kid').length,
        bands: [...document.querySelectorAll('.ftv-tl-band')].map(b => b.innerText).slice(0, 6),
        treeHidden: getComputedStyle(document.querySelector('.ftv-vp')).display === 'none',
    })""")
    print(name, info)
    # hover a year: ages appear
    if not mobile:
        body = await pg.evaluate("() => { const r = document.querySelector('.ftv-tl-body').getBoundingClientRect(); return [r.left, r.top]; }")
        meta = await pg.evaluate("() => { const m = document.getElementById('ftv')._ftv.tlMeta; const sc = document.getElementById('ftv')._ftv.tlScroll; return [m.y0, m.k, m.nameW, sc.scrollLeft]; }")
        xpos = body[0] + meta[2] + (1950 - meta[0]) * meta[1] - meta[3]
        await pg.mouse.move(xpos, body[1] + 120)
        await pg.wait_for_timeout(200)
        ages = await pg.evaluate("() => [...document.querySelectorAll('.ftv-tl-row')].map(r => r.querySelector('.ftv-tl-nm').innerText + '=' + r.querySelector('.ftv-tl-age').innerText).filter(x => !x.endsWith('='))")
        print(name, 'cursor year', await pg.inner_text('.ftv-tl-cursor span'), 'ages:', ages[:8])
    await pg.screenshot(path=f'/home/claude/test/shots/timeline-{name}.png')
    # tap a name -> profile panel
    await pg.evaluate("() => document.querySelector('.ftv-tl-row[data-id=\"I7\"] .ftv-tl-name').click()")
    await pg.wait_for_timeout(1100)
    print(name, 'panel opens for', await pg.inner_text('.ftv-panel h3'))
    # zoom in, then back to tree, then link with ?view=timeline
    k0 = await pg.evaluate("() => document.getElementById('ftv')._ftv.tlK")
    await pg.evaluate("() => document.getElementById('ftv')._ftv.tlZoom(1.3)")
    k1 = await pg.evaluate("() => document.getElementById('ftv')._ftv.tlK")
    print(name, 'zoom', round(k0, 2), '->', round(k1, 2))
    await pg.evaluate("() => document.getElementById('ftv')._ftv.closePanel()")
    await pg.click('.ftv-vs[data-view="tree"]'); await pg.wait_for_timeout(800)
    print(name, 'back to tree: cards', await pg.evaluate("() => document.querySelectorAll('.ftv-card').length"), 'timeline hidden', await pg.evaluate("() => getComputedStyle(document.querySelector('.ftv-tl')).display === 'none'"))
    await pg.goto(CHART + '&view=timeline'); await pg.wait_for_timeout(1400)
    print(name, 'link ?view=timeline opens timeline:', await pg.evaluate("() => document.getElementById('ftv').classList.contains('ftv-view-tl')"))
    # relationship to me highlights rows
    await pg.evaluate("() => document.getElementById('ftv')._ftv.relate('I1', 'I11')")
    await pg.wait_for_timeout(1000)
    print(name, 'relationship rows lit:', await pg.evaluate("() => [...document.querySelectorAll('.ftv-tl-row.path .ftv-tl-nm')].map(n => n.innerText)"))
    print(name, 'errors', errs)
    await b.close()


async def main():
    async with async_playwright() as p:
        await run(p, 'desk', 1400, 900, False)
        await run(p, 'phone', 390, 844, True)

asyncio.run(main())

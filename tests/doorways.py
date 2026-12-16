# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""Every card is a doorway: re-center arrows for people whose family isn't on the tree, and the Back chip."""
import asyncio
from playwright.async_api import async_playwright
B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
DOORS = "() => [...document.querySelectorAll('.ftv-more-recenter')].map(b => b.getAttribute('aria-label'))"


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, vp in [('desk', {'width': 1400, 'height': 900}), ('phone', {'width': 390, 'height': 844})]:
            ctx = await b.new_context(viewport=vp, user_agent=UA, is_mobile=name == 'phone')
            pg = await ctx.new_page()
            await pg.add_init_script("try { localStorage.setItem('ftv-tour', '1'); localStorage.setItem('ftv-settings', JSON.stringify({up: 2, down: 2, siblings: true, compact: true})) } catch (e) {}")
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(B + '?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(800)
            await pg.fill('input[name=username]', 'admin'); await pg.fill('input[name=password]', 'admin12345'); await pg.press('input[name=password]', 'Enter')
            await pg.wait_for_load_state('networkidle')
            await pg.goto(B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref=I1'); await pg.wait_for_timeout(1600)
            doors = await pg.evaluate(DOORS)
            print(name, 'doorways on Walter:', doors)
            # Center on great-grandfather James Whitford: his son Bartholomew's wife Honora Dunleavy married in,
            # and her parents are in the tree.
            await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; f.settings.up = 3; return f.setFocus(f.focus, false); }"); await pg.wait_for_timeout(1500)
            jl = await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; return Object.values(f.people).find(p => p.name === 'James Whitford').id; }")
            await pg.evaluate("(x) => document.getElementById('ftv')._ftv.setFocus(x)", jl); await pg.wait_for_timeout(1600)
            doors = await pg.evaluate(DOORS)
            print(name, 'doorways on James Whitford:', doors)
            if name == 'desk':
                await pg.screenshot(path='/tmp/doors.png')
                # open sibling groups too, then count again (cousins' spouses etc.)
                for i in range(6):
                    await pg.evaluate("() => { const s = document.querySelector('.ftv-sibs:not(.open)'); if (s) s.click(); }"); await pg.wait_for_timeout(1100)
                print('with relatives open:', len(await pg.evaluate(DOORS)), 'doorways')
                target = await pg.evaluate("() => { const b = [...document.querySelectorAll('.ftv-more-recenter')].find(x => /parents/.test(x.getAttribute('aria-label'))); if (!b) return null; const id = b.getAttribute('aria-label'); const r = b.getBoundingClientRect(); return {label: id, x: r.x + r.width / 2, y: r.y + r.height / 2}; }")
                if target:
                    who = target['label'].replace('Show ', '').split('’s')[0]
                    before = await pg.evaluate(f"() => {{ const f = document.getElementById('ftv')._ftv; const n = [...document.querySelectorAll('.ftv-layer .ftv-card[data-id]')].find(c => c.innerText.replace(/\\s+/g, ' ').includes({who.split()[0]!r})); return n ? n.getBoundingClientRect().left : null; }}")
                    await pg.evaluate("(l) => [...document.querySelectorAll('.ftv-more-recenter')].find(x => x.getAttribute('aria-label') === l).click()", target['label'])
                    await pg.wait_for_timeout(1700)
                    f = await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; return f.people[f.focus].name; }")
                    print('clicked:', target['label'], '-> centered on', f)
                    await pg.screenshot(path='/tmp/doors-after.png')
                    # The browser's Back returns to the previous center.
                    await pg.go_back(); await pg.wait_for_timeout(1700)
                    f2 = await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; return f.people[f.focus].name; }")
                    print('after browser Back:', f2)
                    assert f2 != f, 'browser Back returns to the previous center'
            print(name, 'errors', errs)
            await ctx.close()
        await b.close()

asyncio.run(main())

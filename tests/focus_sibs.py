# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""The center person's own brothers-and-sisters button, with the Siblings setting off and on."""
import asyncio
from playwright.async_api import async_playwright
B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
ROW = "() => { const f = document.getElementById('ftv')._ftv; return f.nodes.filter(n => n.type === 'person' && n.y === 0).map(n => f.people[n.id].name); }"
BTN = "() => { const f = document.getElementById('ftv')._ftv; const b = f.buttons.find(x => x.focusRow); return b ? (b.open ? 'open' : 'closed') + ' (' + b.count + ')' : 'none'; }"


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for sib in [False, True]:
            pg = await (await b.new_context(viewport={'width': 1400, 'height': 900}, user_agent=UA)).new_page()
            await pg.add_init_script("try { localStorage.setItem('ftv-tour', '1'); localStorage.setItem('ftv-settings', JSON.stringify({up: 2, down: 1, siblings: %s, compact: true})) } catch (e) {}" % ('true' if sib else 'false'))
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(B + '?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(800)
            await pg.fill('input[name=username]', 'admin'); await pg.fill('input[name=password]', 'admin12345'); await pg.press('input[name=password]', 'Enter')
            await pg.wait_for_load_state('networkidle')
            await pg.goto(B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref=I1'); await pg.wait_for_timeout(1500)
            print('Siblings setting', sib, '| row:', await pg.evaluate(ROW), '| button:', await pg.evaluate(BTN))
            await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; const b = f.buttons.find(x => x.focusRow); return f.expand(b); }"); await pg.wait_for_timeout(1300)
            print('  after tapping it | row:', await pg.evaluate(ROW), '| button:', await pg.evaluate(BTN))
            if not sib:
                await pg.screenshot(path='/tmp/focussibs.png')
                # A woman in the center, with her husband on her left: the button must not hide under his card.
                me = await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; return Object.values(f.people).find(p => p.name === 'Agnes Louise Whitford').id; }")
                await pg.evaluate("(x) => document.getElementById('ftv')._ftv.setFocus(x)", me); await pg.wait_for_timeout(1600)
                vis = await pg.evaluate("() => { const b = [...document.querySelectorAll('.ftv-sibs')].find(e => { const f = document.getElementById('ftv')._ftv; const r = e.getBoundingClientRect(); return true; }); const f = document.getElementById('ftv')._ftv; const btn = f.buttons.find(x => x.focusRow); if (!btn) return 'no button'; const els = [...document.querySelectorAll('.ftv-sibs')]; const e = els.find(el => Math.abs(parseFloat(el.style.transform.split('(')[1]) - btn.x) < 1); if (!e) return 'not drawn'; const r = e.getBoundingClientRect(); const top = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return (top && top.closest('.ftv-sibs') === e) ? 'visible, ' + (btn.x > 0 ? 'right side' : 'left side') : 'hidden under ' + (top ? top.className : '?'); }")
                print('  Agnes Louise in the center: sibling button', vis)
            print('  errors', errs)
        await b.close()

asyncio.run(main())

# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""With spouses hidden, the center person's ⚭ badge opens their spouse and then turns into
⚭ − to close it again, the same as on every other card."""
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
CH = B + '?route=%2Fmodule%2F_mbl-charts_%2Fchart%2Ffamily&xref='
STATE = """() => { const f = document.getElementById('ftv')._ftv; const c = document.querySelector('.ftv-card[data-id="I1"] .ftv-swap');
  return { badge: c ? c.textContent : null, wife: !!f.nodeFor('I2') }; }"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await (await b.new_context(viewport={'width': 1300, 'height': 900})).new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script("try{localStorage.setItem('ftv-tour','1')}catch(e){}")
        await pg.goto(B + '?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(600)
        await pg.fill('input[name=username]', 'admin'); await pg.fill('input[name=password]', 'admin12345')
        await pg.press('input[name=password]', 'Enter'); await pg.wait_for_load_state('networkidle')
        await pg.goto(CH + 'I1'); await pg.wait_for_timeout(600)
        await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; Object.assign(f.settings, { spouses: 'none', layout: 'family', view: 'tree' }); f.saveSettings(); }")
        await pg.goto(CH + 'I1'); await pg.wait_for_timeout(1300)
        s0 = await pg.evaluate(STATE)
        print('hidden:', s0)
        assert s0 == {'badge': '1', 'wife': False}, 'center shows ⚭ 1 and no spouse'
        await pg.click('.ftv-card[data-id="I1"] .ftv-swap'); await pg.wait_for_timeout(1000)
        s1 = await pg.evaluate(STATE)
        print('opened:', s1)
        assert s1 == {'badge': '−', 'wife': True}, 'spouse shown, badge turns into ⚭ −'
        await pg.click('.ftv-card[data-id="I1"] .ftv-swap'); await pg.wait_for_timeout(1000)
        s2 = await pg.evaluate(STATE)
        print('closed:', s2)
        assert s2 == s0, 'closing it hides the spouse again'
        assert not errs, errs
        await b.close()

asyncio.run(main())

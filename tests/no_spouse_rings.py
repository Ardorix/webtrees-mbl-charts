# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""The ⚭ badge counts marriages with a spouse to show. A father whose only family has
children but no partner recorded gets no rings; his children still show."""
import asyncio, subprocess, os
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
B = 'http://127.0.0.1:8080/index.php'
CH = B + '?route=%2Fmodule%2F_mbl-charts_%2Fchart%2Ffamily&xref='
STATE = """() => { const f = document.getElementById('ftv')._ftv; const c = document.querySelector('.ftv-card[data-id="I1"]');
  return { badge: c && c.querySelector('.ftv-swap') ? c.querySelector('.ftv-swap').textContent : null,
           nsp: f.people.I1.nsp, kids: ['I4', 'I5'].every((k) => !!f.nodeFor(k)) }; }"""

def helper(*a):
    subprocess.run(['php', os.path.join(HERE, 'testuser.php'), *a], check=True)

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
        await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; Object.assign(f.settings, { spouses: 'none', layout: 'family', view: 'tree', down: 1 }); f.saveSettings(); }")
        await pg.goto(CH + 'I1'); await pg.wait_for_timeout(1300)
        s = await pg.evaluate(STATE)
        print('with his wife:', s)
        assert s == {'badge': '1', 'nsp': 1, 'kids': True}
        helper('nowife', 'on')
        try:
            await pg.goto(CH + 'I1'); await pg.wait_for_timeout(1300)
            s = await pg.evaluate(STATE)
            print('no partner recorded:', s)
            assert s == {'badge': None, 'nsp': 0, 'kids': True}, 'no rings, children still shown'
            await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; f.settings.spouses = 'all'; f.saveSettings(); }")
            await pg.goto(CH + 'I1'); await pg.wait_for_timeout(1300)
            s = await pg.evaluate(STATE)
            print('spouses shown:', s)
            assert s == {'badge': None, 'nsp': 0, 'kids': True}, 'still no rings with spouses on'
        finally:
            helper('nowife', 'off')
        assert not errs, errs
        await b.close()

asyncio.run(main())

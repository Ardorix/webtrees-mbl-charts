# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""Names, places and facts can hold quotes, ampersands and even markup. The chart must show
them as plain text everywhere (cards, profile panel, search, relationship banner, timeline)
and never run or render anything in them. Puts hostile text into one test person (I8) and
puts the record back afterwards."""
import asyncio, subprocess, os
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
B = 'http://127.0.0.1:8080/index.php'
CH = B + '?route=%2Fmodule%2F_mbl-charts_%2Fchart%2Ffamily&xref='

def helper(*a):
    subprocess.run(['php', os.path.join(HERE, 'testuser.php'), *a], check=True)

SAFE = """() => ({
  ran: window.__mblXss || 0,
  img: document.querySelectorAll('#ftv img[src="x"], #ftv img[src$="/x"]').length,
  script: [...document.querySelectorAll('#ftv script')].length,
  bold: document.querySelectorAll('#ftv b[onmouseover]').length,
})"""

async def check(pg, where):
    r = await pg.evaluate(SAFE)
    print(where, r)
    assert r == {'ran': 0, 'img': 0, 'script': 0, 'bold': 0}, f'markup was rendered or run ({where})'

async def main():
    helper('hostile', 'on')
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            pg = await (await b.new_context(viewport={'width': 1300, 'height': 900})).new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.add_init_script("try{localStorage.setItem('ftv-tour','1')}catch(e){}")
            await pg.goto(B + '?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(600)
            await pg.fill('input[name=username]', 'admin'); await pg.fill('input[name=password]', 'admin12345')
            await pg.press('input[name=password]', 'Enter'); await pg.wait_for_load_state('networkidle')
            await pg.goto(CH + 'I8'); await pg.wait_for_timeout(600)
            await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; f.settings.compact = false; f.settings.layout = 'family'; f.saveSettings(); }")
            await pg.goto(CH + 'I8'); await pg.wait_for_timeout(1500)
            await check(pg, 'cards')
            card = await pg.evaluate("() => document.querySelector('.ftv-card[data-id=\"I8\"]').innerText")
            print('card text:', ' | '.join(card.split('\n')))
            assert "O'Neill" in card or 'Neill' in card, 'name shown'
            assert '&amp;' not in card and '&#039;' not in card, 'no HTML entities on the card'

            await pg.evaluate("() => document.getElementById('ftv')._ftv.openPanel('I8')"); await pg.wait_for_timeout(1200)
            await check(pg, 'panel')
            panel = await pg.evaluate("() => document.querySelector('.ftv-panel').innerText")
            assert "St. John's" in panel, 'birthplace shown with its apostrophe'
            assert '&amp;' not in panel and '&#039;' not in panel and '&quot;' not in panel, 'no HTML entities in the panel'

            await pg.evaluate("async () => { await document.getElementById('ftv')._ftv.relate('I8', 'I5'); }"); await pg.wait_for_timeout(1500)
            await check(pg, 'relationship banner')
            bar = await pg.evaluate("() => document.querySelector('.ftv-relbar-text').innerText")
            print('banner:', bar)
            assert '&#039;' not in bar and '&amp;' not in bar and '&quot;' not in bar, 'no HTML entities in the banner'

            await pg.evaluate("() => document.getElementById('ftv')._ftv.clearRel()")
            await pg.fill('.ftv-search input', 'Fred'); await pg.wait_for_timeout(1500)
            await check(pg, 'search')

            await pg.evaluate("() => document.querySelector('.ftv-vs[data-view=\"timeline\"]').click()"); await pg.wait_for_timeout(1500)
            await check(pg, 'timeline')
            print('errors', errs)
            assert not errs, 'no script errors'
            await b.close()
    finally:
        helper('hostile', 'off')

asyncio.run(main())

# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""The children chip: a couple's hidden children are shown and hidden from the couple's
marriage label (⚭ year · count ▾ / ⚭ year ▴), never from a bare arrow on a shared line."""
import asyncio
from playwright.async_api import async_playwright
B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
CH = B + '?route=%2Fmodule%2F_mbl-charts_%2Fchart%2Ffamily&xref='
# The rings are drawn as an icon; read them back as ⚭ so the expected texts stay readable.
CHIPS = "() => [...document.querySelectorAll('.ftv-kidctl')].map(c => ((c.querySelector('.ftv-ring') ? '⚭ ' : '') + c.innerText).replace(/\\s+/g, ' ').trim())"
BARE = "() => document.querySelectorAll('.ftv-more-down:not(.ftv-kidctl), .ftv-more-collapse:not(.ftv-kidctl)').length"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await (await b.new_context(viewport={'width': 1400, 'height': 900}, user_agent=UA)).new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script("try{localStorage.setItem('ftv-tour','1');if(!sessionStorage.getItem('x')){sessionStorage.setItem('x',1);localStorage.setItem('ftv-settings',JSON.stringify({up:2,down:1,spouses:'one',compact:true}))}}catch(e){}")
        await pg.goto(B + '?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(700)
        await pg.fill('input[name=username]', 'admin'); await pg.fill('input[name=password]', 'admin12345')
        await pg.press('input[name=password]', 'Enter'); await pg.wait_for_load_state('networkidle')
        await pg.goto(CH + 'I1'); await pg.wait_for_timeout(1500)
        await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; f.expand(f.buttons.find(x => x.dir === 'sibs' && x.id === 'I7')); }")
        await pg.wait_for_timeout(1800)
        chips = await pg.evaluate(CHIPS)
        print('chips:', chips)
        assert '⚭ 1937 · 1 ▾' in chips, 'aunt and uncle (Thomas and Rose) carry year · count ▾'
        assert '⚭ 1958 ▴' in chips, "the center couple's open chip"
        assert '⚭ 1 child ▾' in chips, 'a marriage recorded without a date shows the rings and the count'
        assert await pg.evaluate(BARE) == 0, 'no bare ↓ or − buttons for children'
        await pg.evaluate("() => [...document.querySelectorAll('.ftv-kidctl')].find(c => c.innerText.includes('1937')).click()")
        await pg.wait_for_timeout(1800)
        print('after opening:', await pg.evaluate(CHIPS))
        await pg.goto(CH + 'I3'); await pg.wait_for_timeout(1500)
        await pg.click('.ftv-spswitch'); await pg.wait_for_timeout(1300)
        off = await pg.evaluate(CHIPS)
        offCards = await pg.evaluate("() => [...document.querySelectorAll('.ftv-card')].map(c => c.innerText.split('\\n')[0])")
        print('spouses off:', off, offCards)
        assert 'Barbara' not in offCards and 'Dorothy' not in offCards, "spouses off hides the center person's spouses too"
        assert 'Michael' in offCards and 'Grace' in offCards, "and still shows the center person's children from both marriages"
        assert '2 children ▾' in off, "a sibling's hidden children: the chip sits under the card"
        # Two marriages on screen: one chip per marriage, each with its own count.
        await pg.goto(CH + 'I5'); await pg.wait_for_timeout(1500)
        await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; f.settings.spouses = 'all'; f.saveSettings(); }")
        await pg.goto(CH + 'I5'); await pg.wait_for_timeout(1500)
        await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; f.expand(f.buttons.find(x => x.dir === 'sibs' && x.id === 'I1')); }")
        await pg.wait_for_timeout(1800)
        two = await pg.evaluate(CHIPS)
        print('two marriages:', two)
        assert '⚭ 1 child ▾' in two and '⚭ 1970 · 1 ▾' in two, "each of Gordon's marriages has its own chip"
        assert not any('2 children' in c for c in two), 'no combined count across marriages'
        # Spouses hidden: everyone's children from every marriage still show.
        await pg.goto(CH + 'I6'); await pg.wait_for_timeout(1500)
        await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; f.settings.spouses = 'none'; f.settings.down = 1; f.saveSettings(); }")
        await pg.goto(CH + 'I6'); await pg.wait_for_timeout(1500)
        await pg.evaluate("() => [...document.querySelectorAll('.ftv-kidctl')].find(c => /Gordon/.test(c.title)).click()")
        await pg.wait_for_timeout(1800)
        cards = await pg.evaluate("() => [...document.querySelectorAll('.ftv-card')].map(c => c.innerText.split('\\n')[0])")
        print('hidden, Gordon opened:', cards)
        assert 'Michael' in cards and 'Grace' in cards, "both of Gordon's marriages' children show with spouses hidden"
        print('errors', errs)
        assert not errs
        await b.close()

asyncio.run(main())

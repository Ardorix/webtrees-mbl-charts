# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""Turning Research gaps on or off redraws the cards without moving the view: the
generation labels must stay beside their rows, not pile up at the top."""
import asyncio
from playwright.async_api import async_playwright
B='http://127.0.0.1:8080/index.php'; CH=B+'?route=%2Fmodule%2F_mbl-charts_%2Fchart%2Ffamily&xref='
T="() => [...document.querySelectorAll('.ftv-rail > *')].map(e => e.style.transform).join(' | ')"
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await (await b.new_context(viewport={'width':1300,'height':900})).new_page()
    await pg.add_init_script("try{localStorage.setItem('ftv-tour','1')}catch(e){}")
    await pg.goto(B+'?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(600)
    await pg.fill('input[name=username]','admin'); await pg.fill('input[name=password]','admin12345'); await pg.press('input[name=password]','Enter'); await pg.wait_for_load_state('networkidle')
    await pg.goto(CH+'I5'); await pg.wait_for_timeout(800)
    await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; f.settings.gaps=false; f.settings.layout='family'; f.settings.genRail=true; f.saveSettings(); }")
    await pg.goto(CH+'I5'); await pg.wait_for_timeout(1500)
    start = await pg.evaluate(T)
    print('start', start)
    await pg.evaluate("() => document.getElementById('ftv')._ftv.toggleGaps()"); await pg.wait_for_timeout(800)
    on = await pg.evaluate(T)
    print('on   ', on)
    assert on == start, 'labels stay in place with Research gaps on'
    await pg.evaluate("() => document.getElementById('ftv')._ftv.toggleGaps()"); await pg.wait_for_timeout(800)
    off = await pg.evaluate(T)
    print('off  ', off)
    assert off == start and 'translate' in off, 'labels stay in place with Research gaps off'
    # Zoomed far out, the labels shrink to “2 down”, then hide, instead of piling up.
    async def at(k):
        await pg.evaluate("(k) => { const f = document.getElementById('ftv')._ftv; f.view.k = k; f.apply(); }", k)
        await pg.wait_for_timeout(200)
        return await pg.evaluate("() => document.querySelector('.ftv-rail').className")
    full, tight, none = await at(0.6), await at(0.12), await at(0.05)
    print('zoom:', full, '|', tight, '|', none)
    assert 'tight' not in full and 'none' not in full, 'full labels at a normal zoom'
    assert 'ftv-rail-tight' in tight, 'short labels when rows are thin'
    assert 'ftv-rail-none' in none, 'no labels when rows are thinner still'
    await b.close()
asyncio.run(main())

# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""Drag one card onto another: ghost card under the pointer, tether line, and a tag that previews the answer."""
import asyncio
from playwright.async_api import async_playwright
B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
TAG = "() => { const t = document.querySelector('.ftv-relghost'); return t.classList.contains('on') ? t.innerText.replace(/\\n/g, ' | ') : '(hidden)'; }"


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await (await b.new_context(viewport={'width': 1400, 'height': 900}, user_agent=UA)).new_page()
        await pg.add_init_script("try { localStorage.setItem('ftv-tour', '1'); localStorage.setItem('ftv-settings', JSON.stringify({up: 2, down: 1, siblings: true, compact: true})) } catch (e) {}")
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(B + '?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(800)
        await pg.fill('input[name=username]', 'admin'); await pg.fill('input[name=password]', 'admin12345'); await pg.press('input[name=password]', 'Enter')
        await pg.wait_for_load_state('networkidle')
        await pg.goto(B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref=I1'); await pg.wait_for_timeout(1600)
        src = await (await pg.query_selector('.ftv-layer .ftv-card[data-id="I1"]')).bounding_box()
        dst_id = await pg.evaluate("() => { const cs = [...document.querySelectorAll('.ftv-layer .ftv-card[data-id]')]; cs.sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top); return cs[0].dataset.id; }")
        dst = await (await pg.query_selector(f'.ftv-layer .ftv-card[data-id="{dst_id}"]')).bounding_box()
        gx, gy = src['x'] + 30, src['y'] + 40          # grab off-centre to check the 1:1 offset
        await pg.keyboard.down('Control')
        await pg.mouse.move(gx, gy); await pg.mouse.down()
        await pg.mouse.move(gx + 60, gy - 140, steps=4); await pg.wait_for_timeout(150)
        ghost = await (await pg.query_selector('.ftv-relghost-card')).bounding_box()
        print('grab offset kept:', round(gx + 60 - ghost['x']), round(gy - 140 - ghost['y']), '(expect 30 40)')
        print('over empty space:', await pg.evaluate(TAG))
        await pg.mouse.move(dst['x'] + dst['width'] / 2, dst['y'] + dst['height'] / 2, steps=8); await pg.wait_for_timeout(700)
        print('over a grandparent:', await pg.evaluate(TAG), '| tether:', await pg.evaluate("() => document.querySelector('.ftv-reltether').classList.contains('on')"))
        await pg.screenshot(path='/tmp/drag.png')
        await pg.mouse.move(gx, gy, steps=3); await pg.wait_for_timeout(150)
        print('back over itself:', await pg.evaluate(TAG))
        await pg.mouse.move(dst['x'] + dst['width'] / 2, dst['y'] + dst['height'] / 2, steps=3); await pg.wait_for_timeout(300)
        await pg.mouse.up(); await pg.keyboard.up('Control'); await pg.wait_for_timeout(1200)
        print('dropped -> banner:', await pg.inner_text('.ftv-relbar-text'), '| ghosts left:', await pg.evaluate("() => document.querySelectorAll('.ftv-relghost-card').length"))
        # Esc cancels a drag
        await pg.keyboard.down('Control'); await pg.mouse.move(gx, gy); await pg.mouse.down(); await pg.mouse.move(gx + 80, gy + 10, steps=3)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
        await pg.mouse.up(); await pg.keyboard.up('Control')
        print('after Esc:', await pg.evaluate(TAG), '| ghosts left:', await pg.evaluate("() => document.querySelectorAll('.ftv-relghost-card').length"))
        print('errors', errs)
        await b.close()

asyncio.run(main())

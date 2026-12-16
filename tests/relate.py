# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
CHART = B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref='


async def center_of(pg, text):
    return await pg.evaluate("""(t) => {
        const c = [...document.querySelectorAll('.ftv-card[data-id]')].find(c => c.innerText.replace(/\\s+/g, ' ').includes(t));
        const r = c.getBoundingClientRect();
        return [r.left + r.width / 2, r.top + r.height / 2];
    }""", text)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1300, 'height': 860}, user_agent=UA)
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
        await pg.goto(CHART + 'I4')
        await pg.evaluate("() => localStorage.setItem('ftv-settings', JSON.stringify({layout:'family', up:3, down:1, siblings:true, compact:true, labels:true}))")
        await pg.reload(); await pg.wait_for_timeout(1500)

        await pg.click('.ftv-btn >> nth=1'); await pg.wait_for_timeout(700)   # fit the whole tree on screen
        # Ctrl-drag Dennis Wayne onto Honora Dunleavy
        a = await center_of(pg, 'Dennis Wayne Halvorsen')
        c = await center_of(pg, 'Honora Dunleavy')
        await pg.keyboard.down('Control')
        await pg.mouse.move(*a)
        await pg.mouse.down()
        await pg.mouse.move((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, steps=5)
        await pg.mouse.move(*c, steps=5)
        ghost = await pg.inner_text('.ftv-relghost')
        print('at target:', await pg.evaluate("([x,y]) => { const n = document.elementFromPoint(x,y); return n.className + ' / ' + (n.closest('.ftv-card') ? n.closest('.ftv-card').dataset.id : '-'); }", c), c)
        await pg.screenshot(path='/home/claude/test/shots/rel-drag.png')
        await pg.mouse.up()
        await pg.keyboard.up('Control')
        await pg.wait_for_timeout(1200)
        print('ghost while dragging:', ghost)
        print('banner:', await pg.inner_text('.ftv-relbar-text'), '| path cards:', await pg.evaluate("() => document.querySelectorAll('.ftv-card.ftv-path').length"),
              '| panel opened?', await pg.evaluate("() => document.querySelector('.ftv-panel').classList.contains('open')"))
        await pg.screenshot(path='/home/claude/test/shots/rel-result.png')
        await pg.wait_for_timeout(5200)
        print('after 5s still dimmed?', await pg.evaluate("() => document.getElementById('ftv').classList.contains('ftv-relating')"), '| banner on?', await pg.evaluate("() => document.querySelector('.ftv-relbar').classList.contains('on')"))
        await pg.screenshot(path='/home/claude/test/shots/rel-after.png')
        # click empty space clears
        pt = await pg.evaluate("() => { const r = document.querySelector('.ftv-vp').getBoundingClientRect(); return [r.left + 40, r.bottom - 40]; }")
        print('under click:', await pg.evaluate("([x,y]) => document.elementFromPoint(x, y).className", pt))
        await pg.mouse.click(*pt)
        await pg.wait_for_timeout(500)
        print('after background click banner on?', await pg.evaluate("() => document.querySelector('.ftv-relbar').classList.contains('on')"), '| path cards:', await pg.evaluate("() => document.querySelectorAll('.ftv-card.ftv-path').length"))

        # Relationship to me from the panel (me = Walter E Halvorsen)
        await pg.evaluate("() => document.querySelector('.ftv-card[data-id=\"I11\"]').click()")
        await pg.wait_for_timeout(1200)
        await pg.click('[data-relme]')
        await pg.wait_for_timeout(1200)
        print('to me:', await pg.inner_text('.ftv-relbar-text'), '| chart link:', await pg.evaluate("() => !!document.querySelector('.ftv-relbar-link')"))
        # plain drag still pans
        before = await pg.evaluate("() => document.getElementById('ftv')._ftv.view.x")
        await pg.mouse.move(400, 500); await pg.mouse.down(); await pg.mouse.move(500, 520, steps=5); await pg.mouse.up()
        after = await pg.evaluate("() => document.getElementById('ftv')._ftv.view.x")
        print('plain drag pans:', round(after - before))
        print('errors', errs)
        await b.close()

asyncio.run(main())

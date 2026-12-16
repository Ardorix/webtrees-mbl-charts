# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
CHART = B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref='

LABELS = "() => [...document.querySelectorAll('.ftv-label')].map(l => l.innerText + ' @' + l.style.transform.match(/translate\\(([-\\d.]+)px,\\s*([-\\d.]+)px\\)/).slice(1).map(v => Math.round(+v)).join(','))"


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1400, 'height': 900}, user_agent=UA)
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
        # Focus on Dennis Wayne (son of Walter & Marlene, married 1958). Walter's siblings: Gordon (two wives), Susan.
        await pg.goto(CHART + 'I4')
        await pg.evaluate("() => localStorage.setItem('ftv-settings', JSON.stringify({layout:'family', up:2, down:1, siblings:false, allSpouses:false, compact:false, labels:true, dark:false}))")
        await pg.reload(); await pg.wait_for_timeout(1400)
        print('start', await pg.evaluate(LABELS))
        # open Walter's brothers and sisters
        await pg.evaluate("""() => {
            const card = [...document.querySelectorAll('.ftv-card')].find(c => c.innerText.replace(/\\n/g,' ').includes('Walter E Halvorsen'));
            const cr = card.getBoundingClientRect();
            let best = null, bd = 1e9;
            for (const b of document.querySelectorAll('.ftv-sibs')) { const r = b.getBoundingClientRect(); const d = Math.hypot(r.left - cr.left, r.top - cr.top); if (d < bd) { bd = d; best = b; } }
            best.click();
        }""")
        await pg.wait_for_timeout(1400)
        print('sibs open', await pg.evaluate(LABELS))
        # open Gordon's children
        await pg.evaluate("""() => {
            const card = [...document.querySelectorAll('.ftv-card')].find(c => c.innerText.includes('Gordon'));
            const cr = card.getBoundingClientRect();
            let best = null, bd = 1e9;
            for (const b of document.querySelectorAll('.ftv-more-down')) { const r = b.getBoundingClientRect(); const d = Math.hypot(r.left - (cr.left + cr.width), r.top - cr.bottom); if (d < bd) { bd = d; best = b; } }
            best && best.click();
        }""")
        await pg.wait_for_timeout(1400)
        print('cousins open', await pg.evaluate(LABELS))
        await pg.click('.ftv-btn >> nth=1'); await pg.wait_for_timeout(600)
        await pg.screenshot(path='/home/claude/test/shots/bug-label.png')
        print('errors', errs)
        await b.close()

asyncio.run(main())

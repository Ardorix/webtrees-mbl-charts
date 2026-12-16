# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
CHART = B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref='

OVERLAP = """() => {
    const r = [...document.querySelectorAll('.ftv-card:not(.ftv-leave)')].map(c => c.getBoundingClientRect());
    let n = 0;
    for (let i = 0; i < r.length; i++) for (let j = i + 1; j < r.length; j++) {
        const a = r[i], b = r[j];
        if (a.left < b.right - 1 && a.right > b.left + 1 && a.top < b.bottom - 1 && a.bottom > b.top + 1) n++;
    }
    return n;
}"""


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

        async def show(xref, **kw):
            await pg.goto(CHART + xref)
            await pg.evaluate("kw => localStorage.setItem('ftv-settings', JSON.stringify(Object.assign({layout:'family', up:3, down:2, siblings:true, allSpouses:false, compact:false, labels:true, dark:false}, kw)))", kw)
            await pg.reload()
            await pg.wait_for_timeout(1400)

        await show('I1')
        print('labels', await pg.eval_on_selector_all('.ftv-label', 'e => e.map(x => x.innerText)'), 'overlaps', await pg.evaluate(OVERLAP))
        await pg.click('.ftv-btn >> nth=1'); await pg.wait_for_timeout(600)
        await pg.screenshot(path='/home/claude/test/shots/v18-labels.png')

        await show('I1', compact=True)
        size = await pg.evaluate("() => { const r = document.querySelector('.ftv-focus').getBoundingClientRect(); return [document.querySelector('.ftv-focus').offsetWidth, document.querySelector('.ftv-focus').offsetHeight]; }")
        print('compact card size', size, 'overlaps', await pg.evaluate(OVERLAP))
        await pg.click('.ftv-btn >> nth=1'); await pg.wait_for_timeout(600)
        await pg.screenshot(path='/home/claude/test/shots/v18-compact.png')

        await show('I28', compact=True, layout='pedigree-right')
        print('ped labels', await pg.eval_on_selector_all('.ftv-label', 'e => e.map(x => x.innerText)'))
        await pg.click('.ftv-focus .ftv-parents-badge'); await pg.wait_for_timeout(1300)
        print('ped labels adopted', await pg.eval_on_selector_all('.ftv-label', 'e => e.map(x => x.innerText)'), 'overlaps', await pg.evaluate(OVERLAP))
        await pg.screenshot(path='/home/claude/test/shots/v18-ped-compact.png')

        await show('I3', allSpouses=True)
        print('multi labels', await pg.eval_on_selector_all('.ftv-label', 'e => e.map(x => x.innerText)'))

        # print: prepare, then render the page as a PDF and as a print-media screenshot
        await show('I1')
        await pg.evaluate("() => document.getElementById('ftv')._ftv.preparePrint()")
        await pg.emulate_media(media='print')
        await pg.wait_for_timeout(300)
        await pg.screenshot(path='/home/claude/test/shots/v18-print.png')
        await pg.pdf(path='/home/claude/test/shots/v18-print.pdf', landscape=True, format='Letter', print_background=True)
        await pg.emulate_media(media='screen')
        await pg.evaluate("() => document.getElementById('ftv')._ftv.restorePrint()")
        print('errors', errs)
        await b.close()

asyncio.run(main())

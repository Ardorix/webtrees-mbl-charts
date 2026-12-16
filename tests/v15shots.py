# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
CHART = B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref='


async def overlaps(pg):
    return await pg.evaluate("""() => {
        const r = [...document.querySelectorAll('.ftv-card:not(.ftv-leave)')].map(c => c.getBoundingClientRect());
        let n = 0;
        for (let i = 0; i < r.length; i++) for (let j = i + 1; j < r.length; j++) {
            const a = r[i], b = r[j];
            if (a.left < b.right - 1 && a.right > b.left + 1 && a.top < b.bottom - 1 && a.bottom > b.top + 1) n++;
        }
        return n;
    }""")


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
        await pg.goto(CHART + 'I1')
        await pg.evaluate("() => localStorage.setItem('ftv-settings', JSON.stringify({layout:'family', up:3, down:2, siblings:true, allSpouses:false, dark:false}))")
        await pg.reload(); await pg.wait_for_timeout(1400)
        n = lambda: pg.evaluate("() => document.querySelectorAll('.ftv-card:not(.ftv-leave)').length")
        print('start cards', await n(), 'sib buttons', await pg.evaluate("() => [...document.querySelectorAll('.ftv-sibs')].map(b => b.innerText || '-')"), 'overlaps', await overlaps(pg))

        async def click_sib(name):
            # the sibling button nearest to the named card
            await pg.evaluate("""(name) => {
                const card = [...document.querySelectorAll('.ftv-card')].find(c => c.innerText.replace(/\\n/g, ' ').includes(name));
                const cr = card.getBoundingClientRect();
                let best = null, bd = 1e9;
                for (const b of document.querySelectorAll('.ftv-sibs')) {
                    const r = b.getBoundingClientRect();
                    const d = Math.hypot(r.left + r.width / 2 - (cr.left + cr.width / 2), r.top - cr.top);
                    if (d < bd) { bd = d; best = b; }
                }
                best.click();
            }""", name)
            await pg.wait_for_timeout(1300)

        await click_sib('Harold N Halvorsen')
        print('after Harold sibs', await n(), 'overlaps', await overlaps(pg))
        await click_sib('Agnes Louise Whitford')
        print('after Agnes Louise sibs', await n(), 'overlaps', await overlaps(pg))
        # open cousins under Robert Halvorsen
        await pg.evaluate("""() => {
            const card = [...document.querySelectorAll('.ftv-card')].find(c => c.innerText.includes('Robert'));
            const cr = card.getBoundingClientRect();
            let best = null, bd = 1e9;
            for (const b of document.querySelectorAll('.ftv-more-down')) {
                const r = b.getBoundingClientRect();
                const d = Math.hypot(r.left - cr.left - cr.width, r.top - cr.bottom);
                if (d < bd) { bd = d; best = b; }
            }
            best && best.click();
        }""")
        await pg.wait_for_timeout(1300)
        print('after cousins', await n(), 'overlaps', await overlaps(pg))
        await pg.click('.ftv-btn >> nth=1'); await pg.wait_for_timeout(700)
        await pg.screenshot(path='/home/claude/test/shots/v15-fit.png')
        await click_sib('Harold N Halvorsen')
        print('after closing', await n(), 'overlaps', await overlaps(pg))
        print('errors', errs)
        await b.close()

asyncio.run(main())

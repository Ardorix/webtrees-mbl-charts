# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
CHART = B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref='
# Focus Walter (I1): wife Marlene. Siblings: Gordon (two wives: Barbara, Dorothy), Susan.
STATE = """() => {
    const names = [...document.querySelectorAll('.ftv-card[data-id]')].map(c => c.dataset.id);
    const btn = (id) => { const b = document.querySelector('.ftv-card[data-id="' + id + '"] .ftv-swap'); return b ? b.innerText : '-'; };
    return { marlene: names.includes('I2'), barbara: names.includes('I27'), dorothy: names.includes('I29'), gordonBtn: btn('I3'), zoom: document.getElementById('ftv')._ftv.view.k.toFixed(3) };
}"""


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
        # An older saved setting (Show all spouses ticked) should become "Shown".
        await pg.goto(CHART + 'I1')
        await pg.evaluate("() => localStorage.setItem('ftv-settings', JSON.stringify({layout:'family', up:2, down:1, siblings:true, allSpouses:true, compact:true}))")
        await pg.reload(); await pg.wait_for_timeout(1400)
        print('migrated old setting ->', await pg.evaluate("() => document.getElementById('ftv')._ftv.settings.spouses"), await pg.evaluate(STATE))
        await pg.click('.ftv-tools .ftv-gear')
        for mode in ['none', 'all', 'none']:
            await pg.evaluate(f"() => (()=>{{const c=document.querySelector('[data-spc]'); if(c.checked!==({mode!r}==='all')) c.click();}})()")
            await pg.wait_for_timeout(900)
            print(mode, await pg.evaluate(STATE))
        await pg.mouse.click(5, 850)
        # Hidden: the card button opens Gordon's spouses, then closes them again
        await pg.click('.ftv-card[data-id="I3"] .ftv-swap'); await pg.wait_for_timeout(900)
        print('none + Gordon button ->', await pg.evaluate(STATE))
        await pg.click('.ftv-card[data-id="I3"] .ftv-swap'); await pg.wait_for_timeout(900)
        print('none + Gordon button again ->', await pg.evaluate(STATE))
        await pg.screenshot(path='/home/claude/test/shots/spouse-none.png')
        print('errors', errs)
        await b.close()

asyncio.run(main())

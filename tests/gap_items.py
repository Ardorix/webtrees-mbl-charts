# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""⚙ → Research gaps → “Count as a gap”: each item can be switched off, and only the items
left on count, on the cards, in the profile panel and on the timeline. The choice is
remembered, and the chips only show while Research gaps is on."""
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
CH = B + '?route=%2Fmodule%2F_mbl-charts_%2Fchart%2Ffamily&xref='

CARDS = """() => Object.fromEntries([...document.querySelectorAll('.ftv-card[data-id]')].map((c) => {
  const d = c.querySelector('.ftv-gapcount');
  return [c.dataset.id, d ? d.textContent + ' ' + ['ftv-g0', 'ftv-g1', 'ftv-g2'].find((k) => c.classList.contains(k)) : null];
}))"""
CHIPS = "() => [...document.querySelectorAll('.ftv-gapchip')].map((b) => b.textContent.replace(/^[✓○]/, '') + (b.classList.contains('off') ? ':off' : ':on'))"
RAW = "() => { const f = document.getElementById('ftv')._ftv; return Object.fromEntries(Object.entries(f.people).filter(([, p]) => Array.isArray(p.gaps)).map(([id, p]) => [id, p.gaps])); }"

async def open_settings(pg):
    if not await pg.evaluate("() => { const s = document.querySelector('.ftv-settings'); return !!(s && s.offsetParent) }"):
        await pg.click('.ftv-btn[title="Preferences"], .ftv-btn[aria-label="Preferences"]')
        await pg.wait_for_timeout(300)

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
        await pg.goto(CH + 'I5'); await pg.wait_for_timeout(600)
        await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; Object.assign(f.settings, { gaps: false, gapOff: [], layout: 'family', view: 'tree' }); f.saveSettings(); }")
        await pg.goto(CH + 'I5'); await pg.wait_for_timeout(1300)

        await open_settings(pg)
        assert await pg.evaluate(CHIPS) == [], 'no chips while Research gaps is off'
        await pg.click('.ftv-settings input[data-k=gaps]'); await pg.wait_for_timeout(500)
        chips = await pg.evaluate(CHIPS)
        print('chips:', chips)
        assert len(chips) == 6 and all(c.endswith(':on') for c in chips), 'six items, all counted by default'

        raw = await pg.evaluate(RAW)
        before = await pg.evaluate(CARDS)
        for pid, label in before.items():
            if label is None or pid not in raw: continue
            assert label.split()[0] == (str(len(raw[pid])) if raw[pid] else '✓'), f'{pid} counts every item'

        # Sources off: anyone missing only sources turns green, everyone else counts one less.
        await pg.click('.ftv-gapchip[data-gap=sources]'); await pg.wait_for_timeout(500)
        assert 'Sources:off' in await pg.evaluate(CHIPS), 'the chip shows it is off'
        after = await pg.evaluate(CARDS)
        for pid, label in after.items():
            if label is None or pid not in raw: continue
            left = [g for g in raw[pid] if g != 'sources']
            n = len(left)
            want = (str(n) if n else '✓') + ' ' + ('ftv-g0' if n == 0 else 'ftv-g1' if n <= 2 else 'ftv-g2')
            assert label == want, f'{pid}: {label} != {want}'
        print('sources off:', after)

        # The profile panel lists only the items still counted.
        pid = next(i for i, g in raw.items() if 'sources' in g and len(g) > 1 and i in after)
        await pg.evaluate(f"() => document.getElementById('ftv')._ftv.openPanel('{pid}')"); await pg.wait_for_timeout(1000)
        listed = await pg.evaluate("() => [...document.querySelectorAll('.ftv-gaplist span')].map((s) => s.textContent)")
        print('panel for', pid, listed)
        assert 'Sources' not in listed and listed, 'the panel leaves out Sources'
        await pg.evaluate("() => document.getElementById('ftv')._ftv.closePanel()")

        # Remembered after a reload.
        await pg.goto(CH + 'I5'); await pg.wait_for_timeout(1300)
        assert await pg.evaluate(CARDS) == after, 'the choice is remembered'
        await open_settings(pg)
        assert 'Sources:off' in await pg.evaluate(CHIPS)

        # None: nothing is counted, so every card is green. All: back to every item.
        await pg.click('.ftv-gapsel-all[data-gap=none]'); await pg.wait_for_timeout(500)
        none = await pg.evaluate(CARDS)
        assert all(v in (None, '✓ ftv-g0') for v in none.values()), 'None makes every card green'
        await pg.click('.ftv-gapchip[data-gap=birthPlace]'); await pg.wait_for_timeout(500)
        one = await pg.evaluate(CARDS)
        for pid, label in one.items():
            if label is None or pid not in raw: continue
            want = '1 ftv-g1' if 'birthPlace' in raw[pid] else '✓ ftv-g0'
            assert label == want, f'just birth place: {pid} {label}'
        print('just birth place:', one)
        await pg.click('.ftv-gapsel-all[data-gap=all]'); await pg.wait_for_timeout(500)
        assert await pg.evaluate(CARDS) == before, 'All counts every item again'

        # The timeline counts the same way.
        await pg.click('.ftv-gapchip[data-gap=sources]'); await pg.wait_for_timeout(400)
        await pg.evaluate("() => document.querySelector('.ftv-vs[data-view=\"timeline\"]').click()"); await pg.wait_for_timeout(1500)
        dots = await pg.evaluate("() => [...document.querySelectorAll('.ftv-tl-gap')].map((d) => d.title)")
        print('timeline dots:', len(dots))
        assert dots and not any('Sources' in d for d in dots), 'the timeline leaves out Sources too'
        await open_settings(pg)
        assert len(await pg.evaluate(CHIPS)) == 6, 'the timeline ⚙ has the same chips'

        # Turning Research gaps off hides the chips.
        await pg.click('.ftv-settings input[data-k=gaps]'); await pg.wait_for_timeout(400)
        assert await pg.evaluate(CHIPS) == [], 'chips hidden again'
        await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; Object.assign(f.settings, { gapOff: [], view: 'tree' }); f.saveSettings(); }")
        print('errors', errs)
        assert not errs, 'no script errors'
        await b.close()

asyncio.run(main())

# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""On the timeline, ⌖ and Me bring a row into view and light it up without changing the center;
Center the tree here re-centers and lights up the new center's row; Me for someone not on the
timeline, and Show on tree, switch to the tree to draw the connection."""
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
CH = B + '?route=%2Fmodule%2F_mbl-charts_%2Fchart%2Ffamily&xref='
F = "document.getElementById('ftv')._ftv"
ROW = """(id) => { const f = document.getElementById('ftv')._ftv; const sc = f.tlScroll; const row = sc.querySelector('.ftv-tl-row[data-id="' + id + '"]');
  if (!row) return null; const r = row.getBoundingClientRect(), s = sc.getBoundingClientRect();
  return { inView: r.top >= s.top + 20 && r.bottom <= s.bottom, lit: row.classList.contains('ftv-flash'), focus: f.focus, view: f.settings.view }; }"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await (await b.new_context(viewport={'width': 1300, 'height': 600})).new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script("try{localStorage.setItem('ftv-tour','1')}catch(e){}")
        await pg.goto(B + '?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(600)
        await pg.fill('input[name=username]', 'admin'); await pg.fill('input[name=password]', 'admin12345')
        await pg.press('input[name=password]', 'Enter'); await pg.wait_for_load_state('networkidle')
        await pg.goto(CH + 'I6'); await pg.wait_for_timeout(600)
        await pg.evaluate(f"() => {{ const f = {F}; Object.assign(f.settings, {{ view: 'timeline', layout: 'family', up: 3, down: 3, siblings: true, spouses: 'all' }}); f.saveSettings(); }}")
        await pg.goto(CH + 'I6'); await pg.wait_for_timeout(1500)

        # ⌖: scroll away, then back to the center's row, lit up; the center stays.
        await pg.evaluate(f"() => {{ const sc = {F}.tlScroll; sc.scrollTop = sc.scrollHeight; sc.scrollLeft = sc.scrollWidth; }}"); await pg.wait_for_timeout(300)
        await pg.evaluate(f"() => {F}.showCenterBtn.click()"); await pg.wait_for_timeout(250)
        lit = (await pg.evaluate(ROW, 'I6'))['lit']
        await pg.wait_for_timeout(900)
        r = await pg.evaluate(ROW, 'I6')
        print('⌖:', r, 'lit', lit)
        assert lit and r['inView'] and r['focus'] == 'I6' and r['view'] == 'timeline', '⌖ brings the center row back and lights it'

        # Me: your row (Walter is Harold's son), lit up; the center stays.
        await pg.evaluate(f"() => {{ const sc = {F}.tlScroll; sc.scrollTop = sc.scrollHeight; }}"); await pg.wait_for_timeout(300)
        await pg.click('.ftv-me'); await pg.wait_for_timeout(250)
        lit = (await pg.evaluate(ROW, 'I1'))['lit']
        await pg.wait_for_timeout(900)
        r = await pg.evaluate(ROW, 'I1')
        print('Me:', r, 'lit', lit)
        assert lit and r['inView'] and r['focus'] == 'I6' and r['view'] == 'timeline', 'Me finds your row without changing the center'

        # Center the tree here: re-centers, and the new center's row is brought into view and lit.
        await pg.evaluate(f"() => {F}.setFocus('I24')"); await pg.wait_for_timeout(250)
        lit = (await pg.evaluate(ROW, 'I24'))['lit']
        await pg.wait_for_timeout(900)
        r = await pg.evaluate(ROW, 'I24')
        print('re-centered:', r, 'lit', lit)
        assert lit and r['inView'] and r['focus'] == 'I24', 'the new center is shown and lit'

        # Me when you're not on the timeline: switch to the tree and draw the connection.
        await pg.evaluate(f"() => {{ const f = {F}; f.settings.up = 1; f.settings.down = 1; f.saveSettings(); }}")
        await pg.evaluate(f"() => {F}.setFocus('I17')"); await pg.wait_for_timeout(1300)
        assert await pg.evaluate(ROW, 'I1') is None, 'you start off the timeline'
        await pg.click('.ftv-me'); await pg.wait_for_timeout(2200)
        st = await pg.evaluate(f"() => {{ const f = {F}; return {{ view: f.settings.view, shown: !!f.nodeFor('I1'), rel: !!f.relPath }}; }}")
        print('Me, off the timeline:', st)
        assert st == {'view': 'tree', 'shown': True, 'rel': True}, 'switches to the tree and shows the connection'

        # Show on tree from the timeline: switches to the tree.
        await pg.evaluate(f"() => {{ const f = {F}; f.clearRel(); f.setView('timeline'); }}"); await pg.wait_for_timeout(1000)
        await pg.evaluate(f"() => {F}.openPanel('I9')"); await pg.wait_for_timeout(1200)
        await pg.click('.ftv-panel [data-relme]'); await pg.wait_for_timeout(2200)
        st = await pg.evaluate(f"() => {{ const f = {F}; return {{ view: f.settings.view, rel: !!f.relPath, shown: !!f.nodeFor('I9') && !!f.nodeFor('I1') }}; }}")
        print('Show on tree:', st)
        assert st == {'view': 'tree', 'rel': True, 'shown': True}, 'Show on tree switches to the tree'
        await pg.evaluate(f"() => {{ const f = {F}; f.clearRel(); Object.assign(f.settings, {{ view: 'tree', up: 2, down: 1, siblings: false }}); f.saveSettings(); }}")
        print('errors', errs)
        assert not errs, errs
        await b.close()

asyncio.run(main())

# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""Me finds your own card without changing the center (or shows how you're connected); ⌖ brings the center person back into view without changing
who it is; the search box lists recent centers (newest first, at most 8, the center and Me
tagged, Clear empties it); the center glows. A visitor's button reads Start, and the recent
list never shows a name their privacy settings hide."""
import asyncio, subprocess, os
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
CH = B + '?route=%2Fmodule%2F_mbl-charts_%2Fchart%2Ffamily&xref='
F = "document.getElementById('ftv')._ftv"
RECENT = "() => [...document.querySelectorAll('.ftv-search-list .ftv-sr')].map((i) => [i.querySelector('b').textContent, (i.querySelector('.ftv-sr-tag') || {}).textContent || ''])"

async def go(pg, x):
    await pg.evaluate(f"(x) => {F}.setFocus(x)", x); await pg.wait_for_timeout(900)

async def open_recent(pg):
    await pg.evaluate("() => document.querySelector('.ftv-search-input').blur()")
    await pg.click('.ftv-search-input'); await pg.wait_for_timeout(1200)
    return await pg.evaluate(RECENT)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1300, 'height': 900})
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script("try{localStorage.setItem('ftv-tour','1')}catch(e){}")
        await pg.goto(B + '?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(600)
        await pg.fill('input[name=username]', 'admin'); await pg.fill('input[name=password]', 'admin12345')
        await pg.press('input[name=password]', 'Enter'); await pg.wait_for_load_state('networkidle')
        await pg.goto(CH + 'I6'); await pg.wait_for_timeout(600)
        await pg.evaluate(f"() => {{ const f = {F}; Object.assign(f.settings, {{ spouses: 'all', layout: 'family', view: 'tree', gaps: false }}); f.saveSettings(); localStorage.removeItem('ftv-recent:family'); }}")
        await pg.goto(CH + 'I6'); await pg.wait_for_timeout(1300)

        # Me: your picture and “Me”; it centers on you.
        me = await pg.evaluate(f"() => ({{ me: {F}.cfg.me, label: document.querySelector('.ftv-me').innerText.trim(), tip: document.querySelector('.ftv-me').title }})")
        print('Me button:', me)
        assert me['label'] == 'Me' and me['me'] and 'Find me' in me['tip']
        # On the tree already: the view glides to you, your card pulses, the center stays.
        await pg.evaluate(f"() => {{ const f = {F}; f.view.x += 900; f.apply(); }}"); await pg.wait_for_timeout(300)
        await pg.click('.ftv-me'); await pg.wait_for_timeout(400)
        st = await pg.evaluate(f"""() => {{ const f = {F}; const n = f.nodeFor(f.cfg.me); const r = f.vp.getBoundingClientRect();
            const cx = f.view.x + (n.x + n.w / 2) * f.view.k;
            return {{ focus: f.focus, pulsing: !!document.querySelector('.ftv-card.ftv-pulse[data-id="' + f.cfg.me + '"]') }}; }}""")
        await pg.wait_for_timeout(1000)
        st['inView'] = await pg.evaluate(f"""() => {{ const f = {F}; const n = f.nodeFor(f.cfg.me); const r = f.vp.getBoundingClientRect();
            const cx = f.view.x + (n.x + n.w / 2) * f.view.k; return cx > r.width * 0.3 && cx < r.width * 0.7; }}""")
        print('Me, on the tree:', st)
        assert st == {'focus': 'I6', 'pulsing': True, 'inView': True}, 'Me finds you without changing the center'

        # The center glows; nobody else does.
        glow = await pg.evaluate("() => [...document.querySelectorAll('.ftv-card')].filter((c) => getComputedStyle(c, '::after').boxShadow !== 'none').map((c) => c.dataset.id)")
        print('glowing:', glow)
        assert glow == ['I6'], 'only the center glows'

        # Not on the tree: Me shows how you're connected to the center, opening the branches needed.
        await go(pg, 'I17')
        assert not await pg.evaluate(f"() => !!{F}.nodeFor({F}.cfg.me)"), 'you start off the tree'
        await pg.click('.ftv-me'); await pg.wait_for_timeout(2000)
        st = await pg.evaluate(f"() => {{ const f = {F}; return {{ shown: !!f.nodeFor(f.cfg.me), rel: !!f.relPath, banner: (document.querySelector('.ftv-relbar-text') || {{}}).innerText || '' }}; }}")
        print('Me, off the tree:', st)
        assert st['shown'] and st['rel'] and st['banner'], 'the connection to you is drawn and named'
        await pg.evaluate(f"() => {F}.clearRel()"); await pg.wait_for_timeout(500)
        await go(pg, me['me'])

        # ⌖ brings the center back into view and leaves it the center.
        await pg.evaluate(f"() => {{ const f = {F}; f.view.x += 900; f.view.y -= 500; f.apply(); }}"); await pg.wait_for_timeout(300)
        tip = await pg.evaluate(f"() => {F}.showCenterBtn.title")
        assert tip.startswith('Show the center person ('), tip
        await pg.evaluate(f"() => {F}.showCenterBtn.click()"); await pg.wait_for_timeout(1200)
        st = await pg.evaluate(f"""() => {{ const f = {F}; const n = f.nodeFor(f.focus); const r = f.vp.getBoundingClientRect();
            const cx = f.view.x + (n.x + n.w / 2) * f.view.k, cy = f.view.y + (n.y + n.h / 2) * f.view.k;
            return {{ focus: f.focus, inView: cx > 0 && cx < r.width && cy > 0 && cy < r.height }}; }}""")
        print('show the center:', st)
        assert st == {'focus': me['me'], 'inView': True}, '⌖ shows the center without changing it'

        # Recent: newest first, no repeats, the center and Me tagged.
        for x in ('I6', 'I24', 'I3', 'I6', 'I9'):
            await go(pg, x)
        rec = await open_recent(pg)
        print('recent:', rec)
        names = [n for n, _ in rec]
        assert len(names) == len(set(names)) == 6, 'each person once'
        assert rec[0][1] == 'Center' and rec[0][0].startswith('Ida'), 'the center first, tagged Center'
        assert [t for n, t in rec if t == 'Me'] == ['Me'], 'your own record tagged Me'
        # Picking one centers on them.
        await pg.click('.ftv-search-list .ftv-sr:nth-of-type(3)'); await pg.wait_for_timeout(1300)
        assert await pg.evaluate(f"() => {F}.focus") == 'I3', 'a recent person can be picked'
        # Typing switches to search results; clearing the text brings Recent back.
        await pg.fill('.ftv-search-input', 'Whit'); await pg.wait_for_timeout(1200)
        assert not await pg.evaluate("() => !!document.querySelector('.ftv-recent-head')"), 'typing shows search results'
        await pg.fill('.ftv-search-input', ''); await pg.wait_for_timeout(1200)
        assert await pg.evaluate("() => !!document.querySelector('.ftv-recent-head')"), 'empty box shows Recent again'
        # At most 8 kept.
        for x in ('I1', 'I2', 'I4', 'I5', 'I7', 'I8', 'I10', 'I11', 'I12'):
            await go(pg, x)
        stored = await pg.evaluate("() => JSON.parse(localStorage.getItem('ftv-recent:family'))")
        assert len(stored) == 8 and stored[0] == 'I12', stored
        # Clear empties it.
        await open_recent(pg)
        await pg.click('.ftv-recent-clear'); await pg.wait_for_timeout(500)
        assert await pg.evaluate("() => localStorage.getItem('ftv-recent:family')") is None, 'Clear empties the list'
        assert await pg.evaluate(RECENT) == [], 'and the box shows nothing'
        await ctx.close()

        # A visitor: “Start”, and a private person left in the list is never shown.
        ctx = await b.new_context(viewport={'width': 1300, 'height': 900})
        pg = await ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script("try{localStorage.setItem('ftv-tour','1'); localStorage.setItem('ftv-recent:family', JSON.stringify(['I5', 'I6', '<img src=x>', 'I1']));}catch(e){}")
        await pg.goto(CH + 'I6'); await pg.wait_for_timeout(1500)
        v = await pg.evaluate(f"() => ({{ me: {F}.cfg.me, start: {F}.cfg.start, label: (document.querySelector('.ftv-me') || {{}}).innerText || '' }})")
        print('visitor:', v)
        assert v['me'] == '' and (v['start'] == '' or v['label'].strip() == 'Start'), 'visitors get Start (or no button)'
        rec = await open_recent(pg)
        print('visitor recent:', rec)
        shown = ' '.join(n for n, _ in rec)
        assert 'Stuart' not in shown and 'Walter' not in shown and 'Private' not in shown, 'private people are left out of Recent'
        assert [n for n, _ in rec] == ['Harold N Halvorsen'], 'only people the visitor may see'
        assert not await pg.evaluate("() => !!document.querySelector('.ftv-search-list img[src=\"x\"]')"), 'stored junk is ignored'
        await ctx.close()

        # With a public starting person, visitors get “Start”, which centers there.
        here = os.path.dirname(os.path.abspath(__file__))
        subprocess.run(['php', os.path.join(here, 'setpref.php'), 'PEDIGREE_ROOT_ID=I6'], check=True)
        try:
            ctx = await b.new_context(viewport={'width': 1300, 'height': 900})
            pg = await ctx.new_page()
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.add_init_script("try{localStorage.setItem('ftv-tour','1')}catch(e){}")
            await pg.goto(CH + 'I9'); await pg.wait_for_timeout(1500)
            v = await pg.evaluate(f"() => ({{ start: {F}.cfg.start, label: document.querySelector('.ftv-me').innerText.trim(), tip: document.querySelector('.ftv-me').title }})")
            print('visitor, public start:', v)
            assert v['start'] == 'I6' and v['label'] == 'Start' and 'starting person' in v['tip']
            await pg.click('.ftv-me'); await pg.wait_for_timeout(1500)
            st = await pg.evaluate(f"() => ({{ focus: {F}.focus, shown: !!{F}.nodeFor('I6') }})")
            assert st == {'focus': 'I9', 'shown': True}, 'Start finds the starting person without changing the center'
        finally:
            subprocess.run(['php', os.path.join(here, 'setpref.php'), 'PEDIGREE_ROOT_ID='], check=True)
        print('errors', errs)
        assert not errs, errs
        await b.close()

asyncio.run(main())

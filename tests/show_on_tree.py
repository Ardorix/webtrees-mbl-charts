# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""“Show on tree” draws the whole relationship path. It opens just the branches the path
runs through (re-centering only when it must), shows a path the tree can't open on its
own, and shows a long path on its own too. Back to the tree puts everything back."""
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
CH = B + '?route=%2Fmodule%2F_mbl-charts_%2Fchart%2Ffamily&xref='

RELATE = """async ([a, b]) => {
  const f = document.getElementById('ftv')._ftv;
  await f.relate(a, b);
  await new Promise((r) => setTimeout(r, 900));
  const ids = f.relPath ? f.relPath.filter((_, i) => i % 2 === 0) : [];
  return { ids, missing: ids.filter((id) => !f.nodeFor(id)), view: f.pathView ? f.pathView.why : 'tree', focus: f.focus,
           cards: f.nodes.filter((n) => n.type === 'person').length,
           note: (document.querySelector('.ftv-relbar-note') || {}).innerText || '',
           back: !!document.querySelector('.ftv-relbar-back') };
}"""
STATE = "() => { const f = document.getElementById('ftv')._ftv; return { view: f.pathView ? 'path' : 'tree', focus: f.focus, cards: f.nodes.filter((n) => n.type === 'person').length, rel: !!f.relPath }; }"

async def center(pg, x):
    await pg.goto(CH + x); await pg.wait_for_timeout(1300)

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
        await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; Object.assign(f.settings, { spouses: 'all', layout: 'family', up: 2, down: 1, siblings: false, compact: true }); f.saveSettings(); }")

        # 1. Up five generations from the center: the line opens, the center stays.
        await center(pg, 'I5')
        r = await pg.evaluate(RELATE, ['I17', 'I5'])
        print('ancestor line:', r)
        assert r['view'] == 'tree' and not r['missing'] and r['focus'] == 'I5', 'the whole path opens in the tree, centered where it was'

        # 2. Across a married couple who are both ancestors: shown from one of their children.
        await center(pg, 'I9')
        r = await pg.evaluate(RELATE, ['I16', 'I9'])
        print('across a couple:', r)
        assert r['view'] == 'tree' and not r['missing'], 'the whole path opens in the tree'
        assert r['focus'] not in r['ids'], 'centered on a child of the couple, who is not on the path'
        assert ('xref=' + r['focus']) in pg.url, 'the address follows the new center'

        # 3. Through someone's second set of parents: the tree can't open that, so the path is shown on its own.
        await center(pg, 'I32')
        before = await pg.evaluate(STATE)
        r = await pg.evaluate(RELATE, ['I6', 'I32'])
        print('second parents:', r)
        assert r['view'] == 'shape' and not r['missing'] and r['focus'] == 'I32', 'shown on its own, the tree left as it was'
        assert r['cards'] == len(r['ids']) and r['back'] and 'family' in r['note'], 'just the path, with a note and Back to the tree'
        await pg.click('.ftv-relbar-back'); await pg.wait_for_timeout(900)
        after = await pg.evaluate(STATE)
        print('back to the tree:', after)
        assert after == {**before, 'rel': False}, 'Back to the tree puts the tree back as it was'

        # 4. A long path is shown on its own (the limit lowered for this test).
        await center(pg, 'I5')
        await pg.evaluate("() => { document.getElementById('ftv')._ftv.pathMaxSteps = 3; }")
        r = await pg.evaluate(RELATE, ['I17', 'I5'])
        print('long path:', r)
        assert r['view'] == 'long' and not r['missing'] and 'too long' in r['note'], 'a long path is shown on its own'
        await pg.click('.ftv-relbar-close'); await pg.wait_for_timeout(900)
        after = await pg.evaluate(STATE)
        assert after['view'] == 'tree' and not after['rel'], '× also returns to the tree'

        # 5. A path already on the tree changes nothing.
        await center(pg, 'I5')
        cards = (await pg.evaluate(STATE))['cards']
        r = await pg.evaluate(RELATE, ['I1', 'I5'])
        print('already shown:', r)
        assert r['view'] == 'tree' and r['cards'] == cards and r['focus'] == 'I5', 'nothing opens when the path is already there'

        # 6. Down a long line from a great-great-uncle: only the people on the path open, with
        #    chips (+N) and the 👥 count offering the brothers and sisters left out.
        await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; Object.assign(f.settings, { spouses: 'none', down: 4 }); f.saveSettings(); f.pathMaxSteps = 8; }")
        await center(pg, 'I39')
        r = await pg.evaluate(RELATE, ['I5', 'I39'])
        print('great-great-uncle:', r)
        assert r['view'] == 'tree' and not r['missing'] and r['focus'] == 'I39', 'the path opens in the tree'
        assert r['cards'] <= 11, 'only the path is opened, not every brother, sister and cousin'
        chips = await pg.evaluate("() => [...document.querySelectorAll('.ftv-kidctl')].map((c) => c.textContent.replace(/\\s+/g, ' ').trim())")
        print('chips:', chips)
        assert sum(1 for c in chips if c.startswith('+')) >= 2, 'chips offer the children left out'
        more = await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; return f.buttons.filter((b) => b.dir === 'sibs' && b.partial).map((b) => [b.id, b.count]); }")
        print('partly open sibling groups:', more)
        assert more, 'the 👥 count offers the brothers and sisters left out'
        # Tapping a +N chip shows the rest of that family.
        before = r['cards']
        await pg.evaluate("() => [...document.querySelectorAll('.ftv-kidctl')].find((c) => c.textContent.trim().startsWith('+')).click()"); await pg.wait_for_timeout(1500)
        after = (await pg.evaluate(STATE))['cards']
        print('after +N:', after)
        assert after > before, 'the +N chip shows the rest'
        # Tapping a partly open 👥 shows the rest of the brothers and sisters.
        await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; const b = f.buttons.find((x) => x.dir === 'sibs' && x.partial); f.expand(b); }"); await pg.wait_for_timeout(1500)
        after2 = (await pg.evaluate(STATE))['cards']
        print('after 👥:', after2)
        assert after2 > after, '👥 shows the rest of the brothers and sisters'
        await pg.evaluate("() => { const f = document.getElementById('ftv')._ftv; f.clearRel(); Object.assign(f.settings, { spouses: 'all', down: 1 }); f.saveSettings(); }")

        print('errors', errs)
        assert not errs, 'no script errors'
        await b.close()

asyncio.run(main())

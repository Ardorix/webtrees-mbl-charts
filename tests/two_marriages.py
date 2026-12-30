# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""A person shown with all their spouses: each marriage's chip shows or hides only that
marriage's children, and with many children in two marriages the two families' lines
don't run over each other (each at its own height, no drop crossing the other line)."""
import asyncio, re
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
CH = B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref='
F = "document.getElementById('ftv')._ftv"


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1600, 'height': 900})
        await ctx.add_init_script("try { localStorage.setItem('ftv-tour', '1') } catch (e) {}")
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(B + '?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(500)
        await pg.fill('input[name=username]', 'member'); await pg.fill('input[name=password]', 'member12345')
        await pg.press('input[name=password]', 'Enter'); await pg.wait_for_load_state('networkidle')
        await pg.goto(CH + 'I3'); await pg.wait_for_selector('.ftv-card'); await pg.wait_for_timeout(800)
        await pg.evaluate(f"() => {{ const f = {F}; Object.assign(f.settings, {{ spouses: 'all', layout: 'family', view: 'tree', gaps: false }}); f.saveSettings(); }}")
        await pg.goto(CH + 'I3'); await pg.wait_for_selector('.ftv-card'); await pg.wait_for_timeout(1500)

        # Gordon (I3): Michael (I28) from one marriage, Grace (I30) from the other.
        shown = "() => ['I28', 'I30'].map((x) => !!document.querySelector('.ftv-card[data-id=\"' + x + '\"]'))"
        chip = lambda year: f"() => [...document.querySelectorAll('.ftv-kidctl')].find((e) => /{year}/.test(e.textContent)).click()"
        # The first marriage has no date, so its chip shows only the arrow (and a count when folded).
        first = "() => [...document.querySelectorAll('.ftv-kidctl')].find((e) => !/19[0-9][0-9]/.test(e.textContent)).click()"
        assert await pg.evaluate(shown) == [True, True], 'both marriages open to start'
        await pg.evaluate(chip(1970)); await pg.wait_for_timeout(900)
        s1 = await pg.evaluate(shown)
        print('fold 1970 only:', s1)
        assert s1 == [True, False], 'folding one marriage leaves the other open'
        await pg.evaluate(first); await pg.wait_for_timeout(900)
        s2 = await pg.evaluate(shown)
        print('fold the other too:', s2)
        assert s2 == [False, False]
        await pg.evaluate(chip(1970)); await pg.wait_for_timeout(1200)
        s3 = await pg.evaluate(shown)
        print('open 1970 only:', s3)
        assert s3 == [False, True], 'opening one marriage opens just that one'
        await pg.evaluate(first); await pg.wait_for_timeout(1200)
        assert await pg.evaluate(shown) == [True, True], 'both open again'

        # Many children in both marriages (as in a real family of 15): copies of Michael and
        # Grace added on the page, then the layout redrawn.
        await pg.evaluate(f"""() => {{ const f = {F}; const P = f.people, Fm = f.families;
            const add = (fam, src, n) => {{ for (let i = 0; i < n; i++) {{ const id = src + 'x' + i; P[id] = Object.assign({{}}, P[src], {{ id, fams: [], famc: [fam] }}); Fm[fam].children.push(id); }} }};
            const famOf = (kid) => Object.values(Fm).find((x) => x.children.includes(kid)).id;
            add(famOf('I28'), 'I28', 8); add(famOf('I30'), 'I30', 5);
            f.layout(); f.render(false); }}""")
        await pg.wait_for_timeout(800)
        res = await pg.evaluate(f"""() => {{ const f = {F}; const me = f.nodeFor('I3');
            const top = me.y + me.h;
            // Lines from Gordon's row to his children: 'M ax,ay V mid H x V top'.
            const ds = f.links.map((l) => l.match(/^M([\\d.-]+),([\\d.-]+)V([\\d.-]+)H([\\d.-]+)V([\\d.-]+)$/)).filter(Boolean)
                .map((m) => m.slice(1).map(Number)).filter((d) => d[1] >= me.y && d[1] <= top + 1);
            const byAnchor = {{}};
            ds.forEach(([ax, ay, mid, x, kt]) => {{ (byAnchor[ax + ',' + mid] = byAnchor[ax + ',' + mid] || {{ ax, ay, mid, xs: [] }}).xs.push(x); }});
            const fams = Object.values(byAnchor);
            let crossings = 0;
            fams.forEach((d) => fams.forEach((e) => {{ if (d === e) return;
                const lo = Math.min(d.ax, ...d.xs), hi = Math.max(d.ax, ...d.xs), inside = (x) => x > lo + 1 && x < hi - 1;
                if (d.mid < e.mid && inside(e.ax)) crossings++;
                if (d.mid > e.mid) e.xs.forEach((x) => {{ if (inside(x)) crossings++; }}); }}));
            return {{ families: fams.length, heights: fams.map((d) => d.mid), kids: fams.map((d) => d.xs.length), crossings }}; }}""")
        print('two big families:', res)
        assert res['families'] == 2 and sorted(res['kids']) == [6, 9], res
        assert len(set(res['heights'])) == 2 and abs(res['heights'][0] - res['heights'][1]) >= 8, 'each family at its own height'
        assert res['crossings'] == 0, "no drop crosses the other family's line"
        await pg.screenshot(path='/tmp/two_marriages.png')
        assert not errs, f'errors {errs}'
        print('two_marriages: ok')
        await b.close()

asyncio.run(main())

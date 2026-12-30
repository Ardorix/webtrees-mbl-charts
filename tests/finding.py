# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
# Me (and Start) on a slow server: the button says “Finding…” at once, a note explains the wait
# after 3 seconds, pressing again meanwhile starts nothing new, and all of it clears afterwards.
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
CHART = B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref='


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1280, 'height': 800})
        await ctx.add_init_script("try { localStorage.setItem('ftv-tour', '1') } catch (e) {}")
        pg = await ctx.new_page()
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))

        # Signed in as the administrator (linked to a person), so the button is Me. With I17 in
        # the center, you aren't on the tree, so Me has to fetch the connection.
        await pg.goto(B + '?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(600)
        await pg.fill('input[name=username]', 'admin'); await pg.fill('input[name=password]', 'admin12345')
        await pg.press('input[name=password]', 'Enter'); await pg.wait_for_load_state('networkidle')
        await pg.goto(CHART + 'I17')
        await pg.wait_for_selector('.ftv-me')
        await pg.wait_for_timeout(1200)
        me = await pg.evaluate("() => document.getElementById('ftv')._ftv.cfg.me")
        assert not await pg.evaluate("(m) => !!document.querySelector('.ftv-card[data-id=\"' + m + '\"]')", me), 'you start off the tree'
        center = 'I17'
        rel_requests = []
        pg.on('request', lambda r: rel_requests.append(r.url) if '/Relationship/' in r.url or '%2FRelationship%2F' in r.url else None)

        async def slow(route):
            await asyncio.sleep(4)
            await route.continue_()
        await pg.route('**/*', lambda route: asyncio.ensure_future(slow(route)) if ('Data' in route.request.url or 'Relationship' in route.request.url) else asyncio.ensure_future(route.continue_()))

        await pg.click('.ftv-me')
        await pg.wait_for_timeout(300)
        s1 = await pg.evaluate("""() => { const b = document.querySelector('.ftv-me');
            return { working: b.classList.contains('ftv-working'), busy: b.getAttribute('aria-busy'), label: b.querySelector('.ftv-me-label').textContent }; }""")
        assert s1['working'] and s1['busy'] == 'true', s1
        assert s1['label'] == 'Finding…', s1

        await pg.click('.ftv-me')   # a second press while working: ignored
        await pg.wait_for_timeout(3200)
        toast = await pg.evaluate("() => { const t = document.querySelector('.ftv-toast'); return { on: t.classList.contains('on'), text: t.textContent }; }")
        assert toast['on'] and 'Still working' in toast['text'], toast

        await pg.wait_for_function("() => !document.querySelector('.ftv-me').classList.contains('ftv-working')", timeout=60000)
        await pg.wait_for_timeout(500)
        s2 = await pg.evaluate("""() => { const b = document.querySelector('.ftv-me'), t = document.querySelector('.ftv-toast');
            return { busy: b.getAttribute('aria-busy'), label: b.querySelector('.ftv-me-label').textContent,
                     toastSlow: t.classList.contains('on') && t.textContent.includes('Still working'),
                     meShown: !!document.querySelector('.ftv-card[data-id="' + document.getElementById('ftv')._ftv.cfg.me + '"]') }; }""")
        assert s2['busy'] is None and s2['label'] == 'Me', s2
        assert not s2['toastSlow'], s2
        assert s2['meShown'], s2
        assert len(rel_requests) == 1, f'expected one relationship request, got {len(rel_requests)}'
        assert not errors, f'errors {errors}'
        print('finding: ok', center, s1, toast['text'], s2)
        await b.close()

asyncio.run(main())

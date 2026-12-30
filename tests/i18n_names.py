# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""Text from webtrees reaches the page as plain text: in Dutch, words such as “echt&shy;genoot”
show without the code (issue #2), and a nickname shows in quotes as webtrees shows it, on the card,
in the panel, in search and in the relationship sentence, whether it was entered the textbook way
or typed into Given names too (issue #3)."""
import asyncio, json, re, subprocess
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
MOD = '_mbl-charts_'
CH = B + '?route=%2Fmodule%2F' + MOD + '%2FChart%2Ffamily&xref='
F = "document.getElementById('ftv')._ftv"
U = lambda action, **q: B + '?route=%2Fmodule%2F' + MOD + '%2F' + action + '%2Ffamily&' + '&'.join(f'{k}={v}' for k, v in q.items())
helper = lambda *a: subprocess.run(['php', 'testuser.php', *a], check=True, capture_output=True)
ENTITY = re.compile(r'&(#\d+|#x[0-9a-f]+|[a-z]+);', re.I)


async def main(style):
    print('--- nickname entered:', style)
    helper('member'); helper('nick', style); helper('lang', 'nl')
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx = await b.new_context(viewport={'width': 1400, 'height': 900})
            await ctx.add_init_script("try { localStorage.setItem('ftv-tour', '1') } catch (e) {}")
            pg = await ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(B + '?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(500)
            await pg.fill('input[name=username]', 'member'); await pg.fill('input[name=password]', 'member12345')
            await pg.press('input[name=password]', 'Enter'); await pg.wait_for_load_state('networkidle')
            await pg.goto(CH + 'I3'); await pg.wait_for_selector('.ftv-card'); await pg.wait_for_timeout(1200)

            wife = await pg.evaluate(f"() => {{ const f = {F}.families['F11']; return f.husb === 'I3' ? f.wife : f.husb; }}")
            get = lambda url: pg.evaluate("(u) => fetch(u).then((r) => r.text())", url)
            texts = {
                'chart page strings': await pg.evaluate(f"() => JSON.stringify({F}.t)"),
                'Data': await get(U('Data', xref='I3')),
                'Person': await get(U('Person', xref='I3')),
                'Relationship': await get(U('Relationship', a=wife, b='I3')),
                'Search': await get(U('Search', q='Gordon')),
            }
            bad = {k: sorted(set(ENTITY.findall(v))) for k, v in texts.items() if ENTITY.search(v)}
            print('entities left:', bad)
            assert not bad, f'HTML entities reached the page: {bad}'
            rel = json.loads(texts['Relationship'])
            print('relationship:', rel['name'], '|', rel['sentence'])
            assert '\u00ad' in rel['name'] or 'echtgeno' in rel['name'], rel['name']
            assert '“Gordy”' in rel['sentence'], rel['sentence']

            card = await pg.evaluate("() => document.querySelector('.ftv-card[data-id=\"I3\"]').innerText")
            print('card:', card.replace('\n', ' / '))
            assert 'Gordon “Gordy” R' in card, 'the card shows the nickname in quotes, where webtrees has it'
            assert not await pg.query_selector('[data-k=nickCards]')
            await pg.click('.ftv-card[data-id="I3"]'); await pg.wait_for_timeout(900)
            panel = await pg.evaluate("() => document.querySelector('.ftv-panel').innerText")
            assert '“Gordy”' in panel, 'and in the panel'
            assert '&shy;' not in panel and '&shy;' not in await pg.evaluate("() => document.body.innerText")
            assert not errs, f'errors {errs}'
            print('i18n_names: ok')
            await b.close()
    finally:
        helper('nick', 'off'); helper('lang', 'en-US')

asyncio.run(main('on'))
asyncio.run(main('givn'))

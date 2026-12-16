# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
from playwright.async_api import async_playwright

B = 'http://127.0.0.1:8080/index.php'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
CHART = B + '?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref='

# Lines from different parents must never share a horizontal stretch, and
# no card may overlap another.
CHECK = """() => {
    const d = document.querySelector('.ftv-links path').getAttribute('d');
    const paths = d.split('M').filter(Boolean);
    const hs = [];
    for (const p of paths) {
        const t = p.match(/[A-Z]?[-\\d.]+(,[-\\d.]+)?/g);
        let [x, y] = t[0].split(',').map(Number);
        const start = Math.round(x) + ',' + Math.round(y);
        for (const tok of t.slice(1)) {
            const c = tok[0], v = Number(tok.slice(1));
            if (c === 'H') { hs.push({ y, a: Math.min(x, v), b: Math.max(x, v), start }); x = v; }
            else if (c === 'V') { y = v; }
        }
    }
    const vs = [];
    for (const p of paths) {
        const t = p.match(/[A-Z]?[-\\d.]+(,[-\\d.]+)?/g);
        let [x, y] = t[0].split(',').map(Number);
        const start = Math.round(x) + ',' + Math.round(y);
        for (const tok of t.slice(1)) {
            const c = tok[0], v = Number(tok.slice(1));
            if (c === 'V') { vs.push({ x, a: Math.min(y, v), b: Math.max(y, v), start }); y = v; } else if (c === 'H') { x = v; }
        }
    }
    let crossings = 0;
    for (const h of hs) for (const v of vs) {
        if (h.start === v.start) continue;
        const vIn = v.x > h.a + 1 && v.x < h.b - 1, vT = v.x >= h.a - 1 && v.x <= h.b + 1;
        const hIn = h.y > v.a + 1 && h.y < v.b - 1, hT = h.y >= v.a - 1 && h.y <= v.b + 1;
        if ((vIn && hT) || (vT && hIn)) crossings++;
    }
    let merges = 0;
    for (let i = 0; i < hs.length; i++) for (let j = i + 1; j < hs.length; j++) {
        const p = hs[i], q = hs[j];
        if (Math.abs(p.y - q.y) < 0.5 && p.start !== q.start && Math.min(p.b, q.b) - Math.max(p.a, q.a) > 1) merges++;
    }
    const r = [...document.querySelectorAll('.ftv-card:not(.ftv-leave)')].map(c => c.getBoundingClientRect());
    let overlaps = 0;
    for (let i = 0; i < r.length; i++) for (let j = i + 1; j < r.length; j++) {
        const a = r[i], b = r[j];
        if (a.left < b.right - 1 && a.right > b.left + 1 && a.top < b.bottom - 1 && a.bottom > b.top + 1) overlaps++;
    }
    const cs = [...document.querySelectorAll('.ftv-card:not(.ftv-leave)')];
    const pairs = [];
    for (let i = 0; i < r.length; i++) for (let j = i + 1; j < r.length; j++) {
        const a = r[i], b = r[j];
        if (a.left < b.right - 1 && a.right > b.left + 1 && a.top < b.bottom - 1 && a.bottom > b.top + 1) pairs.push(cs[i].innerText.split(/\\s+/).slice(0,2).join(' ') + ' X ' + cs[j].innerText.split(/\\s+/).slice(0,2).join(' '));
    }
    return { merges, crossings, overlaps, cards: r.length, pairs, focus: document.querySelector('.ftv-focus').innerText.split(/\\s+/).slice(0,2).join(' ') };
}"""


async def click_sib(pg, name):
    await pg.evaluate("""(name) => {
        const card = [...document.querySelectorAll('.ftv-card')].find(c => c.innerText.replace(/\\n/g, ' ').includes(name));
        const cr = card.getBoundingClientRect();
        let best = null, bd = 1e9;
        for (const b of document.querySelectorAll('.ftv-sibs')) { const r = b.getBoundingClientRect(); const d = Math.hypot(r.left + r.width / 2 - (cr.left + cr.width / 2), r.top - cr.top); if (d < bd) { bd = d; best = b; } }
        best.click();
    }""", name)
    await pg.wait_for_timeout(1300)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1500, 'height': 900}, user_agent=UA)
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
        await pg.evaluate("() => localStorage.setItem('ftv-settings', JSON.stringify({layout:'family', up:4, down:1, siblings:true, compact:true, labels:true}))")
        await pg.reload(); await pg.wait_for_timeout(1400)
        print('start', await pg.evaluate(CHECK))
        # Bartholomew Whitford is the father (left card) of the mother's-side couple: his 4 siblings open to his left.
        await click_sib(pg, 'Stonemason')
        print('Bartholomew sibs', await pg.evaluate(CHECK))
        await click_sib(pg, 'Harold N Halvorsen')
        print('+ Harold sibs', await pg.evaluate(CHECK))
        await click_sib(pg, 'Agnes Louise Whitford')
        print('+ Agnes Louise sibs', await pg.evaluate(CHECK))
        await click_sib(pg, 'Frederick Otto Halvorsen')
        print('+ Frederick sibs', await pg.evaluate(CHECK))
        # open the cousins under Michael Whitford (one of Bartholomew's brothers)
        await pg.evaluate("""() => {
            const card = [...document.querySelectorAll('.ftv-card')].find(c => c.innerText.includes('Michael') && c.innerText.includes('1864'));
            const cr = card.getBoundingClientRect();
            let best = null, bd = 1e9;
            for (const b of document.querySelectorAll('.ftv-more-down')) { const r = b.getBoundingClientRect(); const d = Math.hypot(r.left - cr.right, r.top - cr.bottom); if (d < bd) { bd = d; best = b; } }
            best && best.click();
        }""")
        await pg.wait_for_timeout(1300)
        print('+ cousins', await pg.evaluate(CHECK))
        await pg.click('.ftv-tools .ftv-gear'); await pg.uncheck('input[data-k=compact]'); await pg.wait_for_timeout(1200)
        print('detailed', await pg.evaluate(CHECK))
        print('focus buttons', await pg.evaluate("() => document.querySelectorAll('.ftv-more-focus').length"))
        await pg.mouse.click(5, 800)
        await pg.evaluate("""() => {
            const card = [...document.querySelectorAll('.ftv-card')].find(c => c.innerText.includes('Michael') && c.innerText.includes('1864'));
            const cr = card.getBoundingClientRect();
            let best = null, bd = 1e9;
            for (const b of document.querySelectorAll('.ftv-more-focus')) { const r = b.getBoundingClientRect(); const d = Math.hypot(r.left - cr.right, r.top - cr.bottom); if (d < bd) { bd = d; best = b; } }
            best && best.click();
        }""")
        await pg.wait_for_timeout(1500)
        r = await pg.evaluate(CHECK)
        print('after focus button: focus =', r['focus'], 'cards', r['cards'], 'overlaps', r['overlaps'], 'Daniel shown', await pg.evaluate("() => [...document.querySelectorAll('.ftv-card')].some(c => c.innerText.includes('Daniel'))"))
        await pg.screenshot(path='/home/claude/test/shots/bug-sibs-michael.png')
        await pg.mouse.click(5, 800)
        await pg.click('.ftv-btn >> nth=1'); await pg.wait_for_timeout(700)
        await pg.screenshot(path='/home/claude/test/shots/bug-sibs.png')
        print('errors', errs)
        await b.close()

asyncio.run(main())

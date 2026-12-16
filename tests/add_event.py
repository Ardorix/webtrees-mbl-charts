# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""Add an event menu: lists the common events and opens webtrees' own form."""
import asyncio
from playwright.async_api import async_playwright
B='http://127.0.0.1:8080/index.php'; UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(); c=await b.new_context(viewport={'width':1400,'height':900},user_agent=UA); pg=await c.new_page()
        await pg.add_init_script("try{localStorage.setItem('ftv-tour','1')}catch(e){}")
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(B+'?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(800)
        await pg.fill('input[name=username]','admin'); await pg.fill('input[name=password]','admin12345'); await pg.press('input[name=password]','Enter'); await pg.wait_for_load_state('networkidle')
        await pg.goto(B+'?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref=I1'); await pg.wait_for_timeout(1500)
        await pg.evaluate("()=>document.getElementById('ftv')._ftv.openPanel('I22')"); await pg.wait_for_timeout(1200)
        await pg.click('.ftv-addev summary'); await pg.wait_for_timeout(300)
        print('menu:', await pg.evaluate("()=>[...document.querySelectorAll('.ftv-addev-list a')].map(a=>a.innerText)"))
        el=await pg.query_selector('.ftv-panel'); await el.screenshot(path='/tmp/addev.png')
        href=await pg.evaluate("()=>document.querySelector('.ftv-addev-list a').href")
        await pg.goto(href); await pg.wait_for_timeout(1200)
        print('form page title:', await pg.title(), '| has save:', await pg.evaluate("()=>!!document.querySelector('form button[type=submit]')"))
        print('errors', errs)
        await b.close()
asyncio.run(m())

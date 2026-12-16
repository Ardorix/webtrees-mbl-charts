# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""The brothers-and-sisters button shows its count on first render, even for the top row."""
import asyncio
from playwright.async_api import async_playwright
B='http://127.0.0.1:8080/index.php'
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
CH=B+'?route=%2Fmodule%2F_mbl-charts_%2Fchart%2Ffamily&xref='
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await (await b.new_context(viewport={'width':1400,'height':900},user_agent=UA)).new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.add_init_script("try{localStorage.setItem('ftv-tour','1');localStorage.setItem('ftv-settings',JSON.stringify({up:2,down:0,spouses:'all',compact:true}))}catch(e){}")
    await pg.goto(B+'?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(700)
    await pg.fill('input[name=username]','admin'); await pg.fill('input[name=password]','admin12345'); await pg.press('input[name=password]','Enter'); await pg.wait_for_load_state('networkidle')
    await pg.goto(CH+'I1'); await pg.wait_for_timeout(1800)
    get="() => { const f=document.getElementById('ftv')._ftv; return f.buttons.filter(b=>b.dir==='sibs').map(b=>(f.people[b.id]||{}).name+': '+(b.open?'open':b.count)) }"
    got = await pg.evaluate(get)
    print('first render:', got)
    assert 'Bartholomew Whitford: 4' in got, 'top-row ancestor shows a brothers-and-sisters count before their family is loaded'
    print('errors', errs); assert not errs; await b.close()
asyncio.run(main())

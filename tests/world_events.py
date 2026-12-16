# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""World events on the Timeline: names, marks, bands and tap-to-read."""
import asyncio,sys
from playwright.async_api import async_playwright
B='http://127.0.0.1:8080/index.php'; UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for name,vp in [('desk',{'width':1400,'height':900}),('phone',{'width':390,'height':844})]:
            c=await b.new_context(viewport=vp,user_agent=UA,is_mobile=name=='phone'); pg=await c.new_page()
            await pg.add_init_script("try{localStorage.setItem('ftv-tour','1')}catch(e){}")
            errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.goto(B+'?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(800)
            await pg.fill('input[name=username]','admin'); await pg.fill('input[name=password]','admin12345'); await pg.press('input[name=password]','Enter'); await pg.wait_for_load_state('networkidle')
            await pg.goto(B+'?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref=I1&view=timeline'); await pg.wait_for_timeout(1500)
            n=await pg.evaluate("()=>[document.querySelectorAll('.ftv-tl-chip').length, document.querySelectorAll('.ftv-tl-tick').length, document.querySelectorAll('.ftv-tl-band').length]")
            await pg.evaluate("()=>document.querySelector('.ftv-tl-tick').click()"); await pg.wait_for_timeout(300)
            toast=await pg.evaluate("()=>{const t=document.querySelector('.ftv-toast'); return t? t.innerText:''}")
            jr=await pg.evaluate("()=>(window.MblWorldEvents.find(e=>e[0]===1947)||[])[2]")
            print(name,'chips/ticks/bands',n,'| tap ->',toast,'| errors',errs)
            if name=='phone': await pg.screenshot(path='/tmp/tl-phone.png')
            await c.close()
        await b.close()
asyncio.run(m())

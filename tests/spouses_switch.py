# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""Spouses switch, the Hidden | Shown buttons in the settings, the same switch in the phone menu, and the show-another-generation pills."""
import asyncio
from playwright.async_api import async_playwright
import asyncio
from playwright.async_api import async_playwright
B='http://127.0.0.1:8080/index.php'
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
CHART=B+'?route=%2Fmodule%2F_mbl-charts_%2FChart%2Ffamily&xref='
ST="() => { const f=document.getElementById('ftv')._ftv; const r=f.genInfo?f.genInfo.rows.map(r=>r.gen):[]; return {down:f.settings.down, up:f.settings.up, sp:f.settings.spouses, rows:r, pills:[...document.querySelectorAll('.ftv-genmore button')].map(b=>b.innerText.trim()||'[-]'), downBtns:f.buttons.filter(b=>b.dir==='down').map(b=>b.id), collapsed:[...f.collapsedDown]}; }"

SP="() => { const f=document.getElementById('ftv')._ftv; const sw=document.querySelector('.ftv-spswitch'); return f.settings.spouses+' switch='+(sw&&sw.getAttribute('aria-checked'))+' cards='+document.querySelectorAll('.ftv-card').length; }"
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    for name,vp in [('desk',(1300,800)),('phone',(390,844))]:
      ctx=await b.new_context(viewport={'width':vp[0],'height':vp[1]},user_agent=UA,is_mobile=name=='phone'); pg=await ctx.new_page()
      errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
      await pg.add_init_script("try{localStorage.setItem('ftv-tour','1');if(!localStorage.getItem('x')){localStorage.setItem('x','1');localStorage.setItem('ftv-settings',JSON.stringify({up:2,down:2,spouses:'all',compact:true}))}}catch(e){}")
      await pg.goto(B+'?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(800)
      await pg.fill('input[name=username]','admin'); await pg.fill('input[name=password]','admin12345'); await pg.press('input[name=password]','Enter'); await pg.wait_for_load_state('networkidle')
      await pg.goto(CHART+'I7'); await pg.wait_for_timeout(1500); print(name,'start',await pg.evaluate(SP))
      if name=='desk':
        await (await pg.query_selector('.ftv-bar')).screenshot(path='/tmp/sw-on.png')
        await pg.click('.ftv-spswitch'); await pg.wait_for_timeout(1000); print('off',await pg.evaluate(SP))
        await (await pg.query_selector('.ftv-bar')).screenshot(path='/tmp/sw-off.png')
        await pg.click('.ftv-spswitch'); await pg.wait_for_timeout(1000); print('on',await pg.evaluate(SP))
        await pg.click('.ftv-gear'); await pg.wait_for_timeout(300); await pg.click('.ftv-settings [data-sp=none]'); await pg.wait_for_timeout(1000); print('gear hidden',await pg.evaluate(SP))
        await pg.wait_for_timeout(600); print('gear still open:', await pg.is_visible('.ftv-settings')); await (await pg.query_selector('.ftv-settings')).screenshot(path='/tmp/sw-gear.png'); await pg.click('.ftv-settings [data-sp=all]'); await pg.wait_for_timeout(1000); print('gear one',await pg.evaluate(SP))
        await pg.click('.ftv-spswitch'); await pg.click('.ftv-spswitch'); await pg.wait_for_timeout(1000); print('off/on',await pg.evaluate(SP))
        for w in [761,900]:
          await pg.set_viewport_size({'width':w,'height':800}); await pg.wait_for_timeout(600)
          print(w, await pg.evaluate("() => { const r=document.getElementById('ftv').getBoundingClientRect(), t=document.querySelector('.ftv-tools').getBoundingClientRect(), s=document.querySelector('.ftv-search').getBoundingClientRect(); return {overflow: Math.round(t.right-r.right), searchW: Math.round(s.width)}; }"))
      else:
        await pg.click('.ftv-more-tools'); await pg.wait_for_timeout(300); await pg.screenshot(path='/tmp/sw-phone-menu.png')
        assert await pg.get_attribute('.ftv-toolmenu-sp','aria-checked')=='true'; await pg.click('.ftv-toolmenu-sp'); await pg.wait_for_timeout(1000); print('phone hidden',await pg.evaluate(SP))
        await pg.click('.ftv-more-tools'); await pg.wait_for_timeout(300); assert await pg.get_attribute('.ftv-toolmenu-sp','aria-checked')=='false'; await pg.click('.ftv-toolmenu-sp'); await pg.wait_for_timeout(1000); print('phone one',await pg.evaluate(SP))
      print(name,'errors',errs); await ctx.close()
    await b.close()
async def pills():
  async with async_playwright() as p:
    b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':1400,'height':900},user_agent=UA); pg=await ctx.new_page()
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.add_init_script("try{localStorage.setItem('ftv-tour','1');localStorage.setItem('ftv-settings',JSON.stringify({up:1,down:2,spouses:'none',compact:true}))}catch(e){}")
    await pg.goto(B+'?route=%2Flogin%2Ffamily'); await pg.wait_for_timeout(800)
    await pg.fill('input[name=username]','admin'); await pg.fill('input[name=password]','admin12345'); await pg.press('input[name=password]','Enter'); await pg.wait_for_load_state('networkidle')
    await pg.goto(CHART+'I15'); await pg.wait_for_timeout(1500); print('start', await pg.evaluate(ST))
    for i in range(3):
      await pg.evaluate("() => [...document.querySelectorAll('.ftv-genmore-add')].pop().click()"); await pg.wait_for_timeout(1500); print('more', await pg.evaluate(ST))
    await pg.screenshot(path='/tmp/genclick.png')
    await pg.goto(CHART+'I1'); await pg.wait_for_timeout(1500)
    await pg.evaluate("() => { const f=document.getElementById('ftv')._ftv; f.settings.down=4; f.saveSettings(); }")
    await pg.goto(CHART+'I1'); await pg.wait_for_timeout(1500); print('I1', await pg.evaluate(ST))
    await pg.evaluate("() => [...document.querySelectorAll('.ftv-genmore-less')].pop().click()"); await pg.wait_for_timeout(1500); print('fewer', await pg.evaluate(ST))
    print('errors',errs); await b.close()

asyncio.run(main()); asyncio.run(pills())

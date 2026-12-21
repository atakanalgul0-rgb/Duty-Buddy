import asyncio, sys
from playwright.async_api import async_playwright
URL='http://localhost:8768/index.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':412,'height':880})
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script("try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}")
        await pg.goto(URL); await pg.wait_for_timeout(7000)
        r=await pg.evaluate("""()=>{var c=document.getElementById('todayCard'); var vis=c&&c.offsetHeight>0; return {vis:!!vis, txt:c?c.textContent:'', txtAll:document.body.innerText.indexOf('Pre-shift story')>=0}}""")
        assert not r['vis'],'Today box is visible'
        assert r['txt']=='' and not r['txtAll'],'Today box has content'
        await pg.evaluate("document.querySelectorAll('[class*=tour],[id*=tour],#dbSplash').forEach(e=>e.remove()); localStorage.removeItem('dutybuddy.theme')")
        await pg.get_by_text('Settings',exact=True).last.click(); await pg.wait_for_timeout(800)
        t=await pg.evaluate("document.getElementById('setPg').innerText")
        assert 'Dark mode' in t,'no Dark mode row in Settings'
        ok=await pg.evaluate("(function(){var e=[...document.querySelectorAll('#setPg button.srow')].filter(x=>x.textContent.indexOf('Dark mode')>=0)[0]; if(!e)return false; e.click(); return true})()")
        assert ok,'Dark mode row not found'
        await pg.wait_for_timeout(500)
        th=await pg.evaluate("localStorage.getItem('dutybuddy.theme')")
        assert th=='auto','theme not changed: '+str(th)
        assert not errs,errs
        await b.close(); print('OK no-today-box')
asyncio.run(main())

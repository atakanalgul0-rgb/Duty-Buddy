# Run with the repo's index.html served on :8768.
# A saved Google key stays the AI even when the phone wrongly says "offline" (HarmonyOS view), and the offline phone model is on.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':390,'height':860}); pg=ctx.new_page(); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}; localStorage.setItem('dutybuddy.apikey','AIzaFAKEKEY'); localStorage.setItem('dutybuddy.smart','1'); localStorage.setItem('dutybuddy.local','1'); Object.defineProperty(navigator,'onLine',{get:function(){return false;}});")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}"); pg.wait_for_timeout(6500)
    assert pg.evaluate("()=>document.getElementById('dotSlot').firstChild.className")=='dd-on', 'dot red although a key is saved'
    assert not errs, errs
    print('ai-offline-flag OK'); b.close()

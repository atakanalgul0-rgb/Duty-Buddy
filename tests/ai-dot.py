# Run with the repo's index.html served on :8768. RULE 36: the header dot follows the real AI state and a tap on it says why.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':390,'height':860}).new_page(); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}; localStorage.setItem('dutybuddy.apikey','AIzaFAKEKEY'); localStorage.setItem('dutybuddy.smart','1');")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}"); pg.wait_for_timeout(2500)
    cls=lambda: pg.evaluate("()=>document.getElementById('dotSlot').firstChild.className")
    assert cls()=='dd-on', cls()
    # Google refuses once: paused, dot red, tap says why
    pg.evaluate("()=>window.__T.aiSet(true,Date.now(),'gemini 403')"); pg.wait_for_timeout(6000)
    assert cls()=='dd-off', cls()
    pg.click('#dotSlot'); pg.wait_for_timeout(300)
    t=pg.inner_text('body'); assert 'AI is not online' in t and 'Paused because Google Gemini refused' in t and 'gemini 403' in t and 'Check now' in t, t[-400:]
    pg.evaluate("()=>{document.querySelector('.mmov').remove()}")
    # the pause ends by itself after 3 minutes
    pg.evaluate("()=>window.__T.aiSet(true,Date.now()-181000,'x')"); pg.wait_for_timeout(6000)
    assert cls()=='dd-on', 'pause did not end'
    # no key: red and says so
    pg.evaluate("()=>{localStorage.removeItem('dutybuddy.apikey'); localStorage.setItem('dutybuddy.local','0')}"); pg.wait_for_timeout(6000)
    assert cls()=='dd-off', cls()
    pg.click('#dotSlot'); pg.wait_for_timeout(300); assert 'No AI key is saved' in pg.inner_text('body')
    assert not errs, errs
    print('ai-dot OK'); b.close()

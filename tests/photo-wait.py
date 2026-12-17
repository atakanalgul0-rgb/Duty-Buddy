# Run with the repo's index.html served on :8768.
# Reading a picture on the phone must always clear the "please wait, I am still reading it" state, so tapping Delivery / Sales afterwards works.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':420,'height':860}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    pg.evaluate("()=>{location.hash='sofia'}"); pg.wait_for_timeout(500)
    pg.evaluate("()=>{window.__T.PHPEND.sofia={kind:'delivery',ts:Date.now()}; window.__T.ocrPhotoFlow('sofia',new Blob(['x'],{type:'image/jpeg'}),'add to stock')}")
    pg.wait_for_function("()=>!window.__T.PHPEND.sofia",timeout=60000)
    assert pg.evaluate("()=>window.__T.PHPEND.sofia===undefined"), 'still pending after reading'
    pg.fill('#text','Use the file as a delivery'); pg.click('button.send'); pg.wait_for_timeout(2800)
    t=pg.inner_text('#chatView'); assert 'still reading' not in t, t[-300:]
    assert not errs, errs
    print('photo-wait OK'); b.close()

# Regulars page (Leo): read only, built from guest visits.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':420,'height':860}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    pg.evaluate("""()=>{const c=window.__T.getS().chats.leo;c.guests=[{id:'g1',name:'Sara Khan',vip:false,visits:[{id:'a',date:'2026-11-01',pax:2,spend:800,table:'12'},{id:'b',date:'2026-12-01',pax:4,spend:1600,table:'12'}]},{id:'g2',name:'One Time',visits:[{id:'c',date:'2026-12-01',pax:2,spend:100}]}];location.hash='leo-regulars'}"""); pg.wait_for_timeout(500)
    t=pg.inner_text('#modPg'); assert 'Sara Khan' in t and 'AED 400' in t and 'usually table 12' in t and 'One Time' not in t, t
    assert not errs, errs
    print('regulars OK'); b.close()

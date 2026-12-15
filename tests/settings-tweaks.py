# Sidekick 166: cost % (not margin) in the gauge, no Count mode / Wine costs tiles, scan shows where the wine is.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':420,'height':860}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    pg.evaluate("()=>{location.hash='sofia-info'}"); pg.wait_for_timeout(700)
    t=pg.inner_text('#infoView'); assert 'Count mode' not in t and 'Wine costs' not in t and 'Counting' in t, t[:600]
    id_=pg.evaluate("""()=>{const c=window.__T.getS().chats.sofia;const it=c.inv.filter(i=>i.price&&parseFloat(i.price)>0)[0];it.cost=Math.round(parseFloat(it.price)*0.27);return it.id}""")
    pg.evaluate("(i)=>{location.hash='sofia-margin-'+i}",id_); pg.wait_for_timeout(800)
    t=pg.inner_text('#modPg'); assert '27%' in t, t[:300]
    pg.evaluate("()=>{location.hash='sofia-scan'}"); pg.wait_for_timeout(600)
    code=pg.evaluate("()=>window.__T.getS().chats.sofia.inv.filter(i=>i.code)[0].code")
    pg.evaluate("(c)=>{const q=document.querySelector('#modPg input[type=search]'); q.value=String(c); q.dispatchEvent(new Event('input'))}",code); pg.wait_for_timeout(500)
    t=pg.inner_text('#modPg'); assert 'Where it is' in t and 'In stock:' in t, t[:400]
    assert not errs, errs; print('settings tweaks OK'); b.close()

# Run with the repo's index.html served on :8768.
# RULE 30: going back to a page returns to where you were (scroll position kept per page).
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':420,'height':860}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    pg.evaluate("()=>{location.hash='sofia-cellar'}"); pg.wait_for_timeout(600)
    mx=pg.evaluate("()=>{const e=document.getElementById('modPg'); return e.scrollHeight-e.clientHeight}"); assert mx>400, mx
    pg.evaluate("()=>{document.getElementById('modPg').scrollTop=700}"); pg.wait_for_timeout(200)
    y=pg.evaluate("()=>document.getElementById('modPg').scrollTop"); assert y>300, y
    pg.evaluate("()=>{location.hash='sofia-cellar-e1'}"); pg.wait_for_timeout(500)
    assert pg.evaluate("()=>document.getElementById('modPg').scrollTop")<5
    pg.evaluate("()=>history.back()"); pg.wait_for_timeout(600)
    y2=pg.evaluate("()=>document.getElementById('modPg').scrollTop"); assert abs(y2-y)<30, (y,y2)
    for h,i in [('sofia-stock','stockPg'),('sofia-wines','wines'),('sofia-off','off')]:
        pg.evaluate("(h)=>{location.hash=h}",h); pg.wait_for_timeout(800)
        pg.evaluate("(i)=>{document.getElementById(i).scrollTop=1500}",i); pg.wait_for_timeout(200)
        pg.evaluate("()=>{location.hash='sofia-info'}"); pg.wait_for_timeout(500)
        pg.evaluate("()=>history.back()"); pg.wait_for_timeout(700)
        y3=pg.evaluate("(i)=>document.getElementById(i).scrollTop",i); assert abs(y3-1500)<40,(h,y3)
    # RULE 46: jumping back over several pages (e.g. 'back to cellar' from a shelf page) keeps the place too
    pg.evaluate("()=>{location.hash=''}"); pg.wait_for_timeout(500)
    pg.evaluate("()=>{location.hash='sofia-cellar'}"); pg.wait_for_timeout(700)
    pg.evaluate("()=>{const e=document.getElementById('modPg'); e.style.scrollBehavior='auto'; e.scrollTop=1500}"); pg.wait_for_timeout(300)
    ya=pg.evaluate("()=>document.getElementById('modPg').scrollTop"); assert ya>800, ya
    for h in ('sofia-cellar-s8','sofia-cellar-s8s1'):
        pg.evaluate("(h)=>{location.hash=h}",h); pg.wait_for_timeout(500)
    pg.evaluate("()=>{location.hash='sofia-cellar'}"); pg.wait_for_timeout(900)
    yb=pg.evaluate("()=>document.getElementById('modPg').scrollTop"); assert abs(yb-ya)<40,('ancestor jump',ya,yb)
    # a real tap on a tile, then the round Back button
    pg.evaluate("()=>{const d=[...document.querySelectorAll('#modPg button')].filter(x=>(x.getAttribute('aria-label')||'').indexOf('Swisscave 8')===0)[0]; d.scrollIntoView({block:'center'});}"); pg.wait_for_timeout(300)
    yc=pg.evaluate("()=>document.getElementById('modPg').scrollTop")
    pg.evaluate("()=>{[...document.querySelectorAll('#modPg button')].filter(x=>(x.getAttribute('aria-label')||'').indexOf('Swisscave 8')===0)[0].click()}"); pg.wait_for_timeout(600)
    pg.evaluate("()=>document.getElementById('modBack').click()"); pg.wait_for_timeout(900)
    yd=pg.evaluate("()=>document.getElementById('modPg').scrollTop"); assert abs(yd-yc)<40,('tile tap',yc,yd)
    assert not errs, errs
    print('scroll-back OK',y,y2); b.close()

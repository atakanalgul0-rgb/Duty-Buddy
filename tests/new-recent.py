# NEW divider under an unread message; recent searches. Never changes stock.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':420,'height':860}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    pg.evaluate("()=>{const T=window.__T;T.push('sofia',{from:'bot',text:'Unread one'});T.push('sofia',{from:'bot',text:'Unread two'});T.getS().chats.sofia.unread=2;T.openChat('sofia')}"); pg.wait_for_timeout(500)
    assert pg.evaluate("()=>!!document.getElementById('newDiv')"), 'no NEW divider'
    assert 'NEW' in pg.inner_text('#newDiv')
    pg.evaluate("()=>{const T=window.__T;T.openChat('sofia')}"); pg.wait_for_timeout(300)
    assert not pg.evaluate("()=>!!document.getElementById('newDiv')"), 'divider should go when nothing unread'
    before=pg.evaluate("()=>JSON.stringify(window.__T.getS().chats.sofia.inv.map(i=>i.qty))")
    pg.evaluate("()=>document.getElementById('srchBtn').click()"); pg.fill('#sqIn','Moët'); pg.wait_for_timeout(300)
    pg.evaluate("()=>document.querySelector('#sqRes .sqr').click()"); pg.wait_for_timeout(200)
    pg.fill('#sqIn',''); pg.wait_for_timeout(300)
    assert 'RECENTLY VIEWED' in pg.inner_text('#sqRes'), pg.inner_text('#sqRes')[:80]
    assert before==pg.evaluate("()=>JSON.stringify(window.__T.getS().chats.sofia.inv.map(i=>i.qty))")
    assert not errs, errs
    print('new-recent OK'); b.close()

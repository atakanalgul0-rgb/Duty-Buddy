# Run: python3 -m http.server 8768 in repo root, then python3 tests/glass-rule.py
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':400,'height':800})
    pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("""()=>{const T=window.__T,S=T.getS(); const id=Object.keys(S.chats)[0]; const c=S.chats[id];
      c.inv.push({id:'w1',code:'111',name:'Oyster Bay Sauvignon Blanc',qty:5,open:0,size:750,type:'White'});
      T.openChat(id);
      T.push(id,{from:'bot',text:'Sales',plan:{kind:'sub',outlet:'Ling',lines:[{raw:'Oyster Bay Sauvignon Blanc GL',qty:3,wid:'w1',strong:true,cands:[]},{raw:'Oyster Bay Sauvignon Blanc BT',qty:1,wid:'w1',strong:true,cands:[]}]}}); T.openChat(id);}""")
    pg.wait_for_timeout(600)
    print(pg.locator('.chg .s2').all_inner_texts()); print(pg.locator('.chg .nm').all_inner_texts())
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}"); pg.wait_for_timeout(300)
    print(pg.evaluate("()=>[...document.querySelectorAll('.chg')].map(e=>e.innerText)"))
    pg.screenshot(path='/tmp/s.png')
    pg.locator('button:has-text("Yes, we sold")').first.dispatch_event('click'); pg.wait_for_timeout(600)
    print(pg.evaluate("()=>{const S=window.__T.getS();const c=S.chats[Object.keys(S.chats)[0]];const w=c.inv.filter(x=>x.id==='w1')[0];return [w.qty,w.open,JSON.stringify(c.log.slice(-1))]}"))
    print(pg.locator('.msg, .bub').last.inner_text()[:300]); print(errs)
    r=pg.evaluate("()=>{const S=window.__T.getS();const c=S.chats[Object.keys(S.chats)[0]];const w=c.inv.filter(x=>x.id==='w1')[0];return [w.qty,w.open]}")
    assert r==[3,2], 'GLASS RULE BROKEN: expected [3,2] got %s'%r
    print('glass rule OK')
    # per-type glass sizes: Sparkling 6, Sweet 10 per bottle (sell 3 glasses of each, from 5 bottles)
    pg.evaluate("""()=>{const T=window.__T,S=T.getS();const id=Object.keys(S.chats)[0];const c=S.chats[id];
      c.inv.push({id:'sp',code:'222',name:'Test Spark',qty:5,open:0,size:750,type:'Sparkling'},{id:'sw',code:'333',name:'Test Sweet',qty:5,open:0,size:750,type:'Sweet'});
      T.push(id,{from:'bot',text:'S',plan:{kind:'sub',outlet:'Ling',lines:[{raw:'Test Spark GL',qty:3,wid:'sp',strong:true,cands:[]},{raw:'Test Sweet GL',qty:3,wid:'sw',strong:true,cands:[]}]}}); T.openChat(id);}""")
    pg.wait_for_timeout(600)
    print(pg.evaluate("()=>[...document.querySelectorAll('button')].map(b=>b.innerText).filter(t=>/sold|stock/i.test(t))"))
    pg.locator('button:has-text("Yes, we sold")').last.dispatch_event('click'); pg.wait_for_timeout(600)
    r3=pg.evaluate("()=>{const c=window.__T.getS().chats[Object.keys(window.__T.getS().chats)[0]];const f=i=>{const w=c.inv.filter(x=>x.id===i)[0];return [w.qty,w.open]};return [f('sp'),f('sw')]}")
    assert r3==[[4,3],[4,7]], 'PER-TYPE GLASS RULE BROKEN: got %s'%r3
    print('per-type glass sizes OK')

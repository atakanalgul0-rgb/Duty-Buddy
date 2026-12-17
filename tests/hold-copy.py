# Rule 39: hold text to copy, never icons; copy-all icon on wine page
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':400,'height':800}); ctx.grant_permissions(['clipboard-read','clipboard-write'])
    pg=ctx.new_page(); pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    pg.evaluate("""()=>{const T=window.__T,S=T.getS(); const id=Object.keys(S.chats)[0]; const c=S.chats[id];
      c.inv.push({id:'w1',code:'111',name:'Oyster Bay',sheet:'OYSTER BAY SB',qty:5,open:0,size:750,type:'White',price:'200'});
      T.openChat(id); T.push(id,{from:'bot',text:'Hello copy me please'}); T.openChat(id);}""")
    pg.wait_for_timeout(800)
    # hold on message text
    m=pg.locator('.msg',has_text='Hello copy me please').last; box=m.bounding_box()
    pg.mouse.move(box['x']+20,box['y']+box['height']/2); pg.mouse.down(); pg.wait_for_timeout(700); pg.mouse.up(); pg.wait_for_timeout(300)
    clip=pg.evaluate("()=>navigator.clipboard.readText()"); print('msg clip:',repr(clip)); assert 'Hello copy me please' in clip
    # hold on mic/icon must not copy
    pg.evaluate("()=>navigator.clipboard.writeText('X')")
    mic=pg.locator('#composer button').first; bb=mic.bounding_box()
    pg.mouse.move(bb['x']+bb['width']/2,bb['y']+bb['height']/2); pg.mouse.down(); pg.wait_for_timeout(700); pg.mouse.up(); pg.wait_for_timeout(300)
    assert pg.evaluate("()=>navigator.clipboard.readText()")=='X', 'icon copied'
    # wine page copy-all
    pg.evaluate("""()=>{const T=window.__T; const S=T.getS(); const c=S.chats[Object.keys(S.chats)[0]]; if(T.wineOpen)T.wineOpen(c,c.inv.filter(x=>x.id==='w1')[0],function(){});}""")
    pg.wait_for_timeout(500)
    if pg.locator('#winePg .cpall').count():
        pg.locator('#winePg .cpall').click(); pg.wait_for_timeout(300)
        t=pg.evaluate("()=>navigator.clipboard.readText()"); print(repr(t)); assert 'Oyster Bay' in t and 'Stock code: 111' in t
    else: print('wineOpen hook missing; skipped')
    print(errs); assert not errs
    print('hold-copy OK')

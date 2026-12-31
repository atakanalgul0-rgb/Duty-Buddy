# RULE 11: Leo (Guest Relations Manager) finds every product of Sofia and James by name or code, adds it to his OWN stock, and no amount ever goes from one manager to another.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':393,'height':852}); c.add_init_script("window.__DB_TEST__=o=>{window.__T=Object.assign(window.__T||{},o)};localStorage.setItem('dutybuddy.tour','1')"); c.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort())
    pg=c.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e))); pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6000); D=pg.evaluate
    D("""()=>{const S=__T.getS().chats; S.sofia.inv.push({id:'s1',code:'990110523',name:'Mozärt & Chandler, Brut Royal, France',sheet:'MOET BRUT',qty:4168,open:2,pmax:60,price:700,cost:200,type:'Sparkling',size:750},{id:'s2',code:'990119999',name:'Zeta Riesling',qty:17,price:300,type:'White',size:750});
      S.james.inv.push({id:'j1',code:'990555111',name:'Zorba Gin',qty:7346,price:90,size:700}); S.marco.inv=[{id:'m1',code:'777000111',name:'Zucchini baby',qty:9}]; S.leo.inv=[]; S.leo.feedback=[]}""")
    oth=lambda:D("()=>JSON.stringify(['sofia','james','marco'].map(k=>__T.getS().chats[k].inv))"); leo=lambda:D("()=>__T.getS().chats.leo.inv.map(i=>[i.code,i.name,i.qty])"); o0=oth()
    # search in the chat: found by name and by code, from both lists, without their amounts, kitchen stays out
    for q,n in(('mozart','Mozärt'),('990110523','Mozärt'),('zorba','Zorba Gin'),('990555111','Zorba Gin')):
        r=D("q=>__T.sqItems('leo',q).filter(x=>x.it).map(x=>[x.t,x.s,JSON.stringify(x.chips),x.lib||0])",q); assert r and r[0][0].startswith(n) and r[0][3]==1,(q,r); assert '4168' not in r[0][1]+r[0][2] and '7346' not in r[0][1]+r[0][2],r
    assert not any('Zucchini' in x for x in D("()=>__T.sqItems('leo','zucchini').map(x=>x.t)"))
    # typed: code, short text, whole name with commas and &: always a stock card, never a guest note
    for t,q in(('990110523 x 2 add to stock',2),('990555111 x 4 received',4),('Zorba Gin x 1 add to stock',1),('Mozärt & Chandler, Brut Royal, France x 3 add to stock',3)):
        m=D("t=>{const r=__T.respond('leo',t)[0];return r.chg?r.chg.lines.map(l=>[l.name,l.qty]):r.text}",t); assert isinstance(m,list) and len(m)==1 and m[0][1]==q,(t,m)
    assert D("()=>(__T.getS().chats.leo.feedback||[]).length")==0 and leo()==[]
    g=D("()=>{const r=__T.respond('leo','Moet x 2 add to stock')[0];return [r.text,(r.sug||[]).map(x=>x.text)]}"); assert len(g[1])>1 and all(x.endswith('x 2 add to stock') for x in g[1]),g
    # stock page: search, Add, own number
    D("()=>{location.hash='leo-stock'}"); pg.wait_for_timeout(700); s=pg.locator('input[type=text][aria-label="Search stock"], input[aria-label="Search stock"]').first; s.fill('990110523'); pg.wait_for_timeout(300); pg.click('[data-lib="990110523"]'); pg.fill('#libQ','3'); pg.click('#libAdd'); pg.wait_for_timeout(400)
    s.fill('990555111') ; pg.wait_for_timeout(300); pg.click('[data-lib="990555111"]'); pg.fill('#libQ','2'); pg.click('#libAdd'); pg.wait_for_timeout(400)
    assert leo()==[['990110523','Mozärt & Chandler, Brut Royal, France',3],['990555111','Zorba Gin',2]],leo(); assert oth()==o0
    x=D("()=>__T.getS().chats.leo.inv[0]"); assert x['price']==700 and x.get('open')==0 and 'pmax' not in x,x
    # a second add goes to the same line; sold takes only his own; nothing of the others moves
    D("()=>{const T=__T,S=T.getS(),a=T.A.filter(x=>x.id==='leo')[0]; T.doChange(a,S.chats.leo,'Add 2 990110523','add'); T.doChange(a,S.chats.leo,'Sold 1 Zorba Gin','sub')}"); assert [i[2] for i in leo()]==[5,1],leo(); assert oth()==o0
    # Sofia adds a product and changes a price: he finds it at once, his amounts stay; her sale does not touch him
    D("()=>{const S=__T.getS().chats; S.sofia.inv.push({id:'s3',code:'990118888',name:'Quill Malbec',qty:6,price:250,type:'Red'}); const m=S.sofia.inv.find(i=>i.id==='s1'); m.price=750; m.qty=12; S.james.inv.push({id:'j2',code:'990555222',name:'Quartz Vodka',qty:8,price:80}); __T.libFresh('leo')}")
    assert D("()=>__T.sqItems('leo','quill')[0].t")=='Quill Malbec' and D("()=>__T.sqItems('leo','990555222')[0].t")=='Quartz Vodka'; assert D("()=>__T.getS().chats.leo.inv[0].price")==750 and [i[2] for i in leo()]==[5,1]
    # his product never shows up at Sofia or James
    D("()=>{const T=__T,S=T.getS(),a=T.A.filter(x=>x.id==='leo')[0]; T.doChange(a,S.chats.leo,'Add 7 Leo only cider','add')}"); assert not D("()=>['sofia','james'].some(k=>__T.getS().chats[k].inv.some(i=>/cider/i.test(i.name)))")
    pg.screenshot(path='/tmp/gms.png'); assert not er,er; print('gm search OK')

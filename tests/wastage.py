# Run with the repo's index.html served on :8768.
# RULE 35: wastage. corked/oxidised/expired never touch stock (record only); spoiled/flat/broken/spilled take it out after Save; guest return/staff/other ask.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':420,'height':860}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    info=pg.evaluate("""()=>{const c=window.__T.getS().chats.sofia; const it=c.inv.filter(i=>i.code&&i.qty>=8&&(i.open||0)===0)[0]; it.qty=10; return {id:it.id,code:String(it.code),name:it.name}}""")
    code=info['code']
    def q(): return pg.evaluate("(id)=>window.__T.getS().chats.sofia.inv.filter(i=>i.id===id)[0].qty",info['id'])
    def card(text):
        return pg.evaluate("(t)=>{const T=window.__T,c=T.getS().chats.sofia,a=null; return T.wsParse(c,t)}",text)
    # parsing: order free, spaces and dashes
    L=card(code+' x 2 corked'); assert L and L[0]['why']=='corked' and L[0]['qty']==2 and L[0]['sid']==info['id'], L
    L=card('corked '+code+' 1'); assert L[0]['why']=='corked' and L[0]['qty']==1, L
    # typed without accents it is the same wine, so a broken bottle really leaves the stock
    L=card('Dom Perignon Brut 2015 x 1 broken')[0]; assert L['sid'] and 'P\u00e9rignon' in L['name'] and L['unit']=='bottle', L
    L=card('Moet Chandon Brut Imperial x 1 broken')[0]; assert L['opts'] and all('Mo\u00ebt' in o['name'] for o in L['opts']), L
    L=card('sugar 15 gram spilled')[0]; assert L['qty']==15 and L['unit']=='g' and L['why']=='spilled' and not L['sid'], L
    L=card('sugar - 15 gram - wastage')[0]; assert L['qty']==15 and L['unit']=='g' and L['why'] is None, L
    L=card('wastage milk 2 litre spoiled')[0]; assert L['unit']=='l' and L['qty']==2 and L['why']=='spoiled', L
    L=card(code+' 3 glasses broken')[0]; assert L['unit']=='glass' and L['qty']==3 and L['why']=='broken', L
    # the typed commands that must stay stock commands are not caught
    assert pg.evaluate("(t)=>!!window.__T.wsHandle(null,window.__T.getS().chats.sofia,'sofia',t)",code+' x 1 sold')==False
    # 1. corked: card, Save, stock same, record only
    def typed(t):
        pg.evaluate("(t)=>{location.hash='sofia'; }",t); pg.wait_for_timeout(300)
        pg.evaluate("(t)=>{window.__T.respond&&0; const i=document.querySelector('#msgInput, textarea'); }",t)
    def send(t):
        pg.evaluate("(t)=>{const c=window.__T.getS().chats.sofia; const r=window.__T.wsHandle(null,c,'sofia',t); return r}",t)
    def run(t):
        # go through the real chat flow
        pg.evaluate("()=>{location.hash='sofia'}"); pg.wait_for_timeout(400)
        pg.fill('#text',t); pg.click('button.send'); pg.wait_for_timeout(2600)
    def click(label):
        n=pg.evaluate("(l)=>{const b=[...document.querySelectorAll('#chatView button')].filter(b=>b.innerText.trim()===l).pop(); if(!b)return 0; b.click(); return 1}",label); pg.wait_for_timeout(500); return n
    run(code+' x 1 corked')
    t=pg.inner_text('#chatView'); assert 'Stock stays the same' in t and 'Save wastage' in t, t[-400:]
    assert click('Save wastage'); assert q()==10, 'CORKED CHANGED STOCK'
    w=pg.evaluate("()=>window.__T.getS().chats.sofia.waste"); assert len(w)==1 and w[0]['why']=='corked' and w[0]['take']==False, w
    # 2. flat: taken out
    run(code+' 2 flat'); assert 'Will be taken out of stock' in pg.inner_text('#chatView'); assert click('Save wastage'); assert q()==8, q()
    # 3. guest return asks, save blocked until chosen
    run(code+' 1 guest return'); t=pg.inner_text('#chatView'); assert 'Take it out of stock?' in t and 'Choose the missing parts first' in t, t[-300:]
    assert click('No, record only'); assert click('Save wastage'); assert q()==8, 'RECORD ONLY CHANGED STOCK'
    run(code+' 1 guest return'); assert click('Yes, take out'); assert click('Save wastage'); assert q()==7, q()
    # 4. free item (not in stock): record only; missing reason shows chips
    run('sugar 15 gram wastage'); t=pg.inner_text('#chatView'); assert 'Choose the reason' in t, t[-200:]
    assert click('Spilled'); assert 'Not in the stock list' in pg.inner_text('#chatView'); assert click('Save wastage')
    w=pg.evaluate("()=>window.__T.getS().chats.sofia.waste"); assert w[-1]['name']=='Sugar' and w[-1]['unit']=='g' and w[-1]['take']==False, w[-1]
    # page + export rows
    pg.evaluate("()=>{location.hash='sofia-wastage'}"); pg.wait_for_timeout(500)
    t=pg.inner_text('#modPg'); assert 'Sugar' in t and 'NOT TAKEN' in t.upper() and 'TAKEN FROM STOCK' in t.upper(), t[:400]
    assert not pg.evaluate("()=>document.getElementById('pfab').hidden"), 'fab on wastage'
    # count report columns
    r=pg.evaluate("""(a)=>{const T=window.__T,c=T.getS().chats.sofia; const r=T.celStore?0:0; return 1}""",info)
    rows=pg.evaluate("""(a)=>{const T=window.__T,c=T.getS().chats.sofia, r=c.cellar||(c.cellar={}); const sn={t:Date.now()+5000,date:'2026-12-31',all:[{c:a.code,n:a.name,e:10,q:9}]}; c.waste.push({id:'x',ts:Date.now(),date:'2026-12-31',name:a.name,sid:a.id,code:a.code,qty:1,unit:'bottle',why:'corked',take:false}); try{r.mc=r.mc||{lists:{},reps:[]}; return T.cnMatchRows(c,r,sn);}catch(e){return String(e)}}""",info)
    assert isinstance(rows,list) and rows and 'Corked' in rows[0]['w'] and rows[0]['d']==-1, rows
    assert not errs, errs
    print('wastage OK'); b.close()

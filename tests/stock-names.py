# Run with the repo's index.html served on :8768.
# RULE 60 (step 2 of "Stock codes and counting", Sidekick 201):
#  - Add to stock asks Stock code, Stock name, Menu name (optional); a stock name is required, a code too unless "Add without a code";
#  - an item without a menu name shows its stock name (it.nmAuto) and the wine page says "No menu name yet";
#  - the mark goes when a menu name is typed; the name follows a changed stock name; it survives a reload;
#  - one shared search finds an item by menu name, stock name and code everywhere, and a cut list says "Showing X of Y".
from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':390,'height':844}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6000)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")

    # --- the add sheet ---
    pg.evaluate("()=>{const c=__T.getS().chats.sofia; window.__added=null; __T.stockAddSheet('sofia',c,'',function(it){window.__added=it.id;});}")
    pg.wait_for_timeout(500)
    labels=pg.evaluate("()=>[...document.querySelectorAll('input')].filter(i=>i.offsetParent&&['saCode','saStock','saMenu','saQty'].includes(i.id)).map(i=>i.id)")
    assert labels==['saCode','saStock','saMenu','saQty'], labels
    pg.locator('#saCode').fill('299990001'); pg.locator('#saAdd').click(); pg.wait_for_timeout(300)
    assert pg.evaluate("()=>window.__added")==None, 'no stock name must be refused'
    pg.locator('#saStock').fill('RED  CHATEAU TESTVILLE GRAND CRU 2018 750ML/BT'); pg.locator('#saQty').fill('4')
    pg.screenshot(path='/tmp/add-sheet.png')
    pg.locator('#saAdd').click(); pg.wait_for_timeout(400)
    r=pg.evaluate("()=>{const c=__T.getS().chats.sofia,it=c.inv.filter(i=>i.id===window.__added)[0]; return it&&{name:it.name,sheet:it.sheet,code:it.code,nm:!!it.nmAuto,qty:it.qty}}")
    print('added',r)
    assert r and r['name']=='RED CHATEAU TESTVILLE GRAND CRU 2018 750ML/BT' and r['sheet']==r['name'] and r['code']=='299990001' and r['nm'] and r['qty']==4, r

    # code already used is refused; without a code is allowed
    pg.evaluate("()=>{const c=__T.getS().chats.sofia; window.__added=null; __T.stockAddSheet('sofia',c,'',function(it){window.__added=it.id;});}"); pg.wait_for_timeout(400)
    pg.locator('#saCode').fill('299990001'); pg.locator('#saStock').fill('WHITE OTHER TEST 750ML'); pg.locator('#saAdd').click(); pg.wait_for_timeout(300)
    assert pg.evaluate("()=>window.__added")==None, 'used code must be refused'
    pg.locator('#saCode').fill(''); pg.locator('#saAdd').click(); pg.wait_for_timeout(300)
    assert pg.evaluate("()=>window.__added")==None, 'empty code needs Add without a code'
    pg.locator('#saNoCode').click(); pg.wait_for_timeout(400)
    nc=pg.evaluate("()=>{const it=__T.getS().chats.sofia.inv.filter(i=>i.id===window.__added)[0]; return it&&[it.code,it.name,!!it.nmAuto]}")
    assert nc==['','WHITE OTHER TEST 750ML',True], nc

    # --- the shared search finds the item by every name and the code ---
    r=pg.evaluate("""()=>{const T=__T,c=T.getS().chats.sofia,id=c.inv.filter(i=>i.code==='299990001')[0].id,o={};
      const qs=['299990001','testville','chateau testville 2018','TESTVILLE GRAND CRU'];
      o.ss=qs.map(q=>T.stockSearch(c.inv,q,10).some(i=>i.id===id));
      o.prof=qs.map(q=>T.profileSearch('sofia',q).some(x=>/TESTVILLE/.test(x.name)));
      o.sq=qs.map(q=>T.sqItems('sofia',q).some(x=>x.it&&x.it.id===id));
      o.sqSub=(T.sqItems('sofia','299990001').filter(x=>x.it&&x.it.id===id)[0]||{}).s;
      o.match=T.mcLookup(c,'testville grand cru').some(x=>x.it.id===id);
      const pool=[{stock:'RED CHATEAU TESTVILLE GRAND CRU 2018 750ML/BT',code:'299990001',menu:''},{stock:'OTHER',code:'1',menu:'Other'}];
      o.tr=T.trFind(pool,'testville').length===1&&T.trFind(pool,'299990001').length===1;
      // a cut list knows how many there are
      const all=T.stockSearch(c.inv,'champagne',5); o.cut=[all.length,all.total];
      return o}""")
    print(json.dumps(r,ensure_ascii=False))
    assert all(r['ss']) and all(r['prof']) and all(r['sq']) and r['match'] and r['tr'], r
    assert 'Code 299990001' in r['sqSub'], r['sqSub']
    assert r['cut'][0]==5 and r['cut'][1]>5, r['cut']

    # "Showing X of Y" on screen: the composer search
    pg.evaluate("location.hash='sofia'"); pg.wait_for_timeout(900)
    pg.evaluate("()=>{const T=__T,c=T.getS().chats.sofia; for(let k=0;k<70;k++)c.inv.push({id:'zz'+k,code:'29998'+String(k).padStart(4,'0'),name:'Zztest Wine '+k,sheet:'ZZTEST WINE '+k,qty:1,open:0,size:750,type:'Red'});}")
    n=pg.evaluate("()=>__T.sqItems('sofia','zztest').stkMore")
    assert n and n['n']==60 and n['t']==70, n
    pg.evaluate("()=>{for(let k=0;k<70;k++){const c=__T.getS().chats.sofia; c.inv=c.inv.filter(i=>!/^zz/.test(i.id));}}")

    # --- wine page: "No menu name yet"; typing a menu name removes the mark ---
    pg.evaluate("()=>{const c=__T.getS().chats.sofia,it=c.inv.filter(i=>i.code==='299990001')[0]; __T.wineOpen(c,it,function(){});}"); pg.wait_for_timeout(700)
    assert pg.locator('.nmy:visible').count()>=1, 'No menu name yet under the name'
    assert 'No menu name yet' in pg.evaluate("()=>document.body.innerText")
    pg.screenshot(path='/tmp/no-menu-name.png')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.evaluate("()=>{const c=__T.getS().chats.sofia,it=c.inv.filter(i=>i.code==='299990001')[0]; document.querySelectorAll('.fpov,.fp-ov').forEach(x=>x.remove()); __T.wineEditSheet(c,it,function(){});}"); pg.wait_for_timeout(600)
    assert pg.locator('#weMenu').input_value()=='', 'the menu field starts empty for an item without a menu name'
    # stock name change: the shown name follows
    pg.locator('#weStock').fill('RED CHATEAU TESTVILLE GRAND CRU 2018 MAGNUM'); pg.locator('button:visible',has_text='Save').last.click(); pg.wait_for_timeout(500)
    r=pg.evaluate("()=>{const it=__T.getS().chats.sofia.inv.filter(i=>i.code==='299990001')[0]; return [it.name,!!it.nmAuto]}")
    assert r==['RED CHATEAU TESTVILLE GRAND CRU 2018 MAGNUM',True], r
    # survives a reload
    pg.wait_for_timeout(1500); pg.reload(); pg.wait_for_timeout(6000)
    r=pg.evaluate("()=>{const it=__T.getS().chats.sofia.inv.filter(i=>i.code==='299990001')[0]; return it&&[it.name,!!it.nmAuto,it.sheet]}")
    assert r==['RED CHATEAU TESTVILLE GRAND CRU 2018 MAGNUM',True,'RED CHATEAU TESTVILLE GRAND CRU 2018 MAGNUM'], r
    # a typed menu name removes the mark
    pg.evaluate("()=>{const c=__T.getS().chats.sofia,it=c.inv.filter(i=>i.code==='299990001')[0]; __T.wineEditSheet(c,it,function(){});}"); pg.wait_for_timeout(600)
    pg.locator('#weMenu').fill('Château Testville'); pg.locator('button:visible',has_text='Save').last.click(); pg.wait_for_timeout(500)
    r=pg.evaluate("()=>{const it=__T.getS().chats.sofia.inv.filter(i=>i.code==='299990001')[0]; return [it.name,!!it.nmAuto]}")
    assert r[1] is False and r[0].startswith('Château Testville'), r
    # found by the old stock name still
    assert pg.evaluate("()=>__T.stockSearch(__T.getS().chats.sofia.inv,'testville magnum',5).some(i=>i.code==='299990001')")
    assert not errs, errs
    print('stock-names OK')
    b.close()

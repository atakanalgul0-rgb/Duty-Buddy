# Run with the repo's index.html served on :8768.
# RULE 46: up / down arrows next to a wine move it on its shelf (shelf page and Counting list). Order stays after redraw,
# counted numbers go with the wine, stock is never changed, view-only hides the arrows.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':420,'height':860}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    info=pg.evaluate("""()=>{const T=window.__T,c=T.getS().chats.sofia,r=T.celStore(c);
      const its=c.inv.slice(0,4); const u=r.units.filter(u=>u.b==='e')[0]; r.units.forEach(x=>x.sh.forEach(h=>{h.w=[]})); r.mc=null; r.cnt={cq:{},sd:{}};
      u.sh[0].w=[0,1,2].map(k=>({id:'w'+k,wid:its[k].id,n:its[k].name,q:1}));
      u.sh[1].w=[{id:'w3',wid:its[3].id,n:its[3].name,q:1}];
      T.mcStore(r); window.__before=JSON.stringify(c.inv.map(i=>[i.id,i.qty]));
      return {u:u.id,sid:u.sh[0].id,names:its.map(i=>i.name)}}""")
    names=info['names']
    # ---- shelf page: move wine 0 down
    pg.evaluate("(s)=>{location.hash='sofia-cellar-'+s}",info['sid']); pg.wait_for_timeout(600)
    dn=pg.query_selector_all('#modPg [data-wmv=down]'); up=pg.query_selector_all('#modPg [data-wmv=up]')
    assert len(dn)==3 and len(up)==3, (len(dn),len(up))
    assert up[0].is_disabled() and dn[2].is_disabled() and not dn[0].is_disabled()
    dn[0].click(); pg.wait_for_timeout(400)
    order=pg.evaluate("()=>window.__T.celStore(window.__T.getS().chats.sofia).units.filter(u=>u.b==='e')[0].sh[0].w.map(w=>w.n)")
    assert order==[names[1],names[0],names[2]], order
    # ---- Counting list follows, and the move works there too
    pg.evaluate("(u)=>{location.hash='sofia-counting-c'+u}",info['u']); pg.wait_for_timeout(600)
    ins=pg.query_selector_all('#modPg input'); ins[1].fill('7'); pg.wait_for_timeout(600)   # count wine at row 2 (= names[0])
    rows=pg.evaluate("()=>[...document.querySelectorAll('#modPg .card b')].map(b=>b.innerText)")
    assert rows.index(names[1])<rows.index(names[0])<rows.index(names[2]), rows
    pg.query_selector_all('#modPg [data-wmv=up]')[2].click(); pg.wait_for_timeout(500)     # move 3rd (names[2]) up
    res=pg.evaluate("""()=>{const T=window.__T,c=T.getS().chats.sofia,r=T.celStore(c);const u=r.units.filter(u=>u.b==='e')[0];
      const l=T.mcStore(r).lists[u.id]; return {shelf:u.sh[0].w.map(w=>w.n),list:l.map(x=>x.n),q:l.map(x=>x.q),s:l.map(x=>x.s)}}""")
    assert res['shelf']==[names[1],names[2],names[0]], res
    assert res['list'][:3]==[names[1],names[2],names[0]], res
    assert res['q'][:3]==[None,None,7], res          # counted 7 went with its wine
    assert res['s']==[1,1,1,2], res
    # redraw keeps the order (route away and back)
    pg.evaluate("()=>{location.hash='sofia-counting'}"); pg.wait_for_timeout(400); pg.evaluate("(u)=>{location.hash='sofia-counting-c'+u}",info['u']); pg.wait_for_timeout(500)
    rows=pg.evaluate("()=>[...document.querySelectorAll('#modPg .card b')].map(b=>b.innerText)")
    assert rows.index(names[1])<rows.index(names[2])<rows.index(names[0]), rows
    # single wine on shelf 2: arrows exist but are both disabled
    last=pg.query_selector_all('#modPg [data-wmv=up]')[3]; assert last.is_disabled()
    # stock untouched
    assert pg.evaluate("()=>JSON.stringify(window.__T.getS().chats.sofia.inv.map(i=>[i.id,i.qty]))")==pg.evaluate("()=>window.__before"), 'ORDER CHANGED STOCK'
    assert not errs, errs
    print('wine-order OK'); b.close()

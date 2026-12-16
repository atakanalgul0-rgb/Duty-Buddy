# Run with the repo's index.html served on :8768.
# RULE 32: the month-end count lists follow the wines on the shelves; counted numbers stay; stock is never changed.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':420,'height':860}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    res=pg.evaluate("""()=>{const T=window.__T,c=T.getS().chats.sofia,r=T.celStore(c); const its=c.inv.slice(0,4); const before=c.inv.map(i=>[i.id,i.qty]);
      const u=r.units.filter(u=>u.b==='e')[0]; r.units.forEach(x=>x.sh.forEach(h=>{h.w=[]})); r.mc=null;
      u.sh[0].w=[{id:'a1',wid:its[0].id,n:its[0].name,q:null},{id:'a2',wid:its[1].id,n:its[1].name,q:null}];
      let mc=T.mcStore(r); let l=mc.lists[u.id]; const o={n0:l.length};
      l[0].q=3;                                  // counted one
      u.sh[1].w=[{id:'a3',wid:its[2].id,n:its[2].name,q:null}];   // new wine put on shelf 2
      u.sh[0].w=u.sh[0].w.filter(w=>w.wid!==its[1].id);            // wine 2 taken away (not counted)
      mc=T.mcStore(r); l=mc.lists[u.id]; o.names=l.map(x=>x.wid===its[0].id?'A':x.wid===its[2].id?'C':x.wid===its[1].id?'B':'?'); o.q=l.map(x=>x.q); o.s=l.map(x=>x.s);
      l.push({id:'m1',wid:its[3].id,n:its[3].name,q:null,man:true}); mc=T.mcStore(r); o.manual=mc.lists[u.id].some(x=>x.id==='m1');
      o.stock=JSON.stringify(c.inv.map(i=>[i.id,i.qty]))===JSON.stringify(before); return o}""")
    assert res['n0']==2, res
    assert res['names']==['A','C'], res
    assert res['q']==[3,None], res
    assert res['s']==[1,2], res
    assert res['manual'] and res['stock'], res
    assert not errs, errs
    print('count-from-shelves OK'); b.close()

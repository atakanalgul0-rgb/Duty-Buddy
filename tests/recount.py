# Run with the repo's index.html served on :8768.
# RULE 62 (step 4 of "Stock codes and counting", Sidekick 203): recount.
#  - BUILD test 7: stock 6, not counted: asked; no answer = "Use as stock" does nothing; "Yes, it is 0" = 0;
#  - BUILD test 8: first count 4, recount 5: stock 5, never 9, and the report keeps "4 -> 5";
#  - BUILD test 11: closed in the middle: the answers are still there;
#  - partly counted: "0 there" keeps what was counted; stock 0 and not counted: not asked, stays 0;
#  - a sale typed between the count and the recount is taken off once; a changed count asks again; open glasses are part of the stock.
import sys
from playwright.sync_api import sync_playwright
SHOT=sys.argv[1] if len(sys.argv)>1 else None
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':390,'height':844}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("""(function(){var D=Date,off=(function(){var n=new D(),t=new D(n);t.setHours(18,30,0,0);return t-n;})(); function F(){var a=[].slice.call(arguments); return a.length?new (Function.prototype.bind.apply(D,[null].concat(a)))():new D(D.now()+off);} F.prototype=D.prototype; F.now=function(){return D.now()+off;}; F.parse=D.parse; F.UTC=D.UTC; window.Date=F;})();""")
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6500)
    # only nine items have stock: 0 short(4 of 10) 1 extra 2 not counted(6) 3 part 4 stock 0 5 ok 6 short, sold later 7 not in a location 8 ok with open glasses
    I=pg.evaluate("""()=>{const T=window.__T,c=T.getS().chats.sofia,r=T.celStore(c),us=r.units.filter(u=>u.b==='e'); r.units.forEach(x=>x.sh.forEach(h=>{h.w=[]})); r.mc=null; c.log=[];
      const its=c.inv.filter(i=>i.code&&i.type==='Red').slice(0,9); c.inv.forEach(i=>{i.qty=0;i.open=0}); [10,3,6,8,0,5,10,2,4].forEach((n,k)=>{its[k].qty=n; delete its[k].gml; delete its[k].pmax; its[k].size=750}); its[8].open=2;
      [0,1,2,3,4,5,6,8].forEach(k=>us[0].sh[0].w.push({id:'a'+k,wid:its[k].id,n:its[k].name,q:null})); us[1].sh[0].w.push({id:'b3',wid:its[3].id,n:its[3].name,q:null});
      const mc=T.mcStore(r); const v=[4,5,null,6,null,5,8,null,4.4]; mc.lists[us[0].id].forEach(x=>{const k=its.findIndex(i=>i.id===x.wid); x.q=v[k];}); T.save(); return its.map(i=>i.id)}""")
    def q(): return pg.evaluate("(I)=>I.map(i=>{const w=__T.getS().chats.sofia.inv.find(x=>x.id===i); return [w.qty,w.open||0]})",I)
    def go(h): pg.evaluate("location.hash='sofia'"); pg.wait_for_timeout(300); pg.evaluate("(h)=>{location.hash=h}",h); pg.wait_for_timeout(700)
    def rc(k): return pg.locator('[data-rc="%s"]'%I[k])
    s0=q(); go('sofia-counting')
    pg.locator('#cnStock button',has_text='I finished the count').click(); pg.wait_for_timeout(500); pg.locator('.mmbox button',has_text='Finish').first.click(); pg.wait_for_timeout(700)
    btns=pg.locator('#cnStock button').all_inner_texts(); assert btns==['Recount · 6','Use as stock'], btns
    if SHOT: pg.screenshot(path=SHOT+'step4-result.png')
    # no answer yet: Use as stock only opens the recount
    pg.locator('#cnStock button',has_text='Use as stock').click(); pg.wait_for_timeout(700)
    assert 'sofia-counting-rec' in pg.url and pg.locator('.mmbox').count()==0 and q()==s0
    g=pg.evaluate("()=>[...document.querySelectorAll('[data-rg]')].map(h=>[h.dataset.rg,h.lastChild.innerText])"); assert g==[['less','2'],['more','1'],['none','3']], g
    assert rc(4).count()==0 and rc(5).count()==0 and rc(8).count()==0, 'stock 0, matching and open-glass items are not asked'
    assert 'Stock 10 · counted 4 · 6 short' in rc(0).inner_text(), rc(0).inner_text()
    assert 'You did not count this. Is it 0?' in rc(2).inner_text() and 'In no location' in rc(7).inner_text()
    t=rc(3).inner_text(); assert '6 counted so far' in t and 'not counted' in t and 'Is it 0 there?' in t, t
    pg.wait_for_timeout(3500)
    if SHOT: pg.screenshot(path=SHOT+'step4-recount.png')
    rc(0).locator('input').fill('5'); assert 'First count 4, recount 5' in rc(0).inner_text()
    rc(2).locator('button').click(); assert 'It is 0' in rc(2).inner_text()
    assert '2 of 6 answered' in pg.inner_text('#cnRcN'); pg.locator('#cnRcUse').click(); pg.wait_for_timeout(300); assert pg.locator('.mmbox').count()==0 and q()==s0
    # closed in the middle
    pg.wait_for_timeout(1800); pg.reload(); pg.wait_for_timeout(6500); go('sofia-counting-rec')
    assert '2 of 6 answered' in pg.inner_text('#cnRcN') and rc(0).locator('input').input_value()=='5' and 'It is 0' in rc(2).inner_text(), 'answers survive closing'
    # sold 2 after the count, before the recount of that wine: 8 counted, 6 there now -> stock 6, not 4
    pg.evaluate("(id)=>{const c=__T.getS().chats.sofia,w=c.inv.find(x=>x.id===id); w.qty-=2; const d=new Date(); c.log.push({id:'m1',date:d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'),ts:c.cellar.mc.reps[0].ft+60000,kind:'out',lines:[{code:w.code,name:w.name,qty:2}]}); __T.save()}",I[6])
    go('sofia-counting-rec'); assert 'Typed after the count: −2' in rc(6).inner_text(), rc(6).inner_text()
    rc(6).locator('input').fill('6'); rc(1).locator('button').click(); rc(3).locator('button').click(); rc(7).locator('input').fill('abc'); assert '5 of 6' in pg.inner_text('#cnRcN')
    rc(7).locator('input').fill('2'); assert '6 of 6 answered' in pg.inner_text('#cnRcN')
    # the count changes after the answer: asked again
    pg.evaluate("(id)=>{const L=__T.getS().chats.sofia.cellar.mc.lists; Object.keys(L).forEach(k=>L[k].forEach(x=>{if(x.wid===id)x.q=6}))}",I[1]); go('sofia-counting-rec')
    assert 'The count changed after your answer' in rc(1).inner_text() and '5 of 6' in pg.inner_text('#cnRcN'); rc(1).locator('button').click()
    pg.locator('#cnRcUse').scroll_into_view_if_needed(); pg.wait_for_timeout(300)
    pg.locator('#cnRcUse').click(); pg.wait_for_timeout(400); t=pg.inner_text('.mmbox'); print(t)
    assert '3 go down, 1 go up, 1 go to 0' in t, t
    if SHOT: pg.screenshot(path=SHOT+'step4-confirm.png')
    pg.locator('.mmbox button',has_text='Use as stock').click(); pg.wait_for_timeout(900)
    got=q(); print(got); assert got==[[5,0],[6,0],[0,0],[6,0],[0,0],[5,0],[6,0],[2,0],[4,2]], got
    r=pg.evaluate("(I)=>{const m=__T.getS().chats.sofia.cellar.mc,s=m.reps[m.reps.length-1],f=k=>{const x=s.all.find(y=>y.id===I[k]);return x&&[x.e,x.f,x.q,x.rc]}; return {n:m.reps.length,ap:!!s.ap,a:f(0),z:f(2),m:f(6),none:s.none.length}}",I); print(r)
    assert r=={'n':1,'ap':True,'a':[10,4,5,'new'],'z':[6,None,0,'new'],'m':[10,8,8,'new'],'none':0}, r
    # one undo step, and a new count starts without old answers
    assert pg.evaluate("()=>!document.querySelector('#cnStock button')"), 'nothing left to do'
    assert not errs, errs
    print('recount OK'); b.close()

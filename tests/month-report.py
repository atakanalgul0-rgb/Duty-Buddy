# Run with the repo's index.html served on :8768.
# RULE 78 (step 6 of "Stock codes and counting", Sidekick 206): the monthly report.
#  - BUILD test 9: 3 short, 2 corked = unknown 1; 2 glasses short at a glass price of 200 = AED 400;
#  - made when a count becomes the stock; prices of that day stay; never set off extra against missing; no price is said, never 0;
#  - wastage once only, also when it is written between the count and "Use as stock"; same name, other code: not mixed up;
#  - reports that became the stock are never pruned; survive closing; PDF and Excel; a view link never has the cost.
import sys, io, re, zipfile
from playwright.sync_api import sync_playwright
SHOT=sys.argv[1] if len(sys.argv)>1 else None
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':390,'height':844}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6500)
    # 0: 6, counted 3, 2 corked  1: 5, counted 4.6 (2 glasses)  2: 4, counted 7  3: 2, counted 1, no price, no cost  4: 5 ok  5: same menu name as 0, 5 counted 5
    I=pg.evaluate("""()=>{const T=__T,c=T.getS().chats.sofia,r=T.celStore(c),us=r.units.filter(u=>u.b==='e'); r.units.forEach(x=>x.sh.forEach(h=>{h.w=[]})); r.mc=null; c.log=[]; c.waste=[]; if(c.stk)c.stk.hist=[];
      const seen={}, its=c.inv.filter(i=>i.code&&i.type==='Red'&&i.sheet&&!seen[i.code]&&(seen[i.code]=1)).slice(0,6); c.inv.forEach(i=>{i.qty=0;i.open=0});
      [6,5,4,2,5,5].forEach((n,k)=>{const i=its[k]; i.qty=n; i.size=750; delete i.gml; delete i.pmax; i.price='1000'; i.gprice='200'; i.cost=300;}); its[3].price=''; its[3].gprice=''; its[3].cost=''; its[0].name=its[5].name='Dom Pérignon';
      its.forEach((i,k)=>us[0].sh[0].w.push({id:'m'+k,wid:i.id,n:i.name,q:null})); const v=[3,4.6,7,1,5,5]; T.mcStore(r).lists[us[0].id].forEach(x=>{x.q=v[its.findIndex(i=>i.id===x.wid)]});
      const w=(k,q,u,why,take)=>({id:'w'+k+why,ts:Date.now()-6e4,date:'2026-01-01',name:its[k]?its[k].name:'Sugar',sid:its[k]?its[k].id:'',code:its[k]?its[k].code:'',qty:q,unit:u,why:why,take:!!take});
      c.waste=[w(0,2,'bottle','corked'),w(4,3,'glass','broken',1),w(9,250,'g','spilled')]; T.save(); return its.map(i=>i.id)}""")
    def go(h): pg.evaluate("location.hash='sofia'"); pg.wait_for_timeout(250); pg.evaluate("(h)=>{location.hash=h}",h); pg.wait_for_timeout(600)
    def rep(n=-1): return pg.evaluate("(n)=>{const m=__T.getS().chats.sofia.cellar.mc.reps.slice().sort((a,b)=>a.t-b.t); return m[n<0?m.length+n:n]}",n)
    def use():
        go('sofia-counting'); pg.locator('#cnStock button',has_text='I finished the count').click(); pg.wait_for_timeout(500)
        if pg.locator('.mmbox button',has_text='Finish').count(): pg.locator('.mmbox button',has_text='Finish').first.click(); pg.wait_for_timeout(600)
    def answer():
        go('sofia-counting-rec')
        for x in pg.locator('[data-rc]').all():
            if '✓' not in x.inner_text(): x.locator('button').first.click()
        pg.click('#cnRcUse'); pg.wait_for_timeout(500); pg.locator('.mmbox button',has_text='Use as stock').click(); pg.wait_for_timeout(900)
    use(); assert 'mr' not in rep() and pg.locator('#cnMr').count()==0, 'no report before the count is the stock'
    answer(); m=rep()['mr']; ms={x['i']:x for x in m['miss']}
    assert set(ms)=={I[0],I[1],I[3]}, ms
    assert ms[I[0]]['q']==1 and ms[I[0]]['u']=='1 bottle' and ms[I[0]]['price']==1000 and ms[I[0]]['cost']==300, ms[I[0]]
    assert ms[I[1]]['u']=='2 glasses' and ms[I[1]]['price']==400 and ms[I[1]]['cost']==120, ms[I[1]]
    assert ms[I[3]]['price'] is None and ms[I[3]]['cost'] is None
    assert [(x['i'],x['q'],x['price']) for x in m['extra']]==[(I[2],3,3000)], m['extra']
    ws={x['id'].split('|')[0]:x for x in m['waste']}; assert ws['corked']['price']==2000 and ws['corked']['take']==0 and ws['broken']['u']=='3 glasses' and ws['broken']['price']==600 and ws['broken']['cost']==180 and ws['broken']['take']==1, ws
    assert ws['spilled']['u']=='250 g' and ws['spilled']['price'] is None, ws
    # the page: 1000+400+2000+600 = 4000, cost 300+120+600+180 = 1200; extra is not in it
    t=pg.inner_text('#cnMr'); assert 'AED 4,000' in t and 'AED 1,200' in t and '3 missing · 1 extra · 3 wastage' in t and '2 lines have no price' in t, t
    if SHOT: pg.wait_for_timeout(3500); pg.locator('#cnMr').scroll_into_view_if_needed(); pg.screenshot(path=SHOT+'step6-card.png')
    pg.click('#cnMrOpen'); pg.wait_for_timeout(600); f=pg.frame_locator('#printOv iframe').locator('body'); d=' '.join(f.locator('text').all_text_contents())
    for x in ('Unknown, missing (3)','Unknown, extra (1)','2 glasses','AED 400','no price','no cost','Corked · Not taken from stock','Broken · Taken from stock','AED 4,000 · loss at menu price','AED 1,200 · loss at cost','Counted by'): assert x in d,(x,d)
    assert '200' not in re.findall(r'AED ([\d,.]+)',d), 'no unit prices on the paper'
    if SHOT: pg.screenshot(path=SHOT+'step6-paper.png')
    with pg.expect_download() as dl: pg.click('#printOv .pbar button:has-text("Save PDF")')
    raw=open(dl.value.path(),'rb').read(); assert raw[:5]==b'%PDF-' and 'loss at menu price' in ' '.join(__import__('subprocess').run(['pdftotext',str(dl.value.path()),'-'],capture_output=True,text=True).stdout.split()) and dl.value.suggested_filename.startswith('Monthly report'), dl.value.suggested_filename
    if SHOT: open(SHOT+'step6.pdf','wb').write(raw)
    pg.evaluate("()=>[...document.querySelectorAll('#printOv .pbar button')].filter(b=>b.textContent==='Close')[0].click()"); pg.wait_for_timeout(300)
    x=pg.evaluate("()=>__T.mrRows(__T.getS().chats.sofia.cellar.mc.reps[0])"); assert x[0][-2:]==['Total at menu price (AED)','Total at cost (AED)'] and x[-1][-2:]==[4000,1200] and len(x)==1+3+1+3+1, x
    pg.evaluate("()=>document.getElementById('pfab').classList.contains('on')||document.getElementById('pfab').click()"); pg.wait_for_timeout(450); pg.evaluate("()=>[...document.querySelectorAll('.pfi')].filter(b=>b.innerText.trim()==='Export')[0].click()"); pg.wait_for_timeout(300)
    with pg.expect_download() as dl: pg.locator('[role=dialog] button',has_text='Monthly report Excel').click()
    z=zipfile.ZipFile(io.BytesIO(open(dl.value.path(),'rb').read())); st=z.read('xl/styles.xml').decode(); assert 'numFmtId="1"' not in st, '0.4 bottle must not show as 0'
    # new prices tomorrow: the old report stays; it survives closing; it is never pruned
    pg.evaluate("(I)=>{const c=__T.getS().chats.sofia; c.inv.forEach(i=>{if(I.includes(i.id)){i.price='9999';i.gprice='999';i.cost=999}}); __T.save()}",I); pg.wait_for_timeout(1800); pg.reload(); pg.wait_for_timeout(6500)
    go('sofia-counting-hist'); t=pg.inner_text('#modPg'); assert 'Monthly report' in t and 'AED 4,000' in t and pg.locator('.mrm').count()==1, t
    if SHOT: pg.screenshot(path=SHOT+'step6-saved.png')
    assert rep()['mr']==m
    n=pg.evaluate("()=>{const mc=__T.getS().chats.sofia.cellar.mc, o=mc.reps[0], k=JSON.stringify(o); const a=JSON.parse(k), b=JSON.parse(k); a.t=b.t=a.t-400*864e5; delete b.ap; const x={reps:[a,b,o]}; __T.cnPrune(x); return x.reps.map(p=>!!p.ap)}"); assert n==[True,True], n
    # the next month: the old wastage is not used again; corked written after the count explains what is short, a bottle that is not short waits
    pg.evaluate("""(I)=>{const T=__T,c=T.getS().chats.sofia,mc=c.cellar.mc; mc.fin=null; mc.rc=null; Object.values(mc.lists).forEach(l=>l.forEach(x=>{const i=c.inv.find(y=>y.id===x.wid); if(i)x.q=i.id===I[0]?i.qty-1:i.qty+(i.open||0)/5}))}""",I)
    use(); pg.evaluate("""(I)=>{const T=__T,c=T.getS().chats.sofia; const w=(k)=>({id:'late'+k,ts:Date.now(),date:'2026-01-02',name:'x',sid:I[k],code:'',qty:1,unit:'bottle',why:'corked',take:false}); c.waste.push(w(0),w(4)); T.save()}""",I); pg.wait_for_timeout(50); answer()
    m2=rep()['mr']; assert m2['miss']==[] and m2['extra']==[] and m2['wu']==['late0'] and m2['from']==m['to'] and len(m2['waste'])==1, m2
    assert rep(0)['mr']==m
    # a count that nobody used has no report; glasses follow the wine type
    assert pg.evaluate("()=>[__T.mrQty(0.4,5),__T.mrQty(1.17,6),__T.mrQty(2,5),__T.mrQty(0.999,5),__T.mrQty(0.1,10)]")==['2 glasses','1 bottle and 1 glass','2 bottles','1 bottle','1 glass']
    r=pg.evaluate("()=>{const c=__T.getS().chats.sofia, f=(o,q)=>__T.mrMoney(c,Object.assign({type:'Red',size:750},o),q); return [f({price:'1,000',cost:300},.4),f({gprice:'200'},.4),f({gprice:'200'},1.4),f({},1)]}"); assert r==[{'price':400,'cost':120},{'price':400,'cost':None},{'price':None,'cost':None},{'price':None,'cost':None}], r
    # what a live link sends: no key with cost; the SQL for links without prices takes price and gprice everywhere
    k=pg.evaluate("()=>{const K=new Set(); JSON.stringify(__T.getS().chats.sofia.cellar.mc.reps[0].mr,(a,b)=>{K.add(a);return b}); return [...K]}"); assert 'cost' in k and not [y for y in k if re.search('cost|price',y) and y not in('cost','price')], k
    # a live view link: with prices no cost column, without prices no money at all
    chat=pg.evaluate("()=>{const c=__T.getS().chats.sofia; return JSON.parse(JSON.stringify({inv:c.inv,cellar:c.cellar,waste:c.waste},(k,v)=>/cost/i.test(k)?undefined:v))}"); import json
    for pr in (True,False):
        v=b.new_page(viewport={'width':390,'height':844}); v.route("**/fonts.*/**",lambda r:r.abort()); v.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
        v.route("**/rest/v1/rpc/**",lambda r:r.fulfill(status=200,content_type='application/json',headers={'access-control-allow-origin':'*','access-control-allow-headers':'*'},body=json.dumps({'a':'sofia','pr':pr,'t':'2026-12-26T10:00:00Z','rev':1,'chat':chat} if 'shared_chat' in r.request.url else 1)))
        v.goto('http://localhost:8768/index.html?s=abcdefghij0123456789'); v.wait_for_function("()=>window.__T&&(__T.getS().chats.sofia||{}).cellar&&document.body.classList.contains('vo')",timeout=9000)
        d=v.evaluate("()=>{const c=__T.getS().chats.sofia; const s=c.cellar.mc.reps.find(x=>x.mr); return __T.mrHtml(c,s)+JSON.stringify(__T.mrRows(s))}"); v.close()
        assert '2 glasses' in d and 'at cost' not in d and 'no cost' not in d and ('AED 4,000' in d)==pr and ('AED' in d)==pr, (pr,d[:900])
    assert not errs, errs; print('month report OK'); b.close()

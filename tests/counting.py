# Run with the repo's index.html served on :8768.
# RULE 6/23: Counting never changes a stock number. Reports are kept 6 months. Result has See issues / Review the count again / Export.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':420,'height':860}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    # put 3 wines on a EuroCave shelf so the list has rows
    info=pg.evaluate("""()=>{const T=window.__T;const c=T.getS().chats.sofia;const r=T.celStore(c);
      const its=c.inv.filter(i=>i.qty>0).slice(0,3); its.forEach(i=>{i.qty=4;});
      const u=r.units.filter(u=>u.b==='e')[0]; r.units.forEach(x=>x.sh.forEach(h=>{h.w=[]})); u.sh[0].w=its.map((i,k)=>({id:'t'+k,wid:i.id,n:i.name,q:4})); r.mc=null;
      window.__before=c.inv.map(i=>[i.id,i.qty]); return [u.id,its.map(i=>i.id)]}""")
    uid_=info[0]
    pg.evaluate("(u)=>{location.hash='sofia-counting'}",uid_); pg.wait_for_timeout(500)
    assert pg.evaluate("()=>!document.getElementById('pfab').hidden"), 'fab on home'
    pg.evaluate("(u)=>{location.hash='sofia-counting-c'+u}",uid_); pg.wait_for_timeout(500)
    ins=pg.query_selector_all('#modPg input'); assert len(ins)==3, len(ins)
    assert 'shelf 1' in pg.inner_text('#modPg').lower()
    ins[0].fill('4'); ins[1].fill('5'); ins[2].fill('2.4'); pg.wait_for_timeout(600)
    # colours: equal green, more yellow, less red
    cols=[i.evaluate("e=>e.style.background") for i in pg.query_selector_all('#modPg input')]
    assert len(set(cols))==3, cols
    # info bubble
    pg.query_selector_all('#modPg .card b')[1].click(); pg.wait_for_timeout(300)
    assert 'Stock code' in pg.inner_text('body'), 'bubble'
    pg.evaluate("()=>[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='OK').forEach(b=>b.click())")
    # finish
    pg.evaluate("()=>{location.hash='sofia-counting'}"); pg.wait_for_timeout(400)
    pg.evaluate("()=>{const f=document.getElementById('pfab'); if(!f.classList.contains('on'))f.click();}"); pg.wait_for_timeout(500); pg.evaluate("()=>[...document.querySelectorAll('.pfi')].filter(b=>b.innerText.trim()==='Matching')[0].click()"); pg.wait_for_timeout(300)
    pg.evaluate("()=>{const b=[...document.querySelectorAll('.mmbox button')].filter(b=>/Finish/.test(b.innerText))[0]; if(b)b.click()}"); pg.wait_for_timeout(500)
    t=pg.inner_text('#modPg')
    assert 'were not changed' in t, t[:300]
    pg.evaluate("()=>document.getElementById('pfab').click()"); pg.wait_for_timeout(500)
    fl=pg.evaluate("()=>[...document.querySelectorAll('.pfi')].map(b=>b.innerText.trim())"); assert fl[::-1]==['See issues','Export','Back to count'], fl
    pg.evaluate("()=>document.getElementById('pfab').click()")
    # stock untouched
    after=pg.evaluate("()=>window.__T.getS().chats.sofia.inv.map(i=>[i.id,i.qty])"); before=pg.evaluate("()=>window.__before")
    assert after==before, 'COUNT CHANGED STOCK'
    # report saved, 6-month prune
    r=pg.evaluate("""()=>{const c=window.__T.getS().chats.sofia;const mc=c.cellar.mc;const n=mc.reps.length;
      mc.reps.push(Object.assign({},mc.reps[0],{t:Date.now()-200*86400000}));  location.hash='sofia-counting-hist'; return n}"""); pg.wait_for_timeout(400)
    assert r==1, r
    assert pg.evaluate("()=>window.__T.getS().chats.sofia.cellar.mc.reps.length")==1, 'old report not pruned'
    pg.evaluate("()=>[...document.querySelectorAll('#modPg button')].filter(b=>/under-counted/.test(b.innerText))[0].click()"); pg.wait_for_timeout(400)
    pg.evaluate("()=>{const f=document.getElementById('pfab'); if(!f.classList.contains('on'))f.click();}"); pg.wait_for_timeout(500); pg.evaluate("()=>[...document.querySelectorAll('.pfi')].filter(b=>b.innerText.trim()==='See issues')[0].click()"); pg.wait_for_timeout(500)
    assert pg.evaluate("()=>document.querySelector('#printOv iframe').srcdoc.includes('Possibly under-counted wines')"), 'issues pdf'
    pg.screenshot(path='/tmp/cn_issues.png')
    # old route still works
    pg.evaluate("()=>{document.getElementById('printOv').hidden=true; location.hash='sofia-cellar-mc'}"); pg.wait_for_timeout(500)
    assert pg.evaluate("()=>location.hash")=='#sofia-counting', pg.evaluate("()=>location.hash")
    assert not errs, errs
    print('counting OK'); b.close()

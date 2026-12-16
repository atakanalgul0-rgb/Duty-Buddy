# Run with the repo's index.html served on :8768.
# RULE 33: the back button returns to the page you came from (same module), at the same place, with typed numbers kept.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':420,'height':860}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    uid_=pg.evaluate("""()=>{const T=window.__T,c=T.getS().chats.sofia,r=T.celStore(c); const u=r.units.filter(u=>u.b==='e')[0]; r.units.forEach(x=>x.sh.forEach(h=>{h.w=[]})); r.mc=null;
      u.sh[0].w=c.inv.slice(0,30).map((i,k)=>({id:'w'+k,wid:i.id,n:i.name,q:null})); return u.id}""")
    pg.evaluate("(u)=>{location.hash='sofia-counting-c'+u}",uid_); pg.wait_for_timeout(600)
    ins=pg.query_selector_all('#modPg input'); assert len(ins)>=25, len(ins)
    ins[2].fill('7'); pg.evaluate("()=>{document.activeElement&&document.activeElement.blur()}"); pg.wait_for_timeout(600)
    pg.evaluate("()=>{document.getElementById('modPg').scrollTop=99999}"); pg.wait_for_timeout(200)
    y=pg.evaluate("()=>document.getElementById('modPg').scrollTop"); assert y>50, y
    pg.evaluate("()=>{location.hash='sofia-counting-res'}"); pg.wait_for_timeout(600)
    pg.click('#modBack'); pg.wait_for_timeout(700)
    assert pg.evaluate("()=>location.hash").endswith('counting-c'+uid_), pg.evaluate("()=>location.hash")
    y2=pg.evaluate("()=>document.getElementById('modPg').scrollTop"); assert abs(y-y2)<30,(y,y2)
    assert pg.query_selector_all('#modPg input')[2].input_value()=='7', 'typed number kept'
    # cellar: wall -> layout list -> cabinet page -> back -> back
    pg.evaluate("()=>{location.hash='sofia-cellar'}"); pg.wait_for_timeout(400)
    pg.evaluate("()=>{location.hash='sofia-cellar-lay'}"); pg.wait_for_timeout(400)
    pg.evaluate("()=>{location.hash='sofia-cellar-laye1'}"); pg.wait_for_timeout(400)
    pg.evaluate("()=>{location.hash='sofia-cellar-lay'}"); pg.wait_for_timeout(300)
    pg.evaluate("()=>{location.hash='sofia-cellar-laye2'}"); pg.wait_for_timeout(400)
    pg.click('#modBack'); pg.wait_for_timeout(500)
    assert pg.evaluate("()=>location.hash").endswith('cellar-lay'), pg.evaluate("()=>location.hash")
    assert not errs, errs
    print('back-same-place OK'); b.close()

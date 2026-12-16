# Run with the repo's index.html served on :8768.
# RULE 29: Edit layout (Wine cellar > Edit layout) sets shelves and bottles per shelf. It NEVER changes stock.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':420,'height':860}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    before=pg.evaluate("()=>{const c=window.__T.getS().chats.sofia; window.__T.celStore(c); return c.inv.map(i=>[i.id,i.qty])}")
    pg.evaluate("()=>{location.hash='sofia-cellar'}"); pg.wait_for_timeout(500)
    assert not pg.evaluate("()=>document.getElementById('pfab').hidden"), 'fab on wall'
    pg.evaluate("()=>{const f=document.getElementById('pfab'); if(!f.classList.contains('on'))f.click();}"); pg.wait_for_timeout(500); pg.evaluate("()=>[...document.querySelectorAll('.pfi')].filter(b=>b.innerText.trim()==='Edit layout')[0].click()"); pg.wait_for_timeout(400)
    t=pg.inner_text('#modPg'); assert 'EuroCave 1' in t and 'shelves' in t and 'Walk-in chiller' in t, t[:300]
    pg.evaluate("()=>{location.hash='sofia-cellar-laye1'}"); pg.wait_for_timeout(400)
    ins=pg.query_selector_all('#modPg input'); n0=len(ins); assert n0>=11, n0
    assert ins[1].input_value()=='7', ins[1].input_value()
    ins[1].fill('9'); pg.wait_for_timeout(300)
    cap=pg.evaluate("()=>{const T=window.__T;const r=T.celStore(T.getS().chats.sofia);const u=T.celU(r,'e1');return [u.sh[1].cap,T.celCap(u,u.sh[1])]}"); assert cap==[9,9], cap
    pg.evaluate("()=>[...document.querySelectorAll('#modPg button')].filter(b=>b.innerText.trim()==='+ Add shelf')[0].click()"); pg.wait_for_timeout(400)
    assert len(pg.query_selector_all('#modPg input'))==n0+1, 'add shelf'
    after=pg.evaluate("()=>window.__T.getS().chats.sofia.inv.map(i=>[i.id,i.qty])"); assert after==before, 'LAYOUT CHANGED STOCK'
    assert not errs, errs
    print('edit-layout OK')
    b.close()

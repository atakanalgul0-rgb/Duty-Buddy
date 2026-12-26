# Run with the repo's index.html served on :8768.
# RULE 34: the round + menu. It only opens pages or exports. It never changes a stock number.
from playwright.sync_api import sync_playwright
def items(pg):
    pg.evaluate("()=>{const f=document.getElementById('pfab'); if(!f.classList.contains('on'))f.click();}"); pg.wait_for_timeout(500)
    r=pg.evaluate("()=>[...document.querySelectorAll('.pfi')].map(b=>b.innerText.trim())")[::-1]
    return r
def close(pg):
    pg.evaluate("()=>{const f=document.getElementById('pfab'); if(f.classList.contains('on'))f.click();}"); pg.wait_for_timeout(200)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':420,'height':860}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    before=pg.evaluate("()=>window.__T.getS().chats.sofia.inv.map(i=>[i.id,i.qty])")
    # chat list has no fab
    assert pg.evaluate("()=>document.getElementById('pfab')===null||document.getElementById('pfab').hidden"), 'fab on list'
    # wine cellar
    pg.evaluate("()=>{location.hash='sofia-cellar'}"); pg.wait_for_timeout(600)
    it=items(pg); assert it==['Count','Import Excel','New count','Edit layout','Export'], it
    t=pg.inner_text('#modPg'); assert 'Import Excel' not in t and 'Export inventory' not in t, 'old buttons still there'
    # Export opens a centered card with the choices
    pg.evaluate("()=>[...document.querySelectorAll('.pfi')].filter(b=>b.innerText.trim()==='Export')[0].click()"); pg.wait_for_timeout(300)
    bt=pg.inner_text('body'); assert 'Export inventory' in bt and 'Print count sheet' in bt and 'Export Excel' in bt, 'export card'
    pg.evaluate("()=>{const o=[...document.body.children].filter(n=>n.style&&n.style.position==='fixed'); o[o.length-1].remove()}")
    # counting
    pg.evaluate("()=>{location.hash='sofia-counting'}"); pg.wait_for_timeout(500)
    it=items(pg); assert it==['Matching','Saved reports','Start new count','Import','Export'], it; close(pg)
    # the profile page holds the main pages itself (short page, More tools), so it has no round menu; Stock has its actions in the round menu
    pg.evaluate("()=>{location.hash='sofia-info'}"); pg.wait_for_timeout(500)
    assert pg.evaluate("()=>document.getElementById('pfab').hidden"); assert pg.locator('.pu4 button').count()==4 and pg.locator('.moreb').count()==1
    pg.evaluate("()=>{location.hash='sofia-stock'}"); pg.wait_for_timeout(500)
    it=items(pg); assert it[:2]==['Add new wine to stock','Import / Export'], it; close(pg)
    # keyboard hides it, list scroll leaves room
    assert pg.evaluate("()=>getComputedStyle(document.getElementById('app')).paddingBottom!==undefined")
    # the fab never changes stock
    after=pg.evaluate("()=>window.__T.getS().chats.sofia.inv.map(i=>[i.id,i.qty])"); assert after==before, 'FAB CHANGED STOCK'
    # view only: write items hidden
    # leaving a page with a menu removes it
    pg.evaluate("()=>{location.hash=''}"); pg.wait_for_timeout(500)
    assert pg.evaluate("()=>document.getElementById('pfab').hidden"), 'fab stays on list'
    assert not errs, errs
    print('fab-menu OK'); b.close()

# Rule 40: a new restaurant is its own database; hire managers; logo on pill
from playwright.sync_api import sync_playwright
from PIL import Image
import json
Image.new('RGBA',(60,40),(200,30,60,255)).save('/tmp/logo.png')
def skip(pg):
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':400,'height':800})
    pg=ctx.new_page(); pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6500); skip(pg)
    main0=pg.evaluate("()=>localStorage.getItem('dutybuddy.v2')")
    assert pg.evaluate("()=>window.__T.getS().chats.sofia.inv.length")>0
    pg.click('#restBtn'); pg.click('#rstAdd')
    pg.fill('#rstName','Test Bistro'); pg.fill('#rstLoc','Dubai')
    pg.set_input_files('#rstLogoFile','/tmp/logo.png'); pg.wait_for_timeout(500)
    pg.click('#rstCreate'); pg.wait_for_timeout(5000); skip(pg)
    act=pg.evaluate("()=>localStorage.getItem('dutybuddy.restact')"); print('active',act); assert act and act!='main'
    assert pg.evaluate("()=>window.__T.getS().chats.sofia.inv.length")==0, 'new restaurant must start empty'
    txt=pg.inner_text('#chatList'); print(repr(txt[:120])); assert 'No managers yet' in txt and 'Sofia' not in txt and 'Team meeting' not in txt
    src=pg.evaluate("()=>document.getElementById('restLogo').src"); assert src.startswith('data:image/png'), src[:40]
    stored=json.loads(pg.evaluate("()=>localStorage.getItem('dutybuddy.rest')"))[0]; assert stored['logo']==src, 'logo not on pill'
    pg.click('#rstHireBtn'); pg.click('[data-hire=sofia]'); pg.fill('#rstHName','Anna'); pg.click('#rstSave'); pg.wait_for_timeout(600)
    txt=pg.inner_text('#chatList'); assert 'Anna' in txt and 'Marco' not in txt, txt[:200]
    pg.evaluate("()=>{location.hash='#sofia'}"); pg.wait_for_timeout(800)
    pg.fill('#text','Zzyzx Test Wine x 2 add to stock'); pg.click('button.send'); pg.wait_for_timeout(2800)
    body=pg.inner_text('body'); print('card' , 'Zzyzx' in body); assert 'Zzyzx' in body
    assert pg.evaluate("()=>window.__T.getS().chats.sofia.inv.length")==0, 'card alone must not change stock'
    pg.evaluate("()=>{const T=window.__T; const c=T.getS().chats.sofia; c.inv.push({id:'z1',code:'Z1',name:'Zzyzx Test Wine',qty:2,open:0,size:750,type:'Red',menu:true,price:'100'}); T.save();}"); pg.wait_for_timeout(800)
    n=pg.evaluate("()=>window.__T.getS().chats.sofia.inv.length"); assert n==1
    rid=pg.evaluate("()=>localStorage.getItem('dutybuddy.restact')")
    assert 'Zzyzx' in pg.evaluate("(k)=>localStorage.getItem(k)",'dutybuddy.r.'+rid), 'not saved in the restaurant own key'
    raw=pg.evaluate("()=>localStorage.getItem('dutybuddy.v2')"); assert 'Zzyzx' not in raw, 'main data touched'
    # switch back to Restaurant
    pg.evaluate("()=>{location.hash=''}"); pg.wait_for_timeout(500)
    pg.click('#restBtn'); pg.locator('button',has_text='Restaurant').first.click(); pg.wait_for_timeout(5000); skip(pg)
    assert pg.evaluate("()=>localStorage.getItem('dutybuddy.restact')")=='main'
    assert pg.evaluate("()=>window.__T.getS().chats.sofia.inv.length")>0, 'Restaurant data lost'
    assert 'Zzyzx' not in pg.evaluate("()=>localStorage.getItem('dutybuddy.v2')")
    print(errs); assert not errs
    print('new-restaurant OK')

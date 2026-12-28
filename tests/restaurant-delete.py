# Rule 41: delete a restaurant (kept on the phone), remove a manager (record kept), bring both back
from playwright.sync_api import sync_playwright
from PIL import Image
import json
Image.new('RGBA',(60,40),(200,30,60,255)).save('/tmp/logo.png')
def skip(pg):
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
def ev(pg,s,*a): return pg.evaluate(s,*a) if a else pg.evaluate(s)
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':400,'height':800})
    pg=ctx.new_page(); pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6500); skip(pg)
    main0=ev(pg,"()=>localStorage.getItem('dutybuddy.v2')")
    # Restaurant has no Delete button
    pg.click('#restBtn'); assert pg.locator('[data-del]').count()==0; pg.keyboard.press('Escape') if False else None
    pg.click('#rstAdd'); pg.fill('#rstName','Del Bistro'); pg.fill('#rstLoc','Dubai'); pg.set_input_files('#rstLogoFile','/tmp/logo.png'); pg.wait_for_timeout(500)
    pg.click('#rstCreate'); pg.wait_for_timeout(5000); skip(pg)
    rid=ev(pg,"()=>localStorage.getItem('dutybuddy.restact')"); assert rid!='main'
    # hire Sofia, give her a wine
    pg.click('#rstHireBtn'); pg.click('[data-hire=sofia]'); pg.fill('#rstHName','Anna'); pg.click('#rstSave'); pg.wait_for_timeout(600)
    ev(pg,"()=>{const T=window.__T; T.getS().chats.sofia.inv.push({id:'z1',code:'Z1',name:'Zzyzx Keep Wine',qty:3,open:0,size:750,type:'Red',menu:true,price:'100'}); T.save();}"); pg.wait_for_timeout(600)
    # ---- remove manager
    pg.click('#rstHireBtn'); pg.click('#rstTeamBtn'); pg.click('[data-mgr=sofia]'); pg.click('#rstRemove'); pg.wait_for_timeout(300)
    assert 'record' in pg.inner_text('body').lower()
    assert ev(pg,"()=>window.__T.getS().chats.sofia.inv.length")==1, 'nothing may change before the second tap'
    pg.click('#rstRemove2'); pg.wait_for_timeout(800)
    assert ev(pg,"()=>window.__T.getS().chats.sofia.inv.length")==0, 'new hire starts empty'
    gone=json.loads(ev(pg,"(k)=>localStorage.getItem(k)",'dutybuddy.mgone.'+rid)); assert len(gone)==1 and 'Zzyzx' in json.dumps(gone[0]['chat']), 'record not kept'
    # bring back from Hire sheet
    pg.click('#rstHireBtn'); pg.click('#rstGoneBtn'); pg.wait_for_timeout(300); pg.locator('[data-mb]').first.click(); pg.click('#rstMgrBack'); pg.wait_for_timeout(5000); skip(pg)
    assert ev(pg,"()=>window.__T.getS().chats.sofia.inv.length")==1, 'manager record not restored'
    assert 'Anna' in pg.inner_text('#chatList')
    # ---- delete restaurant (active one)
    pg.click('#restBtn'); pg.locator('[data-del=%s]'%rid).click(); pg.wait_for_timeout(300)
    assert 'Restaurant backup Del Bistro' in pg.inner_text('body') and 'delete the Duty Buddy app' in pg.inner_text('body')
    assert ev(pg,"(k)=>!!localStorage.getItem(k)",'dutybuddy.r.'+rid), 'must not delete after the first tap'
    pg.click('#rstDel1'); pg.wait_for_timeout(300); assert ev(pg,"(k)=>!!localStorage.getItem(k)",'dutybuddy.r.'+rid), 'must not delete after the first confirm'
    pg.click('#rstDel2'); pg.wait_for_timeout(5500); skip(pg)
    assert ev(pg,"()=>localStorage.getItem('dutybuddy.restact')")=='main'
    assert not ev(pg,"(k)=>localStorage.getItem(k)",'dutybuddy.r.'+rid), 'original key must be gone (and not rewritten)'
    assert ev(pg,"(k)=>!!localStorage.getItem(k)",'dutybuddy.arc.%s|dutybuddy.r.%s'%(rid,rid)), 'archive missing'
    arc=json.loads(ev(pg,"()=>localStorage.getItem('dutybuddy.rarc')")); assert arc[0]['name']=='Del Bistro' and arc[0]['file'].startswith('Restaurant backup Del Bistro')
    assert not json.loads(ev(pg,"()=>localStorage.getItem('dutybuddy.rest')")), 'registry still lists it'
    assert ev(pg,"()=>localStorage.getItem('dutybuddy.v2')")==main0 or ev(pg,"()=>window.__T.getS().chats.sofia.inv.length")>0
    # ---- restore from Settings > Backup
    ev(pg,"()=>window.__T.openBackup()"); pg.wait_for_timeout(500)
    pg.click('#rstBkBtn'); pg.wait_for_timeout(300); pg.locator('[data-rb=%s]'%rid).click(); pg.click('#rstRestore'); pg.wait_for_timeout(500)
    assert ev(pg,"()=>JSON.parse(localStorage.getItem('dutybuddy.rest')).length")==1
    assert 'Zzyzx' in ev(pg,"(k)=>localStorage.getItem(k)",'dutybuddy.r.'+rid), 'data not back'
    assert ev(pg,"()=>JSON.parse(localStorage.getItem('dutybuddy.rarc')).length")==0
    pg.click('#rstOpenBack'); pg.wait_for_timeout(5000); skip(pg)
    assert ev(pg,"()=>window.__T.getS().chats.sofia.inv.some(i=>i.name==='Zzyzx Keep Wine')"), 'restaurant not restored'
    assert 'Anna' in pg.inner_text('#chatList')
    print(errs); assert not errs
    print('restaurant-delete OK')

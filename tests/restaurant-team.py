# Rule 43: only hired managers show (team avatar, team sub line, @ list, hire list); own AI key per restaurant; edit restaurant
from playwright.sync_api import sync_playwright
from PIL import Image
Image.new('RGBA',(60,40),(30,120,60,255)).save('/tmp/logo2.png')
def skip(pg):
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':400,'height':800}).new_page(); pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6500); skip(pg)
    pg.evaluate("()=>localStorage.setItem('dutybuddy.apikey','AIzaMAINKEY')")
    pg.click('#restBtn'); pg.click('#rstAdd'); pg.fill('#rstName','Team Bistro'); pg.fill('#rstLoc','Istanbul'); pg.click('#rstCreate'); pg.wait_for_timeout(5000); skip(pg)
    assert pg.evaluate("()=>localStorage.getItem('dutybuddy.apikey'+(window.__T&&''))")=='AIzaMAINKEY'
    def hire(t,n):
        pg.click('#rstHireBtn'); pg.click('[data-hire=%s]'%t); pg.fill('#rstHName',n); pg.click('#rstSave'); pg.wait_for_timeout(500)
    hire('sofia','Seyit'); hire('marco','Nusret')
    assert pg.locator('#chatList .av.team .mini').count()==2, pg.locator('#chatList .av.team .mini').count()
    pg.click('#rstHireBtn'); assert pg.locator('[data-hire=sofia]').count()==0 and pg.locator('[data-hire=marco]').count()==0 and pg.locator('[data-hire=james]').count()==1
    assert pg.locator('#rstTeamBtn').count()==1
    pg.click('#rstTeamBtn'); assert pg.locator('[data-mgr=sofia]').count()==1; pg.keyboard.press('Escape') if False else None
    pg.evaluate("()=>{location.hash='#team'}"); pg.wait_for_timeout(800); skip(pg)
    assert pg.inner_text('#chatSub').strip()=='Seyit, Nusret', pg.inner_text('#chatSub')
    pg.fill('#text','@'); pg.wait_for_timeout(500)
    pk=pg.inner_text('.atpick'); print(repr(pk)); assert 'Seyit' in pk and 'Nusret' in pk and 'Omar' not in pk and 'Hana' not in pk
    pg.fill('#text',''); pg.evaluate("()=>{location.hash=''}"); pg.wait_for_timeout(600)
    # own AI key: the main key is not used here
    assert not pg.evaluate("()=>localStorage.getItem('dutybuddy.apikey.'+localStorage.getItem('dutybuddy.restact'))")
    pg.reload(); pg.wait_for_timeout(6500); skip(pg)
    # edit restaurant by button
    pg.click('#restBtn'); rid=pg.evaluate("()=>localStorage.getItem('dutybuddy.restact')"); pg.locator('[data-edit=%s]'%rid).click(); pg.wait_for_timeout(300)
    pg.fill('#rstEName','Team Bistro 2'); pg.fill('#rstELoc','Ankara'); pg.set_input_files('#rstELogoFile','/tmp/logo2.png'); pg.wait_for_timeout(500); pg.click('#rstESave'); pg.wait_for_timeout(5000); skip(pg)
    import json
    r=json.loads(pg.evaluate("()=>localStorage.getItem('dutybuddy.rest')"))[0]; assert r['name']=='Team Bistro 2' and r['loc']=='Ankara' and r['logo'].startswith('data:image/png'), r['name']
    assert pg.evaluate("()=>document.getElementById('restLogo').src")==r['logo']
    # long press opens edit
    pg.click('#restBtn'); row=pg.locator('#restBtn'); 
    box=pg.locator('[data-edit]').locator('xpath=preceding-sibling::button[1]'); box.dispatch_event('pointerdown'); pg.wait_for_timeout(800)
    assert pg.locator('#rstEName').count()==1, 'long press did not open edit'
    print(errs); assert not errs; print('restaurant-team OK')

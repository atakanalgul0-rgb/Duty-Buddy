# B1: the app file is public, so it holds no stock numbers, costs, Micros codes, shelf places or staff.
# A phone without data shows the first screen (sign in / new restaurant); a phone that has data opens as before and keeps everything.
from playwright.sync_api import sync_playwright
import re,json
s=open('index.html',encoding='utf-8').read()
assert not re.findall(r'\b37[01]\d{5}\b',s),'a Micros code is in the app file'
c=set(re.findall(r'\b200\d{6}\b',s)); wl=[l for l in s.split('\n') if l.startswith('var WL26=')][0]; assert len(c-set(re.findall(r'\b200\d{6}\b',wl)))<=5,c
for n in ('BASE','OFFNM','MMSEED','MX26','MX26B','MX26C','MXSEED','OOMP','CELLAY','RT_SEED','FB_DATA'):
    l=[x for x in s.split('\n') if x.startswith('var '+n+'=')]; assert len(l)==1 and l[0].startswith('var '+n+'=HOUSE.'+n) and len(l[0])<60,(n,l[0][:80])
assert not re.search(r'"sap"\s*:\s*"\d',s)
NOPE="window.__NOHOUSE=1; window.__DB_TEST__=function(t){window.__T=t;};"
AP={'approved':False,'role':'member','full_name':'M','can_edit':False}; ROWS={}
def cloud(route):
    u=route.request.url
    def ok(b): route.fulfill(status=200,content_type='application/json',body=json.dumps(b))
    if '/auth/v1/token' in u: return ok({'access_token':'t','refresh_token':'r','expires_in':3600,'user':{'id':'u9'}})
    if '/rest/v1/profiles' in u: return ok([AP])
    if '/rest/v1/chats' in u:
        m=re.search(r'assistant_id=eq\.(\w+)',u); return ok([r for k,r in ROWS.items() if not m or m.group(1)==k])
    return ok([])
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    def phone(init,size=(393,852)):
        ctx=b.new_context(viewport={'width':size[0],'height':size[1]}); ctx.add_init_script(init); ctx.route('**/*.supabase.co/**',cloud); pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto('http://localhost:8768/index.html'); return ctx,pg
    def hello(g): g.wait_for_selector('#fsScr'); g.wait_for_function("!document.getElementById('dbSplash')"); g.click('#fsScr .fsgo'); g.wait_for_timeout(700) # rule 96: a new phone says welcome first
    # 1 a phone that has the data (made with the invented data), then the same phone gets the new file without data
    ca,A=phone("window.__DB_TEST__=function(t){window.__T=t;}"); A.wait_for_timeout(3500); assert A.locator('#gateScr').count()==0
    A.evaluate("window.__T.save()"); A.wait_for_timeout(600); mem=A.evaluate("localStorage.getItem('dutybuddy.v2')"); d=json.loads(mem)
    ROWS.update({k:{'assistant_id':k,'rev':v.get('rev') or 5,'data':{'json':json.dumps({**v,'rev':v.get('rev') or 5})}} for k,v in d['chats'].items()})
    n0=len(d['chats']['sofia']['inv']); assert n0>200
    cb,B=phone(NOPE+"if(!localStorage.getItem('dutybuddy.v2'))localStorage.setItem('dutybuddy.v2',"+json.dumps(mem)+");"); B.wait_for_timeout(5000)
    assert B.locator('#gateScr').count()==0,'a phone with data must not see the first screen'
    S0=B.evaluate("(function(){var c=window.__T.getS().chats.sofia; return [c.inv.length,c.inv.filter(function(i){return i.cost>0;}).length,Object.keys(c.micros).length,JSON.stringify(c.inv.map(function(i){return i.qty;}))];})()")
    c0=d['chats']['sofia']; assert S0[0]==n0 and S0[1]==len([i for i in c0['inv'] if (i.get('cost') or 0)>0]) and S0[2]==len(c0['micros']) and json.loads(S0[3])==[i.get('qty') for i in c0['inv']],'numbers, costs or codes changed'
    # 2 a new phone: the first screen, nothing behind it
    for sz in ((393,852),(320,568),(884,1100)):
        cc,C=phone(NOPE,sz); C.wait_for_timeout(3000); C.wait_for_function("!document.getElementById('dbSplash')"); C.click('#fsScr .fsgo'); C.wait_for_timeout(700); g=C.locator('#gateScr'); assert g.is_visible(); assert C.evaluate("document.getElementById('app').inert===true")
        assert C.evaluate("window.__T.getS().chats.sofia.inv.length")<12 and C.evaluate("document.documentElement.scrollWidth<=innerWidth")
        if sz[0]!=393: cc.close()
        else: keep=(cc,C)
    cc,C=keep; g=C.locator('#gateScr')
    g.get_by_role('button',name='Sign in',exact=True).click(); assert 'password of 8' in g.inner_text()
    g.get_by_label('Email').fill('m@x.y'); g.get_by_label('Password').fill('password1'); g.get_by_role('button',name='Sign in',exact=True).click(); C.wait_for_timeout(2500)
    assert 'owner has to approve' in g.inner_text(); assert C.evaluate("window.__T.getS().chats.sofia.inv.length")<12
    AP['approved']=True; g.get_by_role('button',name='Check again').click(); C.wait_for_timeout(5000)
    assert g.count()==0,'approved: the first screen goes'; assert C.evaluate("window.__T.getS().chats.sofia.inv.length")==n0
    C.evaluate("window.__T.save()"); C.wait_for_timeout(500); C.reload(); C.wait_for_timeout(3500); assert C.locator('#gateScr').count()==0
    # 3 start your own restaurant from the first screen
    cd,D=phone(NOPE); D.wait_for_timeout(2500); hello(D); D.get_by_role('button',name='Start a new restaurant').click(); D.locator('#rstName').fill('My Place'); D.locator('#rstCreate').click(); D.wait_for_timeout(3500)
    assert D.locator('#gateScr').count()==0 and 'No managers yet' in D.locator('#app').inner_text()
    # 4 back button and Escape do not open the app
    ce,E=phone(NOPE); E.wait_for_timeout(2500); E.wait_for_function("!document.getElementById('dbSplash')"); E.keyboard.press('Escape'); assert E.locator('#fsScr').is_visible(); E.click('#fsScr .fsgo'); E.wait_for_timeout(700); E.keyboard.press('Escape'); E.evaluate("location.hash='#sofia-stock'"); E.wait_for_timeout(900); assert E.locator('#gateScr').is_visible() and E.locator('#gateScr > [data-gb]').count()==0
    # 5 the private starter file fills an empty phone
    E.locator('#gateScr input[type=file]').set_input_files('tests/data/house.json'); E.wait_for_timeout(5000); assert E.locator('#gateScr').count()==0 and E.evaluate("window.__T.getS().chats.sofia.inv.length")>200
    assert not errs,errs; b.close()
print('PASS private-data')

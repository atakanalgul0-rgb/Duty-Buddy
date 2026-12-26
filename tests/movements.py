# Rule 95: movements are short, never lie, and are off with less motion.
from playwright.sync_api import sync_playwright
import json,re
REQ=[{'id':'r%d'%i,'created_at':'2026-12-21T1%d:00:00Z'%i,'by':'u-m','by_name':'Lina','manager':'sofia','text':x,'summary':x,'status':'pending','decided_at':None} for i,x in enumerate(['200121450 x 1 sold','Opus One x 1 corked','Opus One x 2 sold'])]
CH={}; FAIL={'chats':False,'req':False}
def handler(rt):
    q=rt.request; u=q.url; m=q.method; ok=lambda b,s=200: rt.fulfill(status=s,content_type='application/json',body=json.dumps(b))
    if '/auth/v1/token' in u: return ok({'access_token':'t','refresh_token':'r','expires_in':3600,'user':{'id':'u-owner'}})
    if '/rest/v1/profiles' in u: return ok([{'approved':True,'role':'owner','full_name':'Owner','can_edit':True}])
    if '/rest/v1/requests' in u:
        if m=='PATCH':
            if FAIL['req']: return ok({'message':'The cloud is busy'},500)
            k=re.search(r'id=eq\.([\w-]+)',u).group(1); [r.update(json.loads(q.post_data)) for r in REQ if r['id']==k]; return rt.fulfill(status=204,body='')
        return ok(REQ[::-1])
    if '/rest/v1/chats' in u:
        if FAIL['chats']: return ok({'message':'The cloud is busy'},500)
        if m=='POST':
            n=[r for r in json.loads(q.post_data) if r['assistant_id'] not in CH]; [CH.__setitem__(r['assistant_id'],r) for r in n]; return ok(n,201)
        if m=='PATCH':
            k=re.search(r'assistant_id=eq\.(\w+)',u).group(1); CH[k].update(json.loads(q.post_data)); return ok([CH[k]])
        return ok([{'assistant_id':k,'rev':v['rev'],'data':v['data']} for k,v in CH.items() if 'assistant_id=eq.' not in u or 'eq.'+k in u])
    rt.continue_()
ANI="document.getAnimations().filter(a=>a.effect.getTiming().iterations===1&&a.constructor.name!=='CSSTransition').map(a=>[a.effect.getTiming().duration+a.effect.getTiming().delay,[...new Set(a.effect.getKeyframes().flatMap(k=>Object.keys(k)))].filter(k=>!['offset','easing','composite','computedOffset','transformOrigin'].includes(k))])"
def check(L):
    for d,k in L: assert d<600 and all(x in('transform','opacity','strokeDasharray','strokeDashoffset','scale','backgroundColor') for x in k),(d,k)
def op(b,rm='no-preference'):
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,service_workers='block',reduced_motion=rm); c.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}"); c.route('**/*.supabase.co/**',handler); c.route('**/fonts.*/**',lambda r:r.abort())
    g=c.new_page(); g.errs=[]; g.on('pageerror',lambda e:g.errs.append(str(e))); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(5500); g.cdp=c.new_cdp_session(g); return g
def drag(g,x,y,x2,y2,end=True,n=10):
    s=lambda t,p: g.cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':p}); s('touchStart',[{'x':x,'y':y}])
    for i in range(1,n+1): s('touchMove',[{'x':x+(x2-x)*i/n,'y':y+(y2-y)*i/n}]); g.wait_for_timeout(16)
    if end: s('touchEnd',[])
def go(g,h,ms=900): g.evaluate("h=>{location.hash=h}",h); g.wait_for_timeout(ms)
ICE="()=>+document.querySelector('#pullG .ice').style.opacity"
with sync_playwright() as p:
    b=p.chromium.launch(); g=op(b)
    # 1. empty page: plate, button to the work, the lid lifts only once
    go(g,'omar-orders',150); assert g.locator('.estate.go').count()==1; check(g.evaluate("()=>"+ANI)); g.wait_for_timeout(700); assert 'Nothing ordered yet' in g.inner_text('#modPg')
    g.evaluate("()=>window.__T.emptyState(document.getElementById('modPg'),{title:'Nothing ordered yet'})"); assert g.locator('.estate').count()==2 and g.locator('.estate.go').count()==1,'the lid lifts again'
    g.click('.estate .btn'); g.wait_for_timeout(700); assert g.evaluate("location.hash")=='#sofia-smartorder'
    # 2. refresh without a cloud: the ice never falls
    go(g,''); assert g.evaluate("()=>window.__T.refreshData()")is False
    drag(g,200,300,204,480); g.wait_for_timeout(60); g.wait_for_timeout(200); assert g.evaluate(ICE)==0; g.wait_for_timeout(1200); assert g.evaluate("()=>document.getElementById('pullG').hidden&&!document.getElementById('listScroll').style.transform")
    # a real answer: the ice falls. A cloud that fails: it does not.
    g.evaluate("window.__T.cloudSignIn('o@b.c','password1')"); g.wait_for_timeout(3500)
    drag(g,200,300,204,480); g.wait_for_function(ICE,timeout=9000); check(g.evaluate("()=>"+ANI)); g.wait_for_timeout(1300); assert g.evaluate("()=>document.getElementById('pullG').hidden")
    FAIL['chats']=True; g.evaluate("()=>{window.__ice=0;new MutationObserver(()=>{if(+document.querySelector('#pullG .ice').style.opacity)window.__ice=1}).observe(document.getElementById('pullG'),{attributes:true,subtree:true})}")
    drag(g,200,300,204,480); g.wait_for_timeout(3000); assert g.evaluate("()=>window.__ice")==0,'ice without an answer'; assert g.evaluate("()=>document.getElementById('pullG').hidden"); FAIL['chats']=False
    # a normal scroll down the list is not a refresh
    drag(g,200,600,200,300); assert g.evaluate("()=>document.getElementById('listScroll').scrollTop")>50; g.evaluate("()=>{document.getElementById('listScroll').scrollTop=0}"); g.wait_for_timeout(500)
    # 3. approvals
    g.evaluate("window.__T.cloudSync(true)"); g.wait_for_timeout(2500); go(g,'sofia-approvals'); assert g.locator('.apsw').count()==3,g.inner_text('#modPg')
    bx=lambda: g.locator('.apsw').first.bounding_box()
    q=bx(); mid=q['y']+30; drag(g,60,mid,60+q['width']*.25,mid); g.wait_for_timeout(700); assert all(r['status']=='pending' for r in REQ),'a small swipe counted'
    drag(g,60,mid+60,75,mid-60); g.wait_for_timeout(500); assert all(r['status']=='pending' for r in REQ); g.evaluate("()=>{document.getElementById('modPg').scrollTop=0}")
    FAIL['req']=True; q=bx(); mid=q['y']+30; drag(g,40,mid,40+q['width']*.6,mid); g.wait_for_timeout(1200); assert g.locator('.apst').count()==0 and g.locator('.apsw').count()==3 and all(r['status']=='pending' for r in REQ),'stamp without saving'; FAIL['req']=False; g.wait_for_timeout(400)
    st=g.evaluate("()=>JSON.stringify(window.__T.getS().chats.sofia.inv.map(i=>i.qty))"); q=bx(); mid=q['y']+30; drag(g,40,mid,40+q['width']*.6,mid)
    g.wait_for_selector('.apst',timeout=3000); assert g.inner_text('.apst')=='APPROVED' and sum(r['status']=='approved' for r in REQ)==1; check(g.evaluate("()=>"+ANI)); g.wait_for_timeout(900); assert g.locator('.apsw').count()==2; assert g.evaluate("()=>JSON.stringify(window.__T.getS().chats.sofia.inv.map(i=>i.qty))")==st,'approve changed stock'
    q=bx(); mid=q['y']+30; drag(g,340,mid,340-q['width']*.6,mid); g.wait_for_timeout(1500); assert sum(r['status']=='rejected' for r in REQ)==1
    assert g.locator('.apsw .apcard button',has_text='Approve').count()==1,g.inner_text('#modPg'); g.locator('.apsw .apcard button',has_text='Approve').click(); g.wait_for_timeout(1800); assert 'All done' in g.inner_text('#modPg')
    # 4. picture opens the page, row opens the chat; nothing stays behind
    go(g,''); g.locator('#chatList a[href="#sofia"] .av').first.click(); g.wait_for_timeout(120); assert g.evaluate("location.hash")=='#sofia-info'; check(g.evaluate("()=>"+ANI)); g.wait_for_timeout(700)
    assert g.evaluate("()=>[...document.body.children].filter(x=>x.classList.contains('av')).length")==0 and g.evaluate("()=>getComputedStyle(document.querySelector('.ihead .av')).visibility")=='visible'
    g.evaluate("()=>history.back()"); g.wait_for_timeout(120); check(g.evaluate("()=>"+ANI)); g.wait_for_timeout(700); assert g.evaluate("location.hash")=='' and g.evaluate("()=>getComputedStyle(document.querySelector('#chatList a[href=\"#sofia\"] .av')).visibility")=='visible'
    g.locator('#chatList a[href="#sofia"]').first.click(position={'x':150,'y':20}); g.wait_for_timeout(700); assert g.evaluate("location.hash")=='#sofia'
    # 5. send and tabs
    g.fill('#text','hello'); g.click('.send'); g.wait_for_timeout(30); check(g.evaluate("()=>"+ANI)); g.wait_for_timeout(1500); go(g,'')
    g.locator('#tabBar button').nth(1).click(); g.wait_for_timeout(60); check(g.evaluate("()=>"+ANI)); g.wait_for_timeout(700); assert g.locator('#tabBar.away,.fl').count()==0
    # 6. Save shows the tick only when it saved
    go(g,''); g.keyboard.press('Escape'); go(g,'leo-guests-new',1200); s=g.locator('#modPg button.btn',has_text=re.compile('^Save')).first; s.click(); g.wait_for_timeout(120); assert g.locator('.svtick').count()==0,'tick without a name'
    g.locator('#modPg input').first.fill('Test Guest'); s.click(); g.wait_for_selector('.svtick',timeout=1500); g.wait_for_timeout(900); assert g.locator('.svtick').count()==0
    # 7. the ring changes no stock
    st=g.evaluate("()=>JSON.stringify(window.__T.getS().chats.sofia.inv.map(i=>i.qty))"); go(g,'sofia-counting',1000); assert g.locator('.cnring').count()==1 and g.locator('.cndone').count()==0; assert g.evaluate("()=>JSON.stringify(window.__T.getS().chats.sofia.inv.map(i=>i.qty))")==st
    assert not g.errs,g.errs
    # 8. less motion: the end at once
    g=op(b,'reduce'); go(g,'omar-orders',100); assert g.locator('.estate.go').count()==0; go(g,'',300); g.locator('#chatList a[href="#sofia"] .av').first.click(); g.wait_for_timeout(50); assert g.evaluate("()=>"+ANI)==[]; assert g.evaluate("location.hash")=='#sofia-info'; assert not g.errs,g.errs
    b.close(); print('movements OK')

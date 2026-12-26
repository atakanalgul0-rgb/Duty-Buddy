# Engine: Last changes says who did it and is the same on every device; ended access locks a phone and hides, never deletes; a number that looks wrong is asked.
# Run with the repo's index.html served on :8768. Pretend Supabase with two people.
from playwright.sync_api import sync_playwright
import json,re,time,datetime
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
DB={'chats':{},'ch':[],'people':{'u1':dict(id='u1',full_name='Atakan',approved=True,role='owner',can_edit=True,created_at='1'),'u2':dict(id='u2',full_name='Maria',approved=True,role='member',can_edit=True,created_at='2')}}
def handler(route):
    rq=route.request; u=rq.url; m=rq.method; me=(rq.headers.get('authorization','').split('tok-')+[''])[1]; P=DB['people'].get(me,{})
    def ok(b,s=200): route.fulfill(status=s,content_type='application/json',body=json.dumps(b))
    if '/auth/v1/token' in u:
        k='u1' if 'refresh' not in u and json.loads(rq.post_data).get('email','').startswith('a') else 'u2'; return ok({'access_token':'tok-'+k,'refresh_token':'r','expires_in':36000,'user':{'id':k}})
    if '/rest/v1/profiles' in u:
        if m=='PATCH':
            assert P['role']=='owner'; DB['people'][re.search(r'id=eq\.(\w+)',u).group(1)].update(json.loads(rq.post_data)); return route.fulfill(status=204,body='')
        q=re.search(r'[&?]id=eq\.(\w+)',u); return ok([DB['people'][q.group(1)]] if q else list(DB['people'].values()))
    if '/rest/v1/changes' in u:
        if not P.get('approved'): return ok([]) if m=='GET' else ok({'message':'row-level security'},403)
        if m=='POST':
            for r in json.loads(rq.post_data): DB['ch'].append({'id':len(DB['ch'])+1,'by':me,'at':now(),**r})
            return route.fulfill(status=201,body='')
        L=[r for r in DB['ch'] if 'kind=eq.log' not in u or r['kind']=='log']; q=re.search(r'id=gt\.(\d+)',u)
        if q: L=[r for r in L if r['id']>int(q.group(1))]
        if 'id.desc' in u: L=L[::-1]
        if 'payload-' in u: L=[{'kind':r['kind'],'by':r['by'],'at':r['at'],'p':r['payload'].get('p'),'to':r['payload'].get('to')} for r in L]
        return ok(L)
    if '/rest/v1/requests' in u: return ok([])
    if '/rest/v1/chats' in u:
        if not P.get('approved'): return ok([])
        if m=='POST':
            new=[r for r in json.loads(rq.post_data) if r['assistant_id'] not in DB['chats']]
            for r in new: DB['chats'][r['assistant_id']]=r
            return ok(new,201)
        if m=='PATCH':
            k=re.search(r'assistant_id=eq\.(\w+)',u).group(1); rv=int(re.search(r'[&?]rev=eq\.(\d+)',u).group(1)); row=DB['chats'].get(k)
            if not row or row['rev']!=rv: return ok([])
            row.update(json.loads(rq.post_data)); return ok([row])
        return ok([{'assistant_id':k,'rev':v['rev'],**({'data':v['data']} if 'data' in u.split('select=')[1].split('&')[0] else {})} for k,v in DB['chats'].items() if 'assistant_id=eq.' not in u or re.search(r'assistant_id=eq\.(\w+)',u).group(1)==k])
    route.continue_()
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    def phone(mail):
        c=b.new_context(viewport={'width':393,'height':852},service_workers='block'); c.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}"); c.route('**/fonts.*/**',lambda r:r.abort()); c.route('**/*.supabase.co/**',handler)
        g=c.new_page(); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(8000); g.evaluate("m=>__T.cloudSignIn(m,'password1')",mail); g.wait_for_timeout(3000); return g
    def go(g,h): g.evaluate("h=>{location.hash=h}",h); g.wait_for_timeout(700)
    def tap(g,t):
        assert g.evaluate("t=>{const b=[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()===t&&b.offsetWidth).pop();if(b)b.click();return !!b}",t),t; g.wait_for_timeout(500)
    def say(g,t): g.fill('#text',t); g.click('.send'); g.wait_for_timeout(2600); return g.evaluate("()=>{const m=__T.getS().chats.sofia.msgs.slice(-1)[0];return [m.text,!!m.chg]}")
    A=phone('a@b.c'); M=phone('m@b.c')
    # ---- M1: Maria sells; the owner's phone shows her name, once, and the number arrives once
    I=M.evaluate("()=>{const i=__T.getS().chats.sofia.inv.filter(x=>x.code&&x.menu&&x.qty>=3&&!x.open)[0];return [i.id,i.code,i.qty]}"); Q="id=>__T.getS().chats.sofia.inv.find(x=>x.id===id).qty"
    go(M,'sofia'); say(M,I[1]+' x 1 sold'); tap(M,'✓ Confirm sold'); M.wait_for_timeout(1000); M.evaluate("__T.cloudSync(true)"); M.wait_for_timeout(1800)
    logs=[r for r in DB['ch'] if r['kind']=='log']; assert len(logs)==1 and logs[0]['payload']['n']=='Maria' and logs[0]['by']=='u2',logs
    A.evaluate("__T.cloudSync(true)"); A.wait_for_timeout(2000); assert A.evaluate(Q,I[0])==I[2]-1
    L="id=>__T.chgLoad().e.filter(e=>e[3]===id&&e[5]==='qty').map(e=>[e[6],e[7],e[11],e[12]])"
    assert A.evaluate(L,I[0])==[[I[2],I[2]-1,'Maria','u2']],A.evaluate(L,I[0]); A.evaluate("__T.cloudSync(true)"); A.wait_for_timeout(1500); assert len(A.evaluate(L,I[0]))==1 and len(M.evaluate(L,I[0]))==1
    A.evaluate("()=>{location.hash='';__T.openSettings()}"); A.wait_for_timeout(700); A.evaluate("()=>[...document.querySelectorAll('#setPg button')].find(b=>/Last changes/.test(b.innerText)).click()"); A.wait_for_timeout(700); t=A.inner_text('#setPg'); assert 'Maria · ' in t and 'All devices of your team' in t,t[:500]
    # the owner's undo goes back to Maria with his name
    A.evaluate("()=>[...document.querySelectorAll('#setPg .chgc')].find(c=>/Maria/.test(c.innerText)).querySelector('.chgb').click()"); A.wait_for_timeout(600); A.evaluate("__T.cloudSync(true)"); A.wait_for_timeout(1800); M.evaluate("__T.cloudSync(true)"); M.wait_for_timeout(2000)
    assert M.evaluate(Q,I[0])==I[2] and M.evaluate(L,I[0])[-1][2]=='Atakan',M.evaluate(L,I[0])
    # ---- M3: a number that looks wrong is asked, nothing changes
    M.evaluate("id=>{const i=__T.getS().chats.sofia.inv.find(x=>x.id===id);i.qty=3;i.open=0;delete i.pmax}",I[0]); go(M,'sofia')
    r=say(M,I[1]+' x 5 sold'); assert r==['You typed 5, but there are only 3 in stock.\nIs the number right?',True],r; assert M.evaluate(Q,I[0])==3; assert M.evaluate("()=>[...document.querySelectorAll('.chg ~ .btns button')].slice(-2).map(b=>b.innerText)")==['Yes, sell 3','Count first']; tap(M,'Count first'); assert M.evaluate(Q,I[0])==3
    for t,w in ((' x 0 sold','That is 0 bottles'),(' x -2 sold','That is 0 bottles'),(' x 2 sold tomorrow','has not come yet')): r=say(M,I[1]+t); assert w in r[0] and not r[1],(t,r)
    d=datetime.date.today()+datetime.timedelta(days=3); r=say(M,I[1]+' x 2 sold on '+d.strftime('%-d %B')); assert 'has not come yet' in r[0],r
    r=say(M,I[1]+' x 500 add to stock'); assert '500 bottles is a lot' in r[0] and r[1],r; tap(M,'Cancel')
    for t in (' x 12 add to stock',' x 2 sold',' x 0.5 sold',' x 10 sold yesterday'): r=say(M,I[1]+t); assert r[1] and ('Check, then' in r[0] or 'x 10' in t),(t,r); M.evaluate("()=>[...document.querySelectorAll('.chg ~ .btns button')].pop().click()"); M.wait_for_timeout(300)
    assert M.evaluate(Q,I[0])==3
    # ---- M2: the owner ends Maria's access
    if not A.evaluate("()=>[...document.querySelectorAll('#setPg button')].some(b=>/Cloud account/.test(b.innerText)&&b.offsetWidth)"): A.evaluate("()=>document.querySelector('#setPg .sbar button').click()"); A.wait_for_timeout(600)
    A.evaluate("()=>[...document.querySelectorAll('#setPg button')].find(b=>/Cloud account/.test(b.innerText)&&b.offsetWidth).click()"); A.wait_for_timeout(1500)
    pr=A.locator('[data-person=u2]'); assert 'can edit · last change today' in pr.inner_text(),pr.inner_text(); pr.locator('button',has_text='Change').click(); A.wait_for_timeout(500); tap(A,'End access'); tap(A,'End access'); A.wait_for_timeout(1500)
    assert DB['people']['u2']['approved'] is False and 'access ended today' in A.locator('[data-person=u2]').inner_text()
    n=M.evaluate("()=>localStorage.getItem('dutybuddy.v2').length"); M.evaluate("__T.cloudSync(false)"); M.wait_for_timeout(1500); assert M.locator('#accScr').count()==1 and M.evaluate("()=>document.getElementById('app').inert")
    M.reload(); M.wait_for_timeout(4000); assert M.locator('#accScr').is_visible() and 'Nothing was deleted' in M.inner_text('#accScr'); assert M.locator('#accScr [data-gb]').count()==0; M.evaluate("()=>history.back()"); M.wait_for_timeout(500); M.keyboard.press('Escape'); assert M.locator('#accScr').count()==1; assert abs(M.evaluate("()=>localStorage.getItem('dutybuddy.v2').length")-n)<n*.05,'nothing may be deleted'
    # give back: the phone opens again
    A.evaluate("()=>[...document.querySelectorAll('[data-person=u2] button')].pop().click()"); A.wait_for_timeout(1200); tap(M,'Check again'); M.wait_for_timeout(2000); assert M.locator('#accScr').count()==0 and not M.evaluate("()=>document.getElementById('app').inert") and M.evaluate(Q,I[0])==3
    # a new person who waits for the owner is not "ended"
    DB['people']['u2']['approved']=False; N=phone('m@b.c'); assert N.locator('#accScr').count()==0
    assert not errs,errs; b.close(); print('engine OK')

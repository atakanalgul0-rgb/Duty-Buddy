# Run: python3 -m http.server 8768 in repo root, then python3 tests/admin-inbox.py
# Rule 16: a view-only account can only ASK; the owner decides in the General Manager inbox. Mock Supabase.
from playwright.sync_api import sync_playwright
import json,re,uuid
DB={'chats':{},'req':[]}; PROFILE={'approved':True,'role':'owner','full_name':'Owner','can_edit':True}
def handler(route):
    rq=route.request; u=rq.url; m=rq.method
    def ok(b,s=200): route.fulfill(status=s,content_type='application/json',body=json.dumps(b))
    if '/auth/v1/token' in u: return ok({'access_token':'t','refresh_token':'r','expires_in':3600,'user':{'id':'u-'+PROFILE['role']}})
    if '/rest/v1/profiles' in u: return ok([PROFILE])
    if '/rest/v1/requests' in u:
        if m=='POST':
            b=json.loads(rq.post_data)[0]; r={'id':str(uuid.uuid4()),'created_at':'2026-12-14T10:00:00Z','by':'u-member','by_name':b.get('by_name') or 'Leo','manager':b['manager'],'text':b['text'],'summary':b['summary'],'status':'pending','decided_at':None}
            DB['req'].append(r); return ok([r],201)
        if m=='PATCH':
            rid=re.search(r'id=eq\.([\w-]+)',u).group(1); b=json.loads(rq.post_data)
            for r in DB['req']:
                if r['id']==rid: r.update(b)
            return route.fulfill(status=204,body='')
        mm=re.search(r'id=in\.\(([^)]*)\)',u)
        if mm: ids=mm.group(1).split(','); return ok([{'id':r['id'],'status':r['status']} for r in DB['req'] if r['id'] in ids])
        if PROFILE['role']!='owner': return ok([])
        return ok(list(reversed(DB['req'])))
    if '/rest/v1/chats' in u:
        if m=='POST':
            new=[r for r in json.loads(rq.post_data) if r['assistant_id'] not in DB['chats']]
            for r in new: DB['chats'][r['assistant_id']]=r
            return ok(new,201)
        if m=='PATCH':
            k=re.search(r'assistant_id=eq\.(\w+)',u).group(1); rv=int(re.search(r'[&?]rev=eq\.(\d+)',u).group(1)); row=DB['chats'].get(k)
            if not row or row['rev']!=rv: return ok([])
            row.update(json.loads(rq.post_data)); return ok([row])
        return ok([{'assistant_id':k,'rev':v['rev'],'data':v['data']} for k,v in DB['chats'].items() if 'assistant_id=eq.' not in u or re.search(r'assistant_id=eq\.(\w+)',u).group(1)==k])
    route.continue_()
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    def phone():
        ctx=b.new_context(viewport={'width':390,'height':780}); ctx.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
        ctx.route('**/*.supabase.co/**',handler); pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.route("**/fonts.*/**",lambda r:r.abort())
        pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(2500); return ctx,pg
    # owner phone first uploads the starter data so the member can pull it
    co,O=phone(); O.evaluate("window.__T.cloudSignIn('o@b.c','password1')"); O.wait_for_timeout(2500)
    assert 'admin' not in DB['chats'],'admin inbox must never be uploaded'
    PROFILE.update({'role':'member','can_edit':False,'full_name':'Leo'})
    cv,V=phone(); V.evaluate("window.__T.cloudSignIn('m@b.c','password1')"); V.wait_for_timeout(2500)
    q0=V.evaluate("window.__T.getS().chats.sofia.inv[0].qty")
    assert 'General Manager' not in V.evaluate("document.getElementById('chatList').innerText"),'viewer sees the admin inbox'
    V.evaluate("location.hash='sofia'"); V.wait_for_timeout(800)
    V.fill('#text','200101132 x 1 sold'); V.click('.send'); V.wait_for_timeout(4500)
    txt=V.evaluate("document.getElementById('msgs').innerText"); assert 'ask the admin' in txt,txt[-300:]
    assert V.evaluate("window.__T.getS().chats.sofia.inv[0].qty")==q0,'view-only account changed stock'
    V.click('#msgs .btns button:has-text("Ask admin")'); V.wait_for_timeout(1500)
    assert len(DB['req'])==1 and DB['req'][0]['manager']=='sofia' and DB['req'][0]['text']=='200101132 x 1 sold',DB['req']
    assert 'Sent to the General Manager' in V.evaluate("document.getElementById('msgs').innerText")
    # owner receives it
    PROFILE.update({'role':'owner','can_edit':True,'full_name':'Owner'})
    O.evaluate("window.__T.cloudSync(true)")
    try: O.wait_for_function("window.__T.getS().chats.admin.reqs.length>=1",timeout=9000)
    except Exception: pass
    O.wait_for_timeout(300)
    assert O.evaluate("window.__T.getS().chats.admin.reqs.length")==1 and O.evaluate("window.__T.getS().chats.admin.unread")==1
    assert 'General Manager' in O.evaluate("document.getElementById('chatList').innerText")
    O.evaluate("location.hash='admin'"); O.wait_for_timeout(800)
    assert '200101132 x 1 sold' in O.evaluate("document.getElementById('msgs').innerText")
    O.click('#msgs .btns button:has-text("Later")'); O.wait_for_timeout(1000)
    assert DB['req'][0]['status']=='later' and O.evaluate("document.getElementById('chatSub').textContent")=='1 waiting'
    qo=O.evaluate("window.__T.getS().chats.sofia.inv[0].qty")
    O.click('#msgs .btns button:has-text("Approve")'); O.wait_for_timeout(1500)
    assert DB['req'][0]['status']=='approved'
    # approval types the command into Sofia's chat as a normal stock card; stock changes only when saved (rules 2 and 6)
    assert O.evaluate("window.__T.getS().chats.sofia.inv[0].qty")==qo,'approve changed stock without the card Save'
    ms=O.evaluate("window.__T.getS().chats.sofia.msgs.slice(-3).map(function(m){return (m.from||'')+':'+(m.text||'')+(m.chg?'[chg]':'')})"); assert any('200101132 x 1 sold' in x for x in ms) and any('[chg]' in x for x in ms),ms
    assert 'admin' not in DB['chats']
    # requester hears the answer
    PROFILE.update({'role':'member','can_edit':False})
    V.evaluate("window.__T.cloudSync(true)"); V.wait_for_timeout(1500)
    assert 'The admin approved' in V.evaluate("JSON.stringify(window.__T.getS().chats.sofia.msgs.slice(-3))")
    # a view-only share link has no way to ask
    assert not errs,errs[:3]
    print('admin-inbox OK')

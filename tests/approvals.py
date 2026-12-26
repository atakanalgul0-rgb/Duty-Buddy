# Run: python3 -m http.server 8768 in repo root, then python3 tests/approvals.py
# Rule 47: the Approvals button sits above Send in a manager's chat, shows the count of that manager's
# waiting requests, opens the Approvals page (Waiting / Info / Done). Approve never changes stock itself
# (rule 16: the card goes to the chat and still needs Save). Shelf moves are info only. Mock Supabase.
from playwright.sync_api import sync_playwright
import json,re,uuid
DB={'chats':{},'req':[]}; PROFILE={'approved':True,'role':'owner','full_name':'Owner','can_edit':True}
def mk(mgr,text,by):
    DB['req'].append({'id':str(uuid.uuid4()),'created_at':'2026-12-21T1%d:00:00Z'%len(DB['req']),'by':'u-m','by_name':by,'manager':mgr,'text':text,'summary':text,'status':'pending','decided_at':None})
def handler(route):
    rq=route.request; u=rq.url; m=rq.method
    def ok(b,s=200): route.fulfill(status=s,content_type='application/json',body=json.dumps(b))
    if '/auth/v1/token' in u: return ok({'access_token':'t','refresh_token':'r','expires_in':3600,'user':{'id':'u-'+PROFILE['role']}})
    if '/rest/v1/profiles' in u: return ok([PROFILE])
    if '/rest/v1/requests' in u:
        if m=='PATCH':
            rid=re.search(r'id=eq\.([\w-]+)',u).group(1); b=json.loads(rq.post_data)
            for r in DB['req']:
                if r['id']==rid: r.update(b)
            return route.fulfill(status=204,body='')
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
    ctx=b.new_context(viewport={'width':390,'height':844}); ctx.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    ctx.route('**/*.supabase.co/**',handler); O=ctx.new_page(); O.on('pageerror',lambda e:errs.append(str(e))); O.route("**/fonts.*/**",lambda r:r.abort())
    O.goto('http://localhost:8768/index.html'); O.wait_for_timeout(2500)
    # no requests: no button
    O.evaluate("location.hash='sofia'"); O.wait_for_timeout(700)
    assert O.evaluate("document.getElementById('aprRow').hidden"),'button shows with nothing waiting'
    mk('sofia','200101132 x 1 sold','Lina'); mk('sofia','2 white wine glasses broken','Omar K.'); mk('sofia','Opus One x 1 corked','Omar K.')
    mk('sofia','Puligny-Montrachet x 3 moved from Swisscave 1 Shelf 1 to Swisscave 2 Shelf 1','Lina'); mk('marco','sugar 15 gram spilled','Chef')
    O.evaluate("window.__T.cloudSignIn('o@b.c','password1')"); O.wait_for_timeout(2500)
    O.evaluate("window.__T.cloudSync(true)")
    try: O.wait_for_function("window.__T.getS().chats.admin.reqs.length>=5",timeout=9000)
    except Exception: pass
    O.evaluate("location.hash='admin'"); O.wait_for_timeout(400); O.evaluate("location.hash='sofia'"); O.wait_for_timeout(800)
    assert not O.evaluate("document.getElementById('aprRow').hidden"),'button hidden with requests waiting'
    assert O.evaluate("document.getElementById('aprN').textContent")=='4',O.evaluate("document.getElementById('aprN').textContent")
    # sits above Send, on the right
    bb=O.evaluate("(function(){var a=document.getElementById('aprBtn').getBoundingClientRect(),s=document.querySelector('#composer .send').getBoundingClientRect();return [a.bottom<=s.top+1,Math.abs((a.left+a.right)/2-(s.left+s.right)/2)<16,a.width>=52]})()")
    assert all(bb),bb
    # Marco's chat shows only his own
    O.evaluate("location.hash='marco'"); O.wait_for_timeout(600)
    assert O.evaluate("document.getElementById('aprN').textContent")=='1'
    O.evaluate("location.hash='sofia'"); O.wait_for_timeout(600)
    O.click('#aprBtn'); O.wait_for_timeout(800)
    assert O.evaluate("location.hash")=='#sofia-approvals'
    pg=O.evaluate("document.getElementById('modPg').innerText")
    assert 'Waiting · 3' in pg and 'Info · 1' in pg and 'Done · 0' in pg,pg[:400]
    for k in ['Sales 1','Wastage 1','Breakage 1']: assert k in pg,(k,pg[:500])
    assert 'Puligny' not in pg,'shelf move must sit under Info'
    # filter
    O.click('.apchips button:has-text("Breakage")'); O.wait_for_timeout(300)
    t=O.evaluate("document.getElementById('modPg').innerText"); assert 'glasses broken' in t and 'x 1 sold' not in t
    O.click('.apchips button:has-text("All")'); O.wait_for_timeout(300)
    # approve the sale: card in Sofia's chat, stock unchanged (rules 6, 16)
    q0=O.evaluate("window.__T.getS().chats.sofia.inv[0].qty")
    O.click('.apcard:has-text("x 1 sold") button:has-text("Approve")'); O.wait_for_timeout(1500)
    st=[r['status'] for r in DB['req'] if r['text']=='200101132 x 1 sold'][0]; assert st=='approved',st
    assert O.evaluate("window.__T.getS().chats.sofia.inv[0].qty")==q0,'approve changed stock without Save'
    ms=O.evaluate("window.__T.getS().chats.sofia.msgs.slice(-3).map(function(m){return (m.from||'')+':'+(m.text||'')+(m.chg?'[chg]':'')})")
    assert any('200101132 x 1 sold' in x for x in ms) and any('[chg]' in x for x in ms),ms
    # reject
    O.click('.apcard:has-text("corked") button:has-text("Reject")'); O.wait_for_timeout(1200)
    assert [r['status'] for r in DB['req'] if 'corked' in r['text']][0]=='rejected'
    t=O.evaluate("document.getElementById('modPg').innerText"); assert 'Waiting · 1' in t and 'Done · 2' in t,t[:300]
    # info: seen, never touches the request or stock
    O.click('.apseg button:has-text("Info")'); O.wait_for_timeout(300)
    O.click('.apcard button:has-text("Seen")'); O.wait_for_timeout(500)
    assert [r['status'] for r in DB['req'] if 'Puligny' in r['text']][0]=='pending'
    t=O.evaluate("document.getElementById('modPg').innerText"); assert 'Info · 0' in t and 'Done · 3' in t,t[:300]
    O.evaluate("location.hash='sofia'"); O.wait_for_timeout(700)
    assert O.evaluate("document.getElementById('aprN').textContent")=='1'
    # Team meeting and the GM inbox never show it
    O.evaluate("location.hash='team'"); O.wait_for_timeout(500); assert O.evaluate("document.getElementById('aprRow').hidden")
    O.evaluate("location.hash='admin'"); O.wait_for_timeout(500); assert O.evaluate("document.getElementById('aprRow').hidden")
    assert 'admin' not in DB['chats'],'admin inbox uploaded'
    assert not errs,errs[:3]
    print('approvals OK')

# Run: python3 -m http.server 8768 in repo root, then python3 tests/cloud-sync.py
# Cloud sync against a mock Supabase: first device uploads, a fresh device pulls (never overwrites the cloud with starter data),
# changes travel both ways, managers stay separate (rule 11), a live share link returns no cost.
from playwright.sync_api import sync_playwright
import json,re
DB={'chats':{},'links':{}}; PROFILE={'approved':True,'role':'owner','full_name':'T','can_edit':True}
def strip(j):
    if isinstance(j,dict): return {k:strip(v) for k,v in j.items() if 'cost' not in k.lower() and k!='cx'}
    if isinstance(j,list): return [strip(x) for x in j]
    return j
def handler(route):
    rq=route.request; u=rq.url; m=rq.method
    def ok(b,s=200): route.fulfill(status=s,content_type='application/json',body=json.dumps(b))
    if '/auth/v1/token' in u: return ok({'access_token':'t','refresh_token':'r','expires_in':3600,'user':{'id':'u1'}})
    if '/rest/v1/profiles' in u: return ok([PROFILE])
    if '/rpc/shared_rev' in u:
        tok=json.loads(rq.post_data)['p_token']; l=DB['links'].get(tok)
        return ok(DB['chats'][l['assistant_id']]['rev'] if l else None)
    if '/rpc/shared_chat' in u:
        tok=json.loads(rq.post_data)['p_token']; l=DB['links'].get(tok)
        if not l: return ok(None)
        c=json.loads(DB['chats'][l['assistant_id']]['data']['json'])
        for k in ('msgs','undo','pendingText','filePend','countPend','puPend','evDraft','lgDraft','feedback','notes'): c.pop(k,None)
        c=strip(c)
        if not l['show_prices']: c['inv']=[{k:v for k,v in i.items() if k not in ('price','gprice')} for i in c['inv']]
        return ok({'a':l['assistant_id'],'pr':l['show_prices'],'t':'2026-12-13T10:00:00Z','rev':DB['chats'][l['assistant_id']]['rev'],'chat':c})
    if '/rest/v1/share_links' in u:
        if m=='POST':
            b=json.loads(rq.post_data); tok='a'*20+str(len(DB['links'])); DB['links'][tok]=b; return ok([{'token':tok}],201)
        return ok([])
    if '/rest/v1/chats' in u:
        if m=='POST':  # insert only: a row that is there already is left alone (ignore-duplicates)
            new=[r for r in json.loads(rq.post_data) if r['assistant_id'] not in DB['chats']]
            for r in new: DB['chats'][r['assistant_id']]=r
            return ok(new,201)
        if m=='PATCH':  # only when nobody wrote in between: rev must still be the one the phone knows
            k=re.search(r'assistant_id=eq\.(\w+)',u).group(1); rv=int(re.search(r'[&?]rev=eq\.(\d+)',u).group(1)); row=DB['chats'].get(k)
            if not row or row['rev']!=rv: return ok([])
            row.update(json.loads(rq.post_data)); return ok([row])
        rows=[{'assistant_id':k,'rev':v['rev'],**({'data':v['data']} if 'data' in u.split('select=')[1].split('&')[0] else {})} for k,v in DB['chats'].items() if 'assistant_id=eq.' not in u or re.search(r'assistant_id=eq\.(\w+)',u).group(1)==k]
        return ok(rows)
    route.continue_()
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    def phone():
        ctx=b.new_context(viewport={'width':1280,'height':720}); ctx.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
        ctx.route('**/*.supabase.co/**',handler); pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.route("**/fonts.*/**",lambda r:r.abort())
        pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(2500); return ctx,pg
    ca,A=phone()
    A.evaluate("window.__T.getS().chats.leo.inv.push({id:'l1',code:'200110523',name:'Ruinart, Brut, Blanc de Blancs',qty:3,open:0,type:'Sparkling',size:750,menu:true,price:'',gprice:''}); window.__T.getS().chats.leo.rev=Date.now();")
    n0=A.evaluate("window.__T.getS().chats.sofia.inv.length"); q0=A.evaluate("window.__T.getS().chats.sofia.inv[0].qty")
    A.evaluate("window.__T.cloudSignIn('a@b.c','password1')"); A.wait_for_timeout(2500)
    assert 'sofia' in DB['chats'] and 'leo' in DB['chats'],list(DB['chats'])
    cb,B=phone()
    B.evaluate("window.__T.cloudSignIn('a@b.c','password1')"); B.wait_for_timeout(2500)
    assert B.evaluate("window.__T.getS().chats.sofia.inv.length")==n0
    assert B.evaluate("window.__T.getS().chats.leo.inv.length")==1
    assert DB['chats']['sofia']['rev']==json.loads(json.dumps(DB['chats']['sofia']))['rev']
    # B sells one bottle, A receives it
    B.evaluate("(function(){var c=window.__T.getS().chats.sofia; c.inv[0].qty="+str(q0)+"-1; window.__T.save();})()"); B.wait_for_timeout(500)
    B.evaluate("window.__T.cloudSync(true)"); B.wait_for_timeout(1500)
    A.evaluate("window.__T.cloudSync(true)"); A.wait_for_timeout(1500)
    assert A.evaluate("window.__T.getS().chats.sofia.inv[0].qty")==q0-1,A.evaluate("window.__T.getS().chats.sofia.inv[0].qty")
    # rule 11: Sofia's numbers never moved into Leo
    assert A.evaluate("window.__T.getS().chats.leo.inv.length")==1 and A.evaluate("window.__T.getS().chats.leo.inv[0].qty")==3
    # live share link: whole chat, never cost
    A.evaluate("(function(){var c=window.__T.getS().chats.sofia; c.inv[0].cost=11.5; c.costs=[{n:'x',v:1}]; c.sales=[{d:'2026-12-12',n:'Test wine',q:2}]; c.rev=Date.now(); window.__T.save();})()"); A.wait_for_timeout(500); A.evaluate("window.__T.cloudSync(true)"); A.wait_for_timeout(1500)
    url=A.evaluate("window.__T.shareLive('sofia',false)"); assert '?s=' in url,url
    tok=url.split('?s=')[1]; r=A.evaluate("window.__T.shareFetch('%s')"%tok); assert r['a']=='sofia' and len(r['chat']['inv'])==n0
    assert A.evaluate("window.__T.shareFetch('zzzzzzzzzzzzzzzzzzzz').then(function(){return 'bad'}).catch(function(e){return e.message})")=='inactive'
    v=ca.new_page(); v.on('pageerror',lambda e:errs.append(str(e))); v.route('**/fonts.*/**',lambda r:r.abort()); v.goto(url); v.wait_for_timeout(5000)
    assert v.evaluate("document.body.classList.contains('vo')") and v.evaluate("document.getElementById('chatName').textContent")=='Sofia'
    assert v.evaluate('window.__T.getS().chats.sofia.inv.length')==n0
    assert v.evaluate("window.__T.getS().chats.sofia.sales.length")==1,'sales missing in link'
    assert v.evaluate("(function(){var c=window.__T.getS().chats.sofia; return c.inv[0].cost===undefined && !(c.costs&&c.costs.length) && JSON.stringify(c).indexOf('11.5')<0;})()"),'cost leaked into link'
    assert 'price' not in v.evaluate("JSON.stringify(window.__T.getS().chats.sofia.inv[0])"),'price shown without permission'
    # typed change in the link is refused
    v.fill('#text','Ruinart x 1 sold'); v.click('.send'); v.wait_for_timeout(4500)
    assert 'I can answer questions' in v.evaluate("document.getElementById('msgs').innerText"),'typed change not refused in live link'
    v.fill('#text','sales'); v.click('.send'); v.wait_for_timeout(3000)
    # view-only member: sees everything (incl. cost), cannot push, typed changes refused
    PROFILE.update({'role':'member','can_edit':False})
    cc,C=phone(); C.evaluate("window.__T.cloudSignIn('m@b.c','password1')"); C.wait_for_timeout(2500)
    assert C.evaluate("window.__T.getS().chats.sofia.inv.length")==n0 and C.evaluate("window.__T.getS().chats.sofia.sales.length")==1
    rev0=DB['chats']['sofia']['rev']
    C.evaluate("(function(){var c=window.__T.getS().chats.sofia; c.inv[1].qty=999; c.rev=Date.now()+99999; window.__T.save();})()"); C.wait_for_timeout(500)
    C.evaluate("window.__T.cloudSync(true)"); C.wait_for_timeout(1500)
    assert DB['chats']['sofia']['rev']==rev0,'view-only member pushed'
    assert json.loads(DB['chats']['sofia']['data']['json'])['inv'][1]['qty']!=999
    assert C.evaluate("window.__T.getS().chats.sofia.inv[1].qty")!=999,'member kept local change'
    PROFILE.update({'role':'owner','can_edit':True})
    # rule 57: Refresh data really asks the cloud, and waiting for approval never blocks a later sync
    A.evaluate("window.__T.cloudSync(true)"); A.wait_for_timeout(1500); B.evaluate("window.__T.cloudSync(true)"); B.wait_for_timeout(1500)
    PROFILE['approved']=False; B.evaluate("window.__T.cloudSync(true)"); B.wait_for_timeout(1200); PROFILE['approved']=True
    A.evaluate("(function(){var c=window.__T.getS().chats.sofia; c.inv[2].qty=77; window.__T.save();})()"); A.wait_for_timeout(500); A.evaluate("window.__T.cloudSync(true)"); A.wait_for_timeout(1500)
    B.evaluate("document.getElementById('refreshBtn').click()"); B.wait_for_timeout(2500)
    assert B.evaluate("window.__T.getS().chats.sofia.inv[2].qty")==77,'Refresh data did not get the newest cloud data'
    assert not errs,errs
    print('cloud sync OK',n0)

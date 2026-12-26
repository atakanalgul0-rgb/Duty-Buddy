# B2: the cloud keeps one copy per manager per day (supabase/migrate-days.sql); the owner goes back to a day from Settings > Backup.
# Also: any restore (day, restore point, file) stays restored when the phone is signed in; the cloud does not bring the old content back.
from playwright.sync_api import sync_playwright
import json,re,datetime
sql=open('supabase/migrate-days.sql').read(); assert 'chat_days_owner' in sql and 'is_owner()' in sql and 'grant select on public.chat_days' in sql and 'delete from public.chats' not in sql
DB={}; DAYS={}; ME={'approved':True,'role':'owner','full_name':'T','can_edit':True}; T0=datetime.date.today()
def day(n): return (T0-datetime.timedelta(days=n)).isoformat()
def handler(route):
    rq=route.request; u=rq.url; m=rq.method
    def ok(b,s=200): route.fulfill(status=s,content_type='application/json',body=json.dumps(b))
    if '/auth/v1/token' in u: return ok({'access_token':'t','refresh_token':'r','expires_in':3600,'user':{'id':'u1'}})
    if '/rest/v1/profiles' in u: return ok([ME])
    if '/rest/v1/chat_days' in u:
        if DAYS.get('off'): return ok({'message':"Could not find the table 'public.chat_days'"},404)
        q=re.search(r'assistant_id=eq\.(\w+)&day=eq\.([\d-]+)',u)
        return ok([{'data':DAYS[(q.group(1),q.group(2))]}] if q else [{'assistant_id':a,'day':d} for a,d in DAYS])
    if '/rest/v1/chats' in u:
        if m=='POST':
            new=[r for r in json.loads(rq.post_data) if r['assistant_id'] not in DB]
            for r in new: DB[r['assistant_id']]=r
            return ok(new,201)
        if m=='PATCH':
            k=re.search(r'assistant_id=eq\.(\w+)',u).group(1); rv=int(re.search(r'[&?]rev=eq\.(\d+)',u).group(1)); row=DB.get(k)
            if not row or row['rev']!=rv: return ok([])
            row.update(json.loads(rq.post_data)); return ok([row])
        q=re.search(r'assistant_id=eq\.(\w+)',u); return ok([v for k,v in DB.items() if not q or q.group(1)==k])
    return ok([])
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]; ctx=b.new_context(viewport={'width':393,'height':852}); ctx.add_init_script("localStorage.setItem('dutybuddy.tour','1'); window.__DB_TEST__=function(t){window.__T=t;}"); ctx.route('**/*.supabase.co/**',handler)
    A=ctx.new_page(); A.on('pageerror',lambda e:errs.append(str(e))); A.goto('http://localhost:8768/index.html'); A.wait_for_timeout(3000)
    q=lambda: A.evaluate("window.__T.getS().chats.sofia.inv[0].qty"); cq=lambda: json.loads(DB['sofia']['data']['json'])['inv'][0]['qty']
    def put(v): A.evaluate("(function(){window.__T.getS().chats.sofia.inv[0].qty=%d; window.__T.save();})()"%v); A.wait_for_timeout(300); A.evaluate("window.__T.cloudSync(false)"); A.wait_for_timeout(1500); assert cq()==v,(cq(),v)
    A.evaluate("window.__T.cloudSignIn('a@b.c','password1')"); A.wait_for_timeout(2500)
    put(50); old=json.dumps(DB['sofia']['data']); st=A.evaluate("JSON.stringify(window.__T.serial())")
    for v in (41,42,43,44,45): put(v)
    # 1 a normal restore while signed in stays restored
    A.evaluate("s=>window.__T.applyBackup(JSON.parse(s),['sofia'],'test')",st); A.evaluate("window.__T.cloudSync(false)"); A.wait_for_timeout(2000); assert q()==50 and cq()==50,('the cloud undid the restore',q(),cq())
    # 2 which copy belongs to a day
    r=A.evaluate("""([a,b,c,d])=>window.__T.dayPlan(b,[{assistant_id:'sofia',day:a},{assistant_id:'sofia',day:d},{assistant_id:'leo',day:d},{assistant_id:'marco',day:a}],[{assistant_id:'sofia',updated_at:new Date().toISOString()},{assistant_id:'leo',updated_at:new Date().toISOString()},{assistant_id:'marco',updated_at:c+'T12:00:00Z'}])""",[day(4),day(3),day(4),day(1)])
    assert r==[{'id':'sofia','day':day(4)}],r   # leo has no copy so old, marco was not changed after that day
    # 3 the page: not switched on, then the list, then back
    put(7); DAYS['off']=1
    def openit(): A.evaluate("window.__T.openBackup()"); A.locator('#dayBtn').scroll_into_view_if_needed(); A.locator('#dayBtn').click(); A.wait_for_timeout(1200)
    openit(); assert 'migrate-days.sql' in A.locator('#toast').inner_text(); DAYS.clear()
    DAYS[('sofia',day(2))]=json.loads(old); DAYS[('leo',day(2))]=DB['leo']['data']
    for k in ('sofia','leo'): DB[k]['updated_at']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    for k in DB:
        if k not in ('sofia','leo'): DB[k]['updated_at']='2026-01-01T10:00:00Z'
    openit(); A.locator('[data-day="%s"]'%day(2)).click(); A.wait_for_timeout(400); assert A.locator('[data-who="all"]').count()==1 and A.locator('[data-who="leo"]').count()==1
    A.locator('[data-who="sofia"]').click(); A.wait_for_timeout(300); assert q()==7; A.locator('.c3').get_by_role('button',name='Go back',exact=True).click(); A.wait_for_timeout(2500)
    assert q()==50 and cq()==50,(q(),cq())
    # 4 a member never sees it
    ME.update(role='member'); A.reload(); A.wait_for_timeout(3500); A.evaluate("window.__T.openBackup()"); assert A.locator('#dayBtn').count()==0
    assert not errs,errs; b.close()
print('PASS day-copies')

# Rule 96: first start screens. FIRST: a phone that has data never sees them and is never locked out.
from playwright.sync_api import sync_playwright
import json
NO="window.__NOHOUSE=1;"; T="window.__DB_TEST__=function(t){window.__T=t;};"; ST="()=>JSON.stringify(Object.keys(localStorage).sort().filter(k=>!/alive|errlog|bkstat|bkborn/.test(k)).map(k=>[k,localStorage[k]]))"
BAD=('code sent','We sent','approved','Approved','We found your team')
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    def phone(init='',size=(393,852),url='',rm='no-preference',off=False,dark=False):
        c=b.new_context(viewport={'width':size[0],'height':size[1]},reduced_motion=rm,color_scheme='dark' if dark else 'light'); c.add_init_script(T+init); c.route('**/fonts.*/**',lambda r:r.abort()); c.route('**/*.supabase.co/**',lambda r:r.abort())
        g=c.new_page(); g.reqs=[]; g.on('request',lambda q:g.reqs.append(q.url)); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8768/index.html'+url); return g
    has=lambda g:g.locator('#fsScr').count()
    # 1 the phone with data: update (new file without data), without internet, other old keys, share link, other restaurant
    g=phone(); g.wait_for_timeout(3500); assert has(g)==0; g.evaluate("window.__T.save()"); g.wait_for_timeout(500); mem=g.evaluate("localStorage.getItem('dutybuddy.v2')"); assert len(mem)>9999; g.context.close()
    SEED=NO+"if(!localStorage.getItem('dutybuddy.v2'))localStorage.setItem('dutybuddy.v2',"+json.dumps(mem)+");"
    g=phone(SEED); g.wait_for_timeout(7000); assert has(g)==0 and g.locator('#gateScr').count()==0 and g.evaluate("document.getElementById('app').inert")is not True; n=g.evaluate("window.__T.getS().chats.sofia.inv.length"); assert n>200
    g.wait_for_function("navigator.serviceWorker&&navigator.serviceWorker.controller||true"); g.wait_for_timeout(2500); g.context.set_offline(True)
    try: g.reload(); g.wait_for_timeout(6000); assert has(g)==0 and g.locator('#chatList a').count()>5,'locked out without internet'
    except Exception as e:
        if 'ERR_INTERNET' not in str(e): raise
    g.context.close()
    for k in ("dutybuddy.theme","dutybuddy.rests","dutybuddy.cloud"):
        g=phone(NO+"if(!localStorage.length)localStorage.setItem('%s','[]');"%k); g.wait_for_timeout(2500); assert has(g)==0,(k,'a phone that was used before sees the first start'); g.context.close()
    g=phone(NO,url='?view=abc'); g.wait_for_timeout(2500); sv=has(g); assert sv==0 or g.locator('#gateScr').count()==1; g.context.close()
    # 2 a new phone: film, welcome, then the app as it opens now. No claims about codes or approvals.
    for sz in ((360,640),(320,568),(393,852),(884,1100)):
        g=phone(NO,sz); g.wait_for_selector('#fsScr',timeout=9000); g.wait_for_timeout(700); t=g.inner_text('#fsScr'); assert 'Welcome to Duty Buddy' in t and 'Terms' not in t and 'Preview' not in t
        assert not any(x in t for x in BAD[:2]+BAD[4:]),t; assert g.evaluate("()=>{const q=document.querySelector('#fsScr .fsgo').getBoundingClientRect();return q.bottom<=innerHeight&&q.height>=48&&document.documentElement.scrollWidth<=innerWidth}"),sz
        if sz[0]!=393: g.context.close()
        else: K=g
    g=K; g.click('#fsScr .fsp a'); g.wait_for_timeout(900); assert 'rivacy' in g.frame_locator('#fsScr iframe').locator('body').inner_text(); g.click('#fsScr .fsx'); g.wait_for_timeout(200)
    g.wait_for_function("()=>!document.getElementById('dbSplash')",timeout=9000)
    g.click('#fsScr .fsgo'); g.wait_for_timeout(900); assert has(g)==0 and g.locator('#gateScr').is_visible() and 'Sign in' in g.inner_text('#gateScr')
    g.reload(); g.wait_for_timeout(3000); assert has(g)==0 and g.locator('#gateScr').is_visible(); g.context.close()
    # 3 the preview: from Settings, says Preview on every step, saves nothing, sends nothing
    g=phone("localStorage.setItem('dutybuddy.tour','1');",rm='reduce'); g.wait_for_timeout(3500); g.click('#tabBar button[data-t="set"]'); g.wait_for_timeout(500); s0=g.evaluate(ST); r0=len(g.reqs)
    g.locator('#setPg button',has_text='Show first start').click(position={'x':340,'y':22}); g.wait_for_timeout(500); H=lambda:g.inner_text('#fsScr h1'); N=lambda x:(g.locator('#fsScr button',has_text=x).last.click(),g.wait_for_timeout(500))
    def pv(x): assert H()==x,(H(),x); assert 'Preview' in g.inner_text('#fsScr .fspv'); assert g.evaluate("()=>document.getElementById('app').inert===true")
    if g.locator('#fsScr .fsskip').count(): g.click('#fsScr .fsskip'); g.wait_for_timeout(500)
    pv('Welcome to Duty Buddy'); N('Agree and continue'); pv('How do you start?'); N('I was invited'); pv('Your company email')
    i=g.locator('#fsScr input'); i.fill('maya@gmail.com'); N('Continue'); assert 'private email' in g.inner_text('#fsScr') and 'Where do we send' not in g.inner_text('#fsScr')
    i.fill('maya@example.ae'); N('Continue'); assert 'Where do we send the code?' in g.inner_text('#fsScr'); N('Private email'); pv('Fill the glasses')
    key=lambda s:[g.locator('#fsScr .fsk button',has_text=c).first.click() for c in s]
    key('000000'); g.wait_for_timeout(1500); pv('That code is not right'); key('407115'); g.wait_for_timeout(1700); pv('We found your team'); N('Join the team'); pv('Your profile'); N('Looks good'); pv('Know it at once')
    N('Allow notifications'); pv('One last yes'); assert g.locator('#fsScr .fsgo').is_disabled(); g.wait_for_timeout(5400); pv('You are in, Maya'); N('Open Duty Buddy'); g.wait_for_timeout(700); assert has(g)==0 and g.evaluate("()=>!document.getElementById('app').inert")
    assert g.evaluate(ST)==s0,'the preview saved something'; assert all('opening.mp4' in u or 'icon-' in u or u.startswith(('data:','blob:')) for u in g.reqs[r0:]),g.reqs[r0:]
    # owner: restaurant, no waiting; the way back and the close button
    g.evaluate("()=>window.__T.fsStart(true,'who')"); g.wait_for_timeout(300); N('I open a restaurant'); g.locator('#fsScr input').fill('a@example.ae'); N('Continue'); N('Text message'); g.keyboard.type('123456'); g.wait_for_timeout(1700); pv('Your restaurant'); g.locator('#fsScr input').first.fill('Test Place'); assert 'Test Place' in g.inner_text('#fsScr .fssc'); N('Continue'); pv('Your profile'); g.click('#fsScr [aria-label="Back"]'); g.wait_for_timeout(300); pv('Your restaurant'); g.locator('#fsScr input').first.fill('<b>x</b>'); assert g.locator('#fsScr .fssc b').count()==0; N('Continue'); N('Looks good'); N('Not now'); g.wait_for_timeout(700); assert has(g)==0
    g.evaluate("()=>window.__T.fsStart(true,'code')"); g.wait_for_timeout(300); g.click('#fsScr .fspv'); g.wait_for_timeout(600); assert has(g)==0 and g.evaluate(ST)==s0
    # small and large screens: nothing sideways, the button can be reached
    for sz in ((320,568),(360,740),(430,932),(740,360),(884,1100)):
        g.set_viewport_size({'width':sz[0],'height':sz[1]})
        for st in ('welcome','who','mail','code','invite','place','profile','bell','wait'):
            g.evaluate("s=>window.__T.fsStart(true,s)",st); g.wait_for_timeout(120); q=g.evaluate("()=>{const f=document.getElementById('fsScr'),s=f.querySelector('.fssh');s.scrollTop=9999;const l=[...s.querySelectorAll('button')].pop().getBoundingClientRect();return [f.scrollWidth<=innerWidth,s.scrollWidth<=s.clientWidth+1,l.bottom<=innerHeight+1,l.height>=44]}"); assert all(q),(sz,st,q)
    assert not errs,errs; b.close(); print('first-start OK')

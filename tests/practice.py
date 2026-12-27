# T2: the test address (…/test/) runs the same app with invented data, its own storage and no cloud. It never reads or changes the real data beside it.
# The site is put together by the same script that GitHub uses.
from playwright.sync_api import sync_playwright
import subprocess,tempfile,threading,http.server,functools,socketserver,os,json
D=tempfile.mkdtemp(); subprocess.run(['sh','.github/site.sh','.','.',D+'/Duty-Buddy'],check=True)
assert os.path.exists(D+'/Duty-Buddy/test/house.json') and not os.path.exists(D+'/Duty-Buddy/house.json') and not os.path.exists(D+'/Duty-Buddy/tests')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class S(socketserver.ThreadingMixIn,http.server.HTTPServer): daemon_threads=True
sv=S(('127.0.0.1',0),functools.partial(H,directory=D)); threading.Thread(target=sv.serve_forever,daemon=True).start(); U='http://127.0.0.1:%d/Duty-Buddy/'%sv.server_port
ALL="(async()=>{var o={}; for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i); o[k]=localStorage.getItem(k);} return o})()"
RAW="(()=>{var st=Object.getOwnPropertyDescriptor(Window.prototype,'localStorage'); return 1})()"
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]; cloud=[]; c=b.new_context(viewport={'width':393,'height':852}); c.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    c.route('**/*.supabase.co/**',lambda r:(cloud.append(r.request.url),r.abort()))
    c.route('**/fonts.*/**',lambda r:r.abort()); g=c.new_page(); g.on('pageerror',lambda e:errs.append(str(e)))
    # the real app beside it, with data and a cloud account
    REAL=json.dumps({'v':2,'chats':{'sofia':{'rev':5,'inv':[{'id':'real1','code':'200110523','name':'Real wine','qty':3,'open':0,'type':'Red','size':750,'menu':True,'price':'','gprice':''}],'undo':[],'msgs':[{'from':'bot','text':'real','ts':1}],'base':{'date':'x'},'log':[],'kb':[],'alias':{},'ml':{},'pool':[],'notes':[],'feedback':[],'unread':0,'pour':0,'low':0}}})
    g.goto(U+'privacy.html'); g.evaluate("r=>{localStorage.setItem('dutybuddy.v2',r); localStorage.setItem('dutybuddy.tour','1'); localStorage.setItem('dutybuddy.apikey','realkey'); localStorage.setItem('dutybuddy.cloud',JSON.stringify({a:'t',r:'r',e:Date.now()+9e9,u:'u1',em:'a@b.c'}));}",REAL)
    before=g.evaluate(ALL); dbs=g.evaluate("indexedDB.databases().then(l=>l.map(d=>d.name).sort())"); cloud.clear()
    g.goto(U+'test/'); g.wait_for_timeout(5500)
    assert g.evaluate("window.__PRACT")==1 and g.locator('#gateScr').count()==0; S0=g.evaluate("__T.getS().chats.sofia.inv.map(i=>i.name)"); assert len(S0)>200 and 'Real wine' not in S0
    assert g.evaluate("localStorage.getItem('dutybuddy.apikey')") is None and g.evaluate("localStorage.getItem('dutybuddy.cloud')") is None
    assert g.locator('#prBand').is_visible() and 'invented' in g.locator('#prBand').inner_text(); y=g.locator('#prBand').bounding_box(); lg=g.locator('#restBtn').bounding_box(); assert lg['y']>=y['y']+y['height']-1,(lg,y)
    # work in practice: change a number, save, open again
    g.evaluate("()=>{var c=__T.getS().chats.sofia; c.inv[0].qty=77; __T.save();}"); g.wait_for_timeout(900); g.reload(); g.wait_for_timeout(4500); assert g.evaluate("__T.getS().chats.sofia.inv[0].qty")==77
    bad=g.evaluate("__T.cloudSignIn('a@b.c','password1').then(()=>'in',e=>e.message)"); assert 'no cloud' in bad; assert not cloud,cloud[:3]
    # the real data is byte for byte the same, only names with "practice|" came
    g.goto(U+'privacy.html'); after=g.evaluate(ALL); assert {k:v for k,v in after.items() if not k.startswith('practice|')}==before; assert any(k=='practice|dutybuddy.v2' for k in after)
    d2=g.evaluate("indexedDB.databases().then(l=>l.map(d=>d.name).sort())"); assert [x for x in d2 if not x.startswith('practice|')]==dbs,(dbs,d2)
    # start again clears practice only
    g.goto(U+'test/'); g.wait_for_timeout(4000); g.locator('#prBand').click(); g.get_by_role('button',name='Start again from the beginning').click(); g.locator('.c3').get_by_role('button',name='Start again',exact=True).click(); g.wait_for_timeout(5500)
    assert g.evaluate("__T.getS().chats.sofia.inv[0].qty")!=77
    # leave: the real app, with its own data; and its worker keeps both caches apart
    g.locator('#prBand').click(); g.get_by_role('button',name='Leave practice').click(); g.wait_for_timeout(5000); assert g.url.rstrip('/')==U.rstrip('/'); assert g.evaluate("__T.getS().chats.sofia.inv.some(i=>i.name==='Real wine'&&i.qty===3)") and g.locator('#prBand').count()==0
    ck=g.evaluate("caches.keys()"); assert any(k.startswith('practice-') for k in ck) and any(k.startswith('dutybuddy-sidekick') for k in ck),ck
    # Settings > Practice goes there
    g.evaluate("__T.openSettings()"); g.wait_for_timeout(500); r=g.locator('#setPg button',has_text='Practice'); r.scroll_into_view_if_needed(); r.click(position={'x':20,'y':20}); g.wait_for_timeout(4000); assert g.url==U+'test/'
    # a phone that does not allow own storage: the page stops
    c2=b.new_context(); c2.add_init_script("var od=Object.defineProperty; Object.defineProperty=function(o,k,d){if(o===window&&k==='localStorage')throw new Error('no'); return od(o,k,d);}"); c2.route('**/fonts.*/**',lambda r:r.abort()); h=c2.new_page(); h.goto(U+'test/',wait_until='commit'); h.wait_for_timeout(2500); assert 'cannot run' in h.locator('body').inner_text() and h.evaluate("localStorage.length")==0
    assert not errs,errs; b.close()
w=open('.github/workflows/test-address.yml').read(); assert 'ref: try' in w and '--status success' in w and 'site.sh live next site' in w
print('PASS practice')

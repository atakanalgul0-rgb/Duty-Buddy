# Run: python3 -m http.server 8768 in repo root, then python3 tests/survive-reload.py
# Rule 53: what the app remembers must survive closing it: waiting orders, "already sent today" marks, pins, open cards.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':412,'height':880}); errs=[]
    ctx.add_init_script("""window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}
      (function(){var D=Date,off=(function(){var n=new D(),t=new D(n);t.setHours(18,30,0,0);return t-n;})(); function F(){var a=[].slice.call(arguments); return a.length?new (Function.prototype.bind.apply(D,[null].concat(a)))():new D(D.now()+off);} F.prototype=D.prototype; F.now=function(){return D.now()+off;}; F.parse=D.parse; F.UTC=D.UTC; window.Date=F;})();""")   # always 18:30
    pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.route("**/fonts.*/**",lambda r:r.abort())
    def boot(): pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(7500)
    boot()
    N="()=>['sofia','james','marco'].map(i=>window.__T.getS().chats[i].msgs.filter(m=>/^(16|12):00/.test(m.text||'')).length)"
    n0=pg.evaluate(N); assert n0[0]>=1,n0
    pg.evaluate("()=>{const c=window.__T.getS().chats.sofia; c.orders=[{id:'o1',ts:Date.now(),lines:[{wid:c.inv[0].id,name:c.inv[0].name,qty:6,got:0}]}]; c.pin=5; c.parSeen={x:1}; c.lstSeen={y:'1'}; const C=window.__T.getS().chats; C.marco.temp={L:[{id:'p',n:'Fish fridge',c:'F-02',lo:'',hi:'2'}],D:{'2026-01-01':{L:null,v:{p:{m:{v:'3',by:'Ana',at:1}}},n:{}}}}; C.victor.dsold={'2026-01-01':{d1:{q:4,p:50,n:'Soup',s:'Hot'}}}; C.james.chkDay={'2026-01-01':{open:{'Ice filled':{by:'Ben',at:1}},close:{},next:{},note:''}}; C.zara.events.push({id:'e',title:'T',date:'2026-01-01',food:[],drinks:[],notes:[],check:{0:{by:'Ana',at:1}},people:[{id:'a',n:'Host',r:'Host',pic:{d:'data:image/jpeg;base64,AA==',w:4,h:3}}],things:[]}); window.__T.save();}"); pg.wait_for_timeout(1500)
    for i in range(2): boot()
    r=pg.evaluate("()=>{const c=window.__T.getS().chats.sofia,m=c.msgs.filter(m=>/^16:00/.test(m.text||'')).pop();return {o:(c.orders||[]).length,pin:c.pin,l85:!!(m&&(m.l85||/Nothing/.test(m.text))),ls:!!(c.lstSeen&&c.lstSeen.y)}}"); n1=pg.evaluate(N)
    q=pg.evaluate("()=>{const C=window.__T.getS().chats,e=C.zara.events.filter(x=>x.id==='e')[0];return [C.marco.temp.D['2026-01-01'].v.p.m.by,C.victor.dsold['2026-01-01'].d1.q,C.james.chkDay['2026-01-01'].open['Ice filled'].by,e.people[0].pic.w,e.check[0].by]}"); assert q==['Ana',4,'Ben',4,'Ana'],q
    print(n0,n1,r)
    assert n1==n0,('daily message sent again after reopening',n0,n1); assert r=={'o':1,'pin':5,'l85':True,'ls':True},r
    assert not errs,errs; print('OK survive-reload'); b.close()

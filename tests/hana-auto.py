# Hana's automatic messages: over time, special booking reminder, hourly status. Never change stock or bookings' status.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':420,'height':860}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    # always 19:40: between 04:30 and 05:00 the booking of the test would fall on the next service day
    pg.add_init_script("""(function(){var D=Date,off=(function(){var n=new D(),t=new D(n);t.setHours(19,40,0,0);return t-n;})(); function F(){var a=[].slice.call(arguments); return a.length?new (Function.prototype.bind.apply(D,[null].concat(a)))():new D(D.now()+off);} F.prototype=D.prototype; F.now=function(){return D.now()+off;}; F.parse=D.parse; F.UTC=D.UTC; window.Date=F;})();""")
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    r=pg.evaluate("""()=>{const T=window.__T,c=T.getS().chats.hana,R=c.rsv||(c.rsv={});const d=new Date(),n=d.getHours()*60+d.getMinutes();const h=m=>{m=((m%1440)+1440)%1440;return String(Math.floor(m/60)).padStart(2,'0')+':'+String(m%60).padStart(2,'0')};
      R.tables=[{id:'1',name:'1',x:40,y:40,seats:4,sh:'r',zone:''},{id:'2',name:'2',x:160,y:40,seats:4,sh:'r',zone:''}];R.date=undefined;
      R.list=[{id:'a',time:h(n-200),name:'Ann Lee',pax:2,table:'1',status:'seated',seatedAt:n-200},{id:'b',time:h(n+20),name:'Bo Kim',pax:2,table:'2',status:'booked',note:'VIP birthday'}];
      const before=c.msgs.length; T.rsvCheck&&T.rsvCheck(); return before}""")
    print(r)
    msgs=pg.evaluate("()=>window.__T.getS().chats.hana.msgs.map(m=>m.text||'')")
    t='\n'.join(msgs); assert 'Time is up: 1' in t and 'In 30 min: 1' in t, t[-400:]
    # one card, not one message for every booking; it renews itself
    assert pg.evaluate("()=>window.__T.getS().chats.hana.msgs.filter(m=>m.hn).length")==1
    pg.evaluate("""()=>{const T=window.__T,c=T.getS().chats.hana,R=c.rsv; R.list.push({id:'z',time:'23:00',name:'Zed',pax:2,table:'1',status:'booked'}); R.list[0].status='left'; T.rsSeat(c,R.list[R.list.length-1],'2')}""")
    t='\n'.join(pg.evaluate("()=>window.__T.getS().chats.hana.msgs.map(m=>m.text||'')"))
    assert 'booked table 1 but sat at table 2' in t, t[-300:]
    print('hana auto OK'); b.close()

# Reservation calendar (Hana): read only, colours by busiest moment.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':400,'height':860}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("""(function(){var D=Date,off=(function(){var n=new D(),t=new D(n);t.setHours(18,30,0,0);return t-n;})(); function F(){var a=[].slice.call(arguments); return a.length?new (Function.prototype.bind.apply(D,[null].concat(a)))():new D(D.now()+off);} F.prototype=D.prototype; F.now=function(){return D.now()+off;}; F.parse=D.parse; F.UTC=D.UTC; window.Date=F;})();""")   # always 18:30, the test also runs at night
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    pg.evaluate("""()=>{const c=window.__T.getS().chats.hana;const R=c.rsv||(c.rsv={});R.tables=[{id:'1',name:'1',x:10,y:10,seats:4,sh:'r',zone:''},{id:'2',name:'2',x:100,y:10,seats:4,sh:'r',zone:''}];
      const d=new Date(),k=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');R.date=k;R.list=[{id:'a',time:'20:00',name:'Ann',pax:4,table:'1',status:'booked'},{id:'b',time:'20:00',name:'Bo',pax:4,table:'2',status:'booked'}];R.res=[];location.hash='hana-rescal'}"""); pg.wait_for_timeout(500)
    t=pg.inner_text('#modPg'); assert 'Number = bookings' in t and '100% of seats' in t and 'Ann' in t, t[-300:]
    col=pg.evaluate("()=>[...document.querySelectorAll('#modPg button div')].filter(d=>d.style.minWidth&&d.innerText==='2').map(d=>d.style.background)[0]"); assert '214' in col, col
    assert not errs, errs; print('calendar OK'); b.close()

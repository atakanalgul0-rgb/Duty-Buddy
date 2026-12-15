# In-table time ring (yellow/orange/red), time chips with density colours, no % bar. Plan stays finger-zoomable.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':420,'height':860}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    pg.evaluate("""()=>{const T=window.__T;const R=T.getS().chats.hana.rsv||(T.getS().chats.hana.rsv={});
      R.tables=[{id:'1',name:'1',x:40,y:40,seats:4,sh:'r',zone:'',k:1.4},{id:'2',name:'2',x:160,y:40,seats:4,sh:'r',zone:'',k:1.4},{id:'3',name:'3',x:280,y:40,seats:2,sh:'r',zone:'',k:1.4}];
      const n=(()=>{const d=new Date();return d.getHours()*60+d.getMinutes()})();
      R.list=[{id:'a',time:'12:00',name:'Ann Lee',pax:2,table:'1',status:'seated',seatedAt:n-30},{id:'b',time:'12:00',name:'Bo Kim',pax:2,table:'2',status:'seated',seatedAt:n-200},{id:'c',time:'20:00',name:'Cy Fox',pax:4,table:'3',status:'booked'}];
      R.date=undefined; T.seatFull('hana')}""")
    pg.wait_for_timeout(600)
    paths=pg.evaluate("()=>[...document.querySelectorAll('#seatFull svg g[data-tid]')].map(g=>[...g.querySelectorAll('path,circle')].map(x=>x.style.stroke).filter(s=>/242|240|224/.test(s)).length)")
    assert paths[0]>0 and paths[1]>0, paths
    t=pg.inner_text('#seatFull'); assert 'Ring' in t and '20:00' in t and 'Now' in t, t[:200]
    assert '%' not in pg.evaluate("()=>[...document.querySelectorAll('#seatFull button')].filter(b=>/^\\d\\d:00$/.test(b.innerText.trim())).map(b=>b.innerText).join(' ')")
    pg.evaluate("()=>[...document.querySelectorAll('#seatFull button')].filter(b=>b.innerText.trim()==='20:00')[0].click()"); pg.wait_for_timeout(400)
    pg.screenshot(path='/tmp/ring20.png'); pg.evaluate("()=>[...document.querySelectorAll('#seatFull button')].filter(b=>b.innerText.trim()==='Now')[0].click()"); pg.wait_for_timeout(300); pg.screenshot(path='/tmp/ringnow.png')
    assert not errs, errs
    print('seat ring OK'); b.close()

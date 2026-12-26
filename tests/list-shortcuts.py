# Run: python3 -m http.server 8768 in repo root, then python3 tests/list-shortcuts.py
# Rule 50: Reservations (today only) and Sales (today + yesterday, totals and %) chips. Read only.
import sys
from playwright.sync_api import sync_playwright
SHOT=sys.argv[1] if len(sys.argv)>1 else None
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    ctx=b.new_context(viewport={'width':360,'height':780},device_scale_factor=2)
    ctx.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}")
    pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(7000)
    exp=pg.evaluate("""(function(){var S=window.__T.getS(), f=function(x){return x.getFullYear()+'-'+String(x.getMonth()+1).padStart(2,'0')+'-'+String(x.getDate()).padStart(2,'0');};
      var n=new Date(Date.now()-4*36e5), t=f(n), y=f(new Date(n.getFullYear(),n.getMonth(),n.getDate()-1)), c=S.chats.sofia, it=c.inv.filter(function(i){return i.price&&i.gprice;})[0];
      Object.keys(S.chats).forEach(function(k){S.chats[k].log=[];});
      c.log.push({id:'q1',date:t,kind:'out',lines:[{code:it.code,name:it.name,qty:2},{code:it.code,name:it.name,qty:3,gl:1}]},{id:'q2',date:y,kind:'out',lines:[{code:it.code,name:it.name,qty:4}]});
      S.chats.victor.sales=[{date:t,food:3000,bev:0}];
      var u=new Date().toISOString().slice(0,10), R=S.chats.hana.rsv; R.date=u; R.list=[{id:'a',name:'Late Guest',pax:2,time:'21:30',status:'booked'},{id:'b',name:'Early Guest',pax:4,time:'19:00',status:'seated',seatedAt:1140},{id:'c',name:'Gone Guest',pax:3,time:'20:00',status:'cancelled'}]; R.res=[{id:'d',name:'Other Day',pax:5,time:'20:00',date:'2031-01-01',status:'booked'}];
      var pn=function(v){return parseFloat(String(v).replace(/[^\\d.]/g,''))||0;}; window.__Q=JSON.stringify([c.inv.map(function(i){return [i.qty,i.open];}),R]);
      return {t:3000+2*pn(it.price)+3*pn(it.gprice),y:4*pn(it.price)};})()""")
    chips=pg.evaluate("[].map.call(document.querySelectorAll('#lChips button'),function(b){return b.innerText;})")
    assert chips==['All','Unread','Reservations','Sales'],chips
    assert pg.evaluate("(function(){var c=document.getElementById('lChips');return c.scrollWidth<=c.clientWidth;})()"),'chips do not fit 360 px'
    assert pg.evaluate("(function(){var c=document.getElementById('lChips');c.style.fontFamily='Verdana,DejaVu Sans,sans-serif';var o=c.scrollWidth<=c.clientWidth;c.style.fontFamily='';return o;})()"),'chips do not fit 360 px with a wide font'
    pg.click('#lChips [data-f=res]'); pg.wait_for_timeout(500); t=pg.inner_text('#lPanel')
    assert '2 bookings' in t and '6 guests' in t and t.index('Early Guest')<t.index('Late Guest'),t
    assert 'Gone Guest' not in t and 'Other Day' not in t,t
    assert pg.evaluate("document.getElementById('chatList').children.length")==0
    if SHOT: pg.screenshot(path=SHOT+'res.png')
    # the list itself changes nothing (opening Hana's page afterwards plans tables, as always)
    assert pg.evaluate("window.__Q===JSON.stringify([window.__T.getS().chats.sofia.inv.map(function(i){return [i.qty,i.open];}),window.__T.getS().chats.hana.rsv])"),'stock or bookings changed'
    pg.click('.lprow'); pg.wait_for_timeout(500); assert 'hana-bookings' in pg.url
    pg.evaluate("location.hash=''"); pg.wait_for_timeout(700)
    pg.click('#lChips [data-f=sales]'); pg.wait_for_timeout(500); t=pg.inner_text('#lPanel'); m=lambda n:'AED {:,.0f}'.format(n)
    assert m(exp['t']) in t and m(exp['y']) in t,(exp,t)
    assert ('%.1f%% vs yesterday'%abs((exp['t']-exp['y'])/exp['y']*100)) in t,t
    assert 'Food' in t and 'Bottle' in t and pg.locator('.lpsale').count()==2
    if SHOT: pg.screenshot(path=SHOT+'sales.png')
    pg.fill('#lSearch','sofia'); pg.wait_for_timeout(300); assert pg.evaluate("document.getElementById('lPanel').hidden&&document.getElementById('chatList').children.length>0")
    pg.click('#lsX'); pg.wait_for_timeout(300)
    pg.click('.lpsale >> nth=1'); pg.wait_for_timeout(700); assert m(exp['y']) in pg.inner_text('#reportsPg')
    pg.evaluate("location.hash='#sofia'"); pg.wait_for_timeout(400); pg.evaluate("location.hash=''"); pg.wait_for_timeout(500)
    if SHOT:
        pg.evaluate("document.documentElement.setAttribute('data-theme','dark')"); pg.wait_for_timeout(300); pg.screenshot(path=SHOT+'dark.png')
    pg.click('#lChips [data-f=all]'); pg.wait_for_timeout(300); assert pg.evaluate("document.getElementById('chatList').children.length")>5
    assert pg.evaluate("JSON.stringify(JSON.parse(window.__Q)[0])===JSON.stringify(window.__T.getS().chats.sofia.inv.map(function(i){return [i.qty,i.open];}))"),'stock changed'
    assert not errs,errs; b.close(); print('OK list-shortcuts')

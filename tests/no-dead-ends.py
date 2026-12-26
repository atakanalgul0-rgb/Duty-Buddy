# Run: python3 -m http.server 8768 in repo root, then python3 tests/no-dead-ends.py
# RULE 57: nothing is written to a place nobody can open, and nothing the person saves is lost when the app closes.
from playwright.sync_api import sync_playwright
import datetime
with sync_playwright() as p:
    b=p.chromium.launch(); cx=b.new_context(viewport={'width':400,'height':860},permissions=['clipboard-read','clipboard-write']); pg=cx.new_page()
    pg.route("**/*",lambda r:r.continue_() if 'localhost' in r.request.url else r.abort())
    D=datetime.datetime.now().replace(hour=18,minute=30,second=0); ms=int(D.timestamp()*1000)
    pg.add_init_script("(()=>{const o=Date,s=o.now(),b=%d;const N=()=>b+(o.now()-s);class F extends o{constructor(...a){a.length?super(...a):super(N())}static now(){return N()}};window.Date=F;})();window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}"%ms)
    er=[]; pg.on('pageerror',lambda e:er.append(str(e)))
    def boot(): pg.goto('http://localhost:8768/index.html'); pg.wait_for_function("window.__T"); pg.wait_for_timeout(6200)
    def go(h): pg.evaluate("h=>{location.hash=h}",h); pg.wait_for_timeout(600)
    def tap(t,n=0): pg.locator('button:visible',has_text=t).nth(n).click(); pg.wait_for_timeout(500)
    def closeov(): pg.evaluate("()=>{[...document.body.children].forEach(n=>{if(n.id!=='app'&&n.id!=='pfab'&&n.id!=='toast'&&getComputedStyle(n).position==='fixed')n.remove()})"+"}"); pg.wait_for_timeout(150)
    toast=lambda: pg.inner_text('#toast')
    boot()
    iso=pg.evaluate("new Date().toISOString().slice(0,10)")
    pg.evaluate("""iso=>{const S=__T.getS(),h=S.chats.hana;h.rsv={tables:[],list:[{id:'b1',time:'20:00',name:'Al Kaabi',pax:4,note:'nut allergy',table:'',status:'booked'}],date:iso,buf:15};
      const s=S.chats.sofia;s.inv.forEach(i=>{delete i.pmax});s.inv[0].qty=2;s.inv[0].pmax=6;s.inv[1].qty=1;s.inv[1].pmax=3;s.inv[1].code='200999991';__T.save();}""",iso)
    # 1. telling the kitchen really reaches the kitchen
    go('lina-livefloor'); tap('Tell the kitchen')
    m=pg.evaluate("__T.getS().chats.marco.msgs.slice(-1)[0].text"); assert 'ALLERGY' in m and 'Al Kaabi' in m and '20:00' in m, m
    # 2. the shift tools have a home at Chloe
    go('chloe-info'); assert '1 new' in pg.inner_text('#info'),'something new must not hide under More tools'
    if 'More tools' in pg.inner_text('#info'): pg.click('.moreb'); pg.wait_for_timeout(300)
    t=pg.inner_text('#info')
    for x in ('Shift notes','Specials tonight','Pre-shift story','Daily quiz','My progress','Close shift'): assert x in t, x
    assert '1 new' in t
    tap('Shift notes'); assert 'Al Kaabi' in pg.inner_text('body'); pg.locator('textarea:visible').last.fill('Table 4 lamp is broken'); tap('Leave note'); closeov()
    tap('Specials tonight'); pg.locator('input[type=search]:visible').last.fill('Black cod'); tap('Add special'); closeov()
    tap('Pre-shift story'); assert 'covers' in pg.inner_text('body'); closeov()
    tap('Daily quiz'); assert 'QUESTION 1' in pg.inner_text('body').upper(); closeov()
    tap('My progress'); assert 'streak' in pg.inner_text('body').lower(); closeov()
    tap('Close shift'); tap('All checked'); tap('Reviewed'); tap('Finish'); closeov()
    # 3. an order sent to Omar
    stock="__T.getS().chats.sofia.inv.slice(0,2).map(i=>i.qty)"
    go('sofia-smartorder'); tap('Send to Omar'); assert pg.evaluate(stock)==[2,1], 'an order never changes stock'
    pg.wait_for_timeout(600); go('sofia-smartorder'); assert 'Send to Omar' not in pg.inner_text('#modPg') or pg.evaluate("__T.getS().chats.sofia.orders.length")==1
    pg.wait_for_timeout(800); boot()
    # 4. everything is still there after closing the app
    go('omar-orders'); assert '2 wines' in pg.inner_text('#modPg'), 'the order is lost after closing'
    go('chloe-info')
    if 'More tools' in pg.inner_text('#info'): pg.click('.moreb'); pg.wait_for_timeout(300)
    t=pg.inner_text('#info'); assert '1 tonight' in t and 'Closed today' in t, t
    tap('Shift notes'); assert 'Table 4 lamp' in pg.inner_text('body'), 'the note is lost'; closeov()
    # 5. one wine was already typed as received: it is not added twice
    go('sofia'); nm=pg.evaluate("(i=>i.code||i.name)(__T.getS().chats.sofia.inv[1])"); pg.fill('#text','Received 2 '+nm); pg.click('.send'); pg.wait_for_timeout(4000)
    pg.evaluate("()=>{const b=[...document.querySelectorAll('#msgs button')].filter(b=>/Add to stock$/.test(b.textContent.trim()));if(b.length)b[b.length-1].click()}"); pg.wait_for_timeout(600)
    assert pg.evaluate(stock)==[2,3], (pg.evaluate(stock),nm,pg.inner_text('#msgs')[-500:])
    go('omar-orders'); n0=pg.evaluate("__T.getS().chats.sofia.log.length")
    for i in range(3): tap('Mark as')
    tap('Receive into stock'); assert pg.evaluate(stock)==[6,3], ('received twice or not at all',pg.evaluate(stock))
    assert pg.evaluate("__T.getS().chats.sofia.log.length")==n0+1, 'the delivery is not in the change log'
    assert 'Receive into stock' not in [x.strip() for x in pg.locator('#modPg button').all_inner_texts()]
    # 6. cancel gives the wines back to Smart order, stock stays
    pg.evaluate("()=>{const s=__T.getS().chats.sofia;s.inv[0].qty=2;__T.save()}"); go('sofia-smartorder'); tap('Send to Omar'); go('omar-orders'); tap('Cancel this order'); tap('Cancel order')
    assert pg.evaluate("__T.getS().chats.omar.sOrd.length")==1 and pg.evaluate("__T.getS().chats.sofia.orders.length")==1 and pg.evaluate(stock)==[2,3]
    # 7. smart paste books other days for real
    go('lina-paste'); pg.locator('#modPg textarea').fill('Hi, table for 4 tomorrow at 8pm under Rossi please'); pg.wait_for_timeout(700); tap('Confirm booking')
    r=pg.evaluate("__T.getS().chats.hana.rsv.res.filter(r=>r.name==='Rossi')"); tm=(datetime.date.fromisoformat(iso)+datetime.timedelta(days=1)).isoformat()
    assert len(r)==1 and r[0]['date']==tm and r[0]['time']=='20:00', r
    # 8. buttons that did nothing
    go('team'); pg.click('#whoBtn'); pg.wait_for_timeout(500); assert 'SWITCH MANAGER' in pg.inner_text('body'); closeov()
    pg.evaluate("navigator.clipboard.writeText('')"); go('lina-paste'); tap('Paste from clipboard'); assert 'Nothing is copied' in toast(), toast()
    go('omar-transfers-outlets'); pg.locator('#modPg button',has_text='Add').last.click(); pg.wait_for_timeout(200); assert 'outlet name' in toast(), toast()
    go(''); pg.click('#tabBar [data-t=set]'); pg.wait_for_timeout(600); t=pg.inner_text('#setPg'); assert 'Language' not in t and 'Take the tour' in t
    tap('Take the tour'); pg.wait_for_timeout(700); assert '1 / 3' in pg.inner_text('body')
    pg.evaluate("()=>{[...document.body.children].forEach(n=>{if(!['app','pfab','toast','setPg'].includes(n.id)&&getComputedStyle(n).position==='fixed')n.remove()});const s=document.getElementById('setPg');if(s)s.hidden=true}")
    go('team'); assert not pg.is_visible('#srchBtn'); go('sofia'); assert pg.is_visible('#srchBtn')
    # 9. Edit layout on the page of a cabinet pair opens and closes, for both cabinets
    go('sofia-cellar'); go('sofia-cellar-p1')
    for k in (0,1):
        pg.locator('#modPg button',has_text='Edit layout').nth(k).click(); pg.wait_for_timeout(300); assert pg.locator('#modPg button',has_text='Done').count()==1, ('edit layout',k)
        pg.locator('#modPg button',has_text='Done').click(); pg.wait_for_timeout(300)
    assert not er, er
    print('no dead ends OK')

# Run with the repo's index.html served on :8768.
# RULE: the search of the chat list finds pages, tonight's VIP and allergy bookings and typed commands, says when it finds nothing, and shows the
# pages opened last. Typed text in a sheet is never lost by a tap beside it or Escape.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); cx=b.new_context(viewport={'width':393,'height':852}); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}"); pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(3000)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    R=lambda:pg.locator('#gsRes').inner_text()
    def find(q): pg.fill('#lSearch',q); pg.wait_for_timeout(250); return R()
    for q,w in [('par','Par level'),('wastage','Wastage'),('transfer','Transfers'),('rota','Rota'),('allergy','Reservations'),('corked','Wastage'),('dark','Dark mode'),('backup','Backup'),('shelf','Wine cellar'),('month end','Counting'),('birthday','Guest moments')]:
        t=find(q); assert 'PAGES' in t and w in t,(q,t)
    # every page of the list really opens and is not thrown back
    L=pg.evaluate("()=>__T.pgList().filter(x=>x.h).map(x=>x.h)"); assert len(L)>40,len(L)
    for h in L:
        pg.evaluate("h=>{location.hash=h}",h); pg.wait_for_timeout(120); g=pg.evaluate("location.hash"); assert g=='#'+h or (h.endswith('-reports') and g.startswith('#'+h.split('-')[0]+'-') and not g.endswith('-info')),(h,pg.evaluate("location.hash"))
    pg.evaluate("location.hash=''"); pg.wait_for_timeout(500)
    assert 'Nothing found for' in find('zzqqxx') and 'Nothing found' not in find('sofia') and 'Dom P' in find('dom perignon')
    # tonight's VIP and allergy
    pg.evaluate("""()=>{const d=new Date(Date.now()-4*36e5),i=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); const h=__T.getS().chats.hana; h.rsv=h.rsv||{list:[]}; h.rsv.list=h.rsv.list||[]; h.rsv.list.push({id:'v1',name:'Mr Karim',pax:4,date:i,time:'20:30',status:'booked',note:'VIP, nut allergy'},{id:'v2',name:'Old Guest',pax:2,date:'2026-01-02',time:'20:00',status:'booked',note:'VIP'})}""")
    for q in ('vip','allergy'): t=find(q); assert 'Mr Karim' in t and 'Today 20:30' in t and 'Old Guest' not in t,(q,t)
    pg.screenshot(path='/tmp/n1.png')
    # a typed command goes to the manager who has the wine and still needs the confirm
    q0=pg.evaluate("()=>__T.getS().chats.sofia.inv.filter(i=>i.code==='200106847')[0].qty")
    t=find('Dom Perignon Brut 2015 x 1 sold'); assert 'Send to Sofia' in t,t; pg.screenshot(path='/tmp/n1b.png')
    assert 'Send to' not in find('sold') and 'Send to' not in find('dom perignon') and 'Send to' not in find('zzqq x 1 sold')
    find('Dom Perignon Brut 2015 x 1 sold'); pg.locator('#gsRes .gsr').first.click(); pg.wait_for_timeout(3500)
    assert pg.evaluate("location.hash")=='#sofia' and pg.locator('#chatView button:visible',has_text='Confirm sold').count()==1 and pg.evaluate("()=>__T.getS().chats.sofia.inv.filter(i=>i.code==='200106847')[0].qty")==q0
    # opened last
    for h in ('sofia-parlevel','elena-rota','sofia-counting-cs1'): pg.evaluate("h=>{location.hash=h}",h); pg.wait_for_timeout(250)
    pg.evaluate("location.hash=''"); pg.wait_for_timeout(500); assert R()=='' ; pg.click('#lSearch'); pg.wait_for_timeout(250); t=R(); assert t.index('Counting')<t.index('Rota')<t.index('Par level') and pg.locator('#gsRes .gsr').count()==5,t; pg.screenshot(path='/tmp/n2.png')
    pg.locator('#gsRes .gsr',has_text='Rota').click(); pg.wait_for_timeout(400); assert pg.evaluate("location.hash")=='#elena-rota'
    # typed text stays
    pg.evaluate("location.hash='sofia-stock'"); pg.wait_for_timeout(700); op=lambda:(pg.click('#pfab'),pg.wait_for_timeout(500),pg.locator('button:has-text("Add new wine to stock")').click(),pg.wait_for_timeout(250)); box=lambda:pg.locator('.mmbox').count()
    op(); pg.mouse.click(200,30); pg.wait_for_timeout(200); assert box()==0,'an empty sheet closes with one tap'
    op(); pg.locator('.mmbox input').first.fill('200777001'); pg.mouse.click(200,30); pg.wait_for_timeout(200); assert box()==1 and pg.locator('.shask').is_visible() and pg.locator('.mmbox input').first.input_value()=='200777001'; pg.screenshot(path='/tmp/n3.png')
    pg.get_by_text('Keep writing').click(); assert box()==1 and pg.locator('.shask').count()==0
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150); assert box()==1 and pg.locator('.shask').is_visible(); pg.locator('.shask button',has_text='Close').click(); pg.wait_for_timeout(200); assert box()==0
    op(); pg.keyboard.press('Escape'); pg.wait_for_timeout(200); assert box()==0,'Escape closes an empty sheet'
    assert not errs,errs
    print('find-everything OK',len(L)); b.close()

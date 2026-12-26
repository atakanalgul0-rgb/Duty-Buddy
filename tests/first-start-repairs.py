# First start and movements, part 1: empty pages speak, the whole report date shows, one look for a chosen button, Other day.
from playwright.sync_api import sync_playwright
EMPTY='omar-orders leo-moments elena-floorcosts james-barcosts elena-floorplan victor-shift lina-livefloor zara-events zara-evmenu omar-transfers leo-guests leo-regulars karim-staff lina-timeline lina-seatplan victor-top sofia-approvals'.split()
ON="""()=>[...document.querySelectorAll('.view:not([hidden]) :is(.btn.on,.vchips .on,.apseg .on,.apchips .on,.plch .on)')].filter(e=>e.offsetWidth).map(e=>[getComputedStyle(e).backgroundColor,getComputedStyle(e).color])"""
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    for scheme,fab in (('light','rgb(11, 107, 92)'),('dark','rgb(31, 122, 102)')):
        c=b.new_context(viewport={'width':360,'height':780},color_scheme=scheme,service_workers='block'); c.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}")
        g=c.new_page(); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(4500)
        def go(h): g.evaluate("h=>{location.hash=h}",h); g.wait_for_timeout(600)
        for h in EMPTY:
            go(h); t=g.evaluate("()=>{const v=document.querySelector('#modPg');return v.innerText.trim()}"); assert len(t)>12,(h,t)
        # the whole date at 360 px, for every period
        go('sofia-reports')
        for tab in ('Daily','Weekly','Monthly','Yearly'):
            g.locator('.view:not([hidden]) button:visible',has_text=tab).first.click(); g.wait_for_timeout(500)
            r=g.evaluate("()=>{const e=document.querySelector('.rsdate b');return [e.textContent,e.scrollWidth<=e.clientWidth+1]}"); assert r[1],(tab,r)
        # a year is drawn by month, not as its first 62 days
        g.evaluate("()=>{const c=__T.getS().chats.sofia,i=c.inv.filter(x=>x.menu)[0],y=new Date().getFullYear();c.log=c.log||[];c.log.push({id:'zz1',kind:'out',ts:Date.now(),date:y+'-01-15',lines:[{id:i.id,code:i.code,name:i.name,qty:3}]})}"); go('sofia'); go('sofia-reports')
        g.locator('.view:not([hidden]) button:visible',has_text='Yearly').first.click(); g.wait_for_timeout(500); assert g.locator('.rbars[data-by=month] .rb').count()==12
        s=g.evaluate("()=>[['2026-12-24','2026-12-24','24 Dec 2026'],['2026-10-01','2026-12-31','1 Oct 2026 \\u2013 31 Dec 2026'],['2026-12-29','2027-01-04','29 Dec 2026 \\u2013 4 Jan 2027'],['2026-12-21','2026-12-27','21 Dec 2026 \\u2013 27 Dec 2026']].map(x=>__T.rsShort({from:x[0],to:x[1],label:x[2]}))")
        assert s==['24 Dec 2026','1 Oct – 31 Dec 2026','29 Dec 26 – 4 Jan 27','21 – 27 Dec 2026'],s
        # one look for the chosen button
        for h in ('sofia-parlevel','victor-revenue','chloe-checklist','sofia-approvals'):
            go(h); L=g.evaluate(ON); assert L and all(x==[fab,'rgb(255, 255, 255)'] for x in L),(scheme,h,L)
        # boxes 12 px from the edge
        for h in ('sofia-parlevel','sofia-smartorder','sofia-approvals','sofia-cellar'):
            go(h); x=g.evaluate("()=>[...document.querySelectorAll('#modPg .sor,#modPg .card,#modPg .apseg,#modPg input[type=search]')].filter(e=>e.offsetWidth&&!e.classList.contains('cempty')&&!e.parentElement.closest('.card')).slice(0,20).map(e=>Math.round(e.getBoundingClientRect().left))"); assert x and set(x)<={12},(h,x)
        c.close()
    # Today, Yesterday, Other day on a sold card
    c=b.new_context(viewport={'width':360,'height':780},service_workers='block'); c.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}")
    g=c.new_page(); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(4500)
    n=g.evaluate("()=>__T.getS().chats.sofia.inv.filter(i=>i.menu&&i.qty>5&&i.code)[0].name"); g.evaluate("()=>{location.hash='sofia'}"); g.wait_for_timeout(700)
    g.fill('#text',n+' x 1 sold'); g.click('.send'); card=g.locator('#msgs .msg',has_text='Confirm sold').last; card.wait_for(timeout=20000)
    if card.locator('.sxl button').count(): card.locator('.sxl button').click(); g.wait_for_timeout(500)
    card=g.locator('#msgs .msg',has_text='Confirm sold').last; assert card.locator('input[type=date]').count()==0; card.locator('button',has_text='Other day').click(); g.wait_for_timeout(500)
    card=g.locator('#msgs .msg',has_text='Confirm sold').last; d=card.locator('input[type=date]'); assert d.count()==1
    day=g.evaluate("()=>{const d=new Date(Date.now()-5*864e5);return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')}"); d.fill(day); d.dispatch_event('change'); g.wait_for_timeout(500)
    assert g.evaluate("()=>__T.getS().chats.sofia.msgs.filter(m=>m.chg&&m.chg.why==='sold').pop().chg.date")==day
    card=g.locator('#msgs .msg',has_text='Confirm sold').last; assert 'on' in card.locator('button',has_text='Other day').get_attribute('class').split(); card.locator('button',has_text='Yesterday').click(); g.wait_for_timeout(500)
    assert g.locator('#msgs .msg',has_text='Confirm sold').last.locator('input[type=date]').count()==0
    assert not errs,errs; b.close(); print('first-start-repairs OK')

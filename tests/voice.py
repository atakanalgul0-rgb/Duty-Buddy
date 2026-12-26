# Voice: one sale = one answer with Undo; Hana speaks with one card; small deletes have Undo, big ones one question; all windows close the same way.
# Run with the repo's index.html served on :8768.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]; c=b.new_context(viewport={'width':393,'height':852},service_workers='block'); c.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}"); c.route('**/fonts.*/**',lambda r:r.abort())
    g=c.new_page(); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(4000)
    def go(h,w=800): g.evaluate("h=>{location.hash=h}",h); g.wait_for_timeout(w)
    def tap(t): assert g.evaluate("t=>{const b=[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()===t&&b.offsetWidth).pop();if(b)b.click();return !!b}",t),t; g.wait_for_timeout(500)
    M="__T.getS().chats.sofia.msgs"
    # 1. one sale, one answer; Undo puts the exact number back
    go('sofia'); it=g.evaluate("()=>{const i=__T.getS().chats.sofia.inv.filter(x=>x.code&&x.qty>=3&&x.menu)[0];return [i.id,i.code,i.qty,i.open||0]}"); Q="id=>{const i=__T.getS().chats.sofia.inv.find(x=>x.id===id);return [i.qty,i.open||0]}"
    def sell(t):
        n=g.evaluate(M+".length"); g.fill('#text',t); g.click('.send'); g.wait_for_timeout(2500); tap('✓ Confirm sold'); g.wait_for_timeout(500); return g.evaluate("n=>"+M+".slice(n).filter(m=>!m.cs).map(m=>m.from+':'+m.text)",n)
    r=sell(it[1]+' x 1 sold'); assert r[1:]==['bot:Sold 1 bottle'],r; assert g.evaluate(Q,it[0])==[it[2]-1,it[3]]
    r=sell(it[1]+' x 2 glasses sold'); assert r[1:]==['bot:Sold 2 glasses'],r
    assert g.locator('.cgu button:visible').count()==1; g.locator('.cgu button:visible').click(); g.wait_for_timeout(400); assert g.evaluate(Q,it[0])==[it[2]-1,it[3]]
    g.locator('.cgu button:visible').click(); g.wait_for_timeout(400); assert g.evaluate(Q,it[0])==[it[2],it[3]]; assert g.locator('.cgu button:visible').count()==0
    # the card before and after Confirm says the same number, also with open glasses
    g.evaluate("id=>{__T.getS().chats.sofia.inv.find(x=>x.id===id).open=1}",it[0]); g.fill('#text',it[1]+' x 1 sold'); g.click('.send'); g.wait_for_timeout(2500); L="()=>[...document.querySelectorAll('#chatView .chg')].pop().innerText.match(/[\\d.]+ → [\\d.]+ left/)[0]"; x=g.evaluate(L); tap('✓ Confirm sold'); assert g.evaluate(L)==x and '.' in x,x; g.locator('.cgu button:visible').click(); g.wait_for_timeout(300); g.evaluate("id=>{__T.getS().chats.sofia.inv.find(x=>x.id===id).open="+str(it[3])+"}",it[0]); g.evaluate('__T.save()')
    # an undone card stays undone after a reload
    g.wait_for_timeout(1500); g.reload(); g.wait_for_timeout(4000); go('sofia'); assert 'Undone. Stock is back as it was.' in g.inner_text('#chatView'); assert g.evaluate(Q,it[0])==[it[2],it[3]]
    # 2. a reminder is deleted at once and Undo brings it back
    go('sofia-todo'); g.locator('#modPg textarea:visible').first.fill('Call the supplier'); tap('Add reminder'); tap('Delete'); assert 'Call the supplier' not in g.inner_text('#modPg') and g.locator('.c3').count()==0
    g.click('.tundo'); g.wait_for_timeout(300); assert 'Call the supplier' in g.inner_text('#modPg')
    # 3. Hana: one card for many bookings, Seated on the card
    g.evaluate("""()=>{const h=__T.getS().chats.hana,d=new Date(),n=(d.getHours()<5?1440:0)+d.getHours()*60+d.getMinutes(),f=m=>{m=m%1440;return String(Math.floor(m/60)).padStart(2,'0')+':'+String(m%60).padStart(2,'0')};
      h.rsv={date:new Date().toISOString().slice(0,10),buf:15,tables:['12','14','20','21','22','23','24','25'].map((x,i)=>({id:'t'+i,name:x,seats:4})),list:['Al','Bo','Cy','Di','Ed','Fay','Gus'].map((x,k)=>({id:'q'+k,name:x,pax:2,note:k==2?'nut allergy':'',time:f(n-5),table:'t'+k,status:'booked'}))};window.__n=h.msgs.length;__T.rsvCheck();__T.rsvCheck()}""")
    assert g.evaluate("()=>__T.getS().chats.hana.msgs.length-window.__n")==1; go('hana'); assert g.locator('.hnr').count()==6 and g.locator('.hna').inner_text()=='nut allergy'
    g.locator('.hnr .btn',has_text='Seated').first.click(); g.wait_for_timeout(500); assert g.evaluate("()=>__T.getS().chats.hana.rsv.list.filter(r=>r.status==='seated').length")==1 and 'Due now: 6' in g.evaluate("()=>__T.getS().chats.hana.msgs.slice(-1)[0].text")
    # 4. windows: ✕ top right, from the bottom; typed text is asked about
    g.locator('.hnt').first.click(); g.wait_for_timeout(500); x=g.locator('.wx').bounding_box(); assert x['x']>320; bx=g.locator('.wbox').bounding_box(); assert abs(bx['y']+bx['height']-852)<3,bx; g.click('.wx'); g.wait_for_timeout(300); assert g.locator('.mmov').count()==0
    go('sofia-stock'); g.click('#pfab'); g.wait_for_timeout(500); tap('Add new wine to stock'); g.locator('.wbox input:visible').first.fill('123'); g.click('.wx'); g.wait_for_timeout(300); assert g.locator('.shask').count()==1
    assert not errs,errs; b.close(); print('voice OK')

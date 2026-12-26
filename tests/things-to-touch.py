# Run with the repo's index.html served on :8768.
# RULE: the sold card is short (big minus and plus, "3 -> 1 left", glass or bottle, day and outlet in one line); a name typed without accents or badly
# is never lost: it is found or offered, never chosen in silence; dates read 25 Dec 2026 and times 20:00 on every phone; bookings are tapped, not typed.
from playwright.sync_api import sync_playwright
import re,datetime
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]; c=b.new_context(viewport={'width':393,'height':852},locale='en-US'); c.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}"); c.route("**/fonts.*/**",lambda r:r.abort()); g=c.new_page(); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(6500)
    g.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    def go(h): g.evaluate("h=>{location.hash=h}",h); g.wait_for_timeout(700)
    M="__T.getS().chats.sofia.msgs"
    def say(t):
        go('sofia'); n=g.evaluate(M+".length"); g.fill('#text',t); g.click('.send')
        for _ in range(40):
            g.wait_for_timeout(250)
            if g.evaluate("n=>{const m="+M+";return m.length>n+1&&m[m.length-1].from==='bot'}",n): break
        g.wait_for_timeout(400); return g.evaluate("()=>{const m="+M+".slice(-1)[0];return JSON.parse(JSON.stringify(m))}")
    Q="n=>__T.getS().chats.sofia.inv.find(i=>i.name===n)"
    g.evaluate("()=>{const f="+Q+";f('Dom Pérignon, Brut 2015').qty=3;f('Dom Pérignon, Brut 2015').open=0;f('Moët & Chandon, Brut Impérial, France').qty=4;f('Moët & Chandon, Brut Impérial, France').open=0}")
    # H1: the card
    say('Dom Perignon Brut 2015 x 2 sold'); cb=g.locator('.chg').last; assert 'Bottle · 3 → 1 left' in cb.inner_text().replace('\n',' '),cb.inner_text(); assert 'CHAMPAGNE DOM PERIGNON' in cb.inner_text()
    x=g.evaluate("[...document.querySelectorAll('.chg:last-of-type .stp button')].slice(-2).map(b=>[b.offsetWidth,b.offsetHeight])"); assert all(w>=44 and h>=44 for w,h in x),x
    cb.locator('button[aria-label="One less"]').click(); assert '3 → 2 left' in cb.inner_text(); cb.locator('.stp input').fill('9'); cb.locator('.stp input').press('Tab'); assert 'Only 3 in stock' in cb.inner_text(); cb.locator('.stp input').fill('1'); cb.locator('.stp input').press('Tab')
    assert 'Today · no outlet chosen' in g.locator('.sxl').last.inner_text(); g.locator('.sxl button').last.click(); g.wait_for_timeout(300); assert 'Which day was this?' in g.locator('#msgs').inner_text()
    g.locator('#msgs button',has_text='Confirm sold').last.click(); g.wait_for_timeout(800); assert g.evaluate("("+Q+")('Dom Pérignon, Brut 2015').qty")==2
    say('sold 2 glasses Moet Chandon Brut Imperial France'); assert 'Glass · 4 → 3.67 left' in g.locator('.chg').last.inner_text().replace('\n',' '),g.locator('.chg').last.inner_text()
    # names: accents, joined words and mistakes
    for t in ('Église x 1 sold','eglise x 1 sold','DOM PÉRİGNON 2015 x 1 sold'): m=say(t); assert m.get('chg') and m['chg']['lines'][0]['id'],(t,m)
    for t in ('Domperion 2015 x 1 sold','domperignon 2015 x 1 sold'): m=say(t); assert m.get('sug') and m['sug'][0]['label']=='Dom Pérignon, Brut 2015' and not m.get('chg'),(t,m)
    g.locator('#msgs button',has_text='Dom Pérignon, Brut 2015').last.click(); g.wait_for_timeout(3500); m=g.evaluate("JSON.parse(JSON.stringify("+M+".slice(-1)[0]))"); assert m['chg']['lines'][0]['name']=='Dom Pérignon, Brut 2015',m
    W="t=>{const r=__T.wsParse(__T.getS().chats.sofia,t)[0];return [r.sid?1:0,(r.opts||[]).map(o=>o.name),r.unit]}"
    r=g.evaluate(W,'Domperion 2015 x 1 broken'); assert r[0]==0 and r[1]==['Dom Pérignon, Brut 2015'],r
    for t in ('cream 1 spoiled','sugar 15 gram spilled','milk 2 litre spoiled'): r=g.evaluate(W,t); assert r[0]==0 and r[1]==[],(t,r)
    L=g.evaluate("""()=>{const c=__T.getS().chats.sofia,F=s=>s.replace(/œ/g,'oe').normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replace(/[°º]/g,'').replace(/[’‘]/g,"'").replace(/[^\\x20-\\x7e]/g,'').replace(/[(),]/g,' ');return c.inv.filter(i=>/[^\\x00-\\x7f]/.test(i.name)).filter(i=>{const r=__T.wsParse(c,F(i.name)+' x 1 broken');const x=r&&r[0];return !(x&&(x.name===i.name||(x.opts||[]).some(o=>o.name===i.name)))}).map(i=>i.name)}"""); assert len(L)<=1,L
    # H3: one way of writing dates and times
    go('zara-events-new'); g.locator('.dtc button',has_text='Tomorrow').click(); g.locator('.dtc button',has_text='20:00').click(); D=g.evaluate("[...document.querySelectorAll('input.dtk')].map(i=>i.dataset.show)"); T=(datetime.date.today()+datetime.timedelta(1)); assert D[0]==f"{T.day} {T:%b %Y}" and D[1]=='20:00',D
    g.locator('#modPg input').first.fill('Test party'); g.locator('#modPg .stp button').last.click(); g.locator('#modPg button',has_text='Save').first.click(); g.wait_for_timeout(500); e=g.evaluate("(()=>{const e=__T.getS().chats.zara.events.slice(-1)[0];return [e.date,e.time,e.pax]})()"); assert e==[T.isoformat(),'20:00',1],e
    # H2: booking
    go('hana-bookings'); g.locator('button',has_text='Add booking').first.click(); g.wait_for_timeout(300); g.locator('input[aria-label="Guest name"]').fill('Al Kaabi'); g.locator('#seatingPg .stp button[aria-label="One more"]').click(); g.locator('.dtc button',has_text='19:30').click(); g.locator('.dtc button',has_text='VIP').click(); g.locator('.dtc button',has_text='Allergy').click(); g.locator('button',has_text='Save booking').click(); g.wait_for_timeout(300); assert 'Al Kaabi' not in g.evaluate("JSON.stringify(__T.getS().chats.hana.rsv.list)"),'an allergy without a name must not be saved'
    g.keyboard.type('nuts'); g.locator('button',has_text='Save booking').click(); g.wait_for_timeout(500); r=g.evaluate("(()=>{const r=__T.getS().chats.hana.rsv.list.find(x=>x.name==='Al Kaabi');return r&&[r.time,r.pax,r.note]})()"); assert r==['19:30',3,'VIP, Allergy: nuts'],r
    # H4, H5, H6
    go('sofia-off'); assert g.locator('#off .wread').count()>100 and g.locator('#off .wedit').count()==0; g.locator('#off .wread').nth(1).click(); g.wait_for_timeout(300); assert g.locator('#off .wedit').count()==1 and g.locator('#off .wedit input[aria-label^="Count of"]').is_disabled()
    go('sofia-stock'); r=g.locator('#stockPg .tapr').nth(3).bounding_box(); assert r['height']>=44; g.mouse.click(r['x']+r['width']*0.7,r['y']+r['height']/2); g.wait_for_timeout(500); assert g.locator('#winePg').count()==1
    g.evaluate("()=>{document.getElementById('winePg').remove();const i=__T.getS().chats.sofia.inv.find(x=>x.qty>0&&x.menu);i.pmax=i.qty+6}"); go('sofia-smartorder'); g.locator('.sor .stp input').first.fill('12'); g.locator('.sor .stp input').first.press('Tab'); assert g.locator('.sor.on').count()>=1
    assert not errs,errs; print('things-to-touch OK'); b.close()

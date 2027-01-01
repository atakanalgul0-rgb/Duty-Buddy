# Run: python3 -m http.server 8768 in repo root, then python3 tests/sales-report.py
# Rule 48: the sales report splits AED by bottle / glass and type (tap to open), the period picker
# does day / range / month / quarter / year, and the General Manager sees Total = Food + Beverage.
# A report never changes stock.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    ctx=b.new_context(viewport={'width':390,'height':844}); ctx.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(2500)
    exp=pg.evaluate("""(function(){var S=window.__T.getS(), d=new Date(Date.now()-4*36e5), t=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
      var c=S.chats.sofia, it=c.inv.filter(function(i){return i.price&&i.gprice;})[0], it2=c.inv.filter(function(i){return i.price&&i!==it;})[0];
      c.log.push({id:'t1',date:t,ts:Date.now(),kind:'out',lines:[{code:it.code,name:it.name,qty:2},{code:it.code,name:it.name,qty:3,gl:1},{code:it2.code,name:it2.name,qty:1}]});
      var v=S.chats.victor; v.sales=v.sales||[]; v.sales.push({date:t,food:1000,bev:0});
      var pn=function(v){return parseFloat(String(v).replace(/[^\d.]/g,''))||0;}, B=2*pn(it.price)+pn(it2.price), G=3*pn(it.gprice); window.__Q=c.inv.map(function(i){return i.qty;}).join(',');
      return {B:B,G:G,t:t,ty:it.type||'',name:it.name};})()""")
    def money(n): return '{:,.0f}'.format(n)
    pg.evaluate("location.hash='sofia-reports'"); pg.wait_for_timeout(900)
    txt=pg.evaluate("document.getElementById('reportsPg').innerText")
    assert 'By the bottle' in txt and 'By the glass' in txt,txt[:400]
    assert 'AED '+money(exp['B']) in txt and 'AED '+money(exp['G']) in txt,(exp,txt[:600])
    assert 'AED total' in txt
    # tree opens: bottle -> type -> wine
    n0=pg.evaluate("document.querySelectorAll('.rsrow').length")
    pg.evaluate("[].forEach.call(document.querySelectorAll('.rsrow'),function(b){if(/^By the glass/.test(b.innerText))b.click();})"); pg.wait_for_timeout(200)
    n1=pg.evaluate("document.querySelectorAll('.rsrow').length"); assert n1>n0,(n0,n1)
    pg.evaluate("var r=[].filter.call(document.querySelectorAll('.rsrow.d1'),function(b){return b.tagName==='BUTTON';})[0]; r.click()"); pg.wait_for_timeout(200)
    assert exp['name'] in pg.evaluate("document.querySelector('.rstree').innerText")
    pg.click('.rshd button'); pg.wait_for_timeout(200); assert pg.evaluate("document.querySelectorAll('.rsrow').length")==n0
    # picker: two taps = range, third tap starts over
    pg.click('.rsdate'); pg.wait_for_timeout(300)
    pg.click('.rsch:has-text("Last 7 days")'); pg.wait_for_timeout(150)
    assert 'Show 7 days' in pg.evaluate("document.querySelector('.rsbtns').innerText")
    pg.click('.rsch:has-text("Today")'); pg.wait_for_timeout(150)
    days=pg.locator('.rsgrid.days .rsc:not([disabled])')
    if days.count()>=3:
        days.nth(0).click(); days.nth(2).click(); pg.wait_for_timeout(150)
        assert 'Show 3 days' in pg.evaluate("document.querySelector('.rsbtns').innerText")
        days.nth(1).click(); pg.wait_for_timeout(150)
        assert 'Show 1 day' in pg.evaluate("document.querySelector('.rsbtns').innerText")
    # months: a quarter
    pg.click('.rssheet .apseg button:has-text("Months")'); pg.wait_for_timeout(150)
    pg.click('.rsch:has-text("Q1")'); pg.click('.rsbtns .btn:last-child'); pg.wait_for_timeout(500)
    lab=pg.evaluate("document.querySelector('.rsdate').innerText"); mon=pg.evaluate("()=>new Date().getMonth()+1"); assert (lab.startswith('Q1 ') and '(Jan' in lab) if mon>=3 else (lab.startswith('Jan ') and ('Feb' in lab)==(mon==2)),lab # in January and February the quarter is not over: only the months so far
    # years
    pg.click('.rsdate'); pg.wait_for_timeout(300); pg.click('.rssheet .apseg button:has-text("Years")'); pg.click('.rsch:has-text("Last 3 years")'); pg.click('.rsbtns .btn:last-child'); pg.wait_for_timeout(500)
    assert ' – ' in pg.evaluate("document.querySelector('.rsdate').innerText")
    assert 'AED '+money(exp['B']) in pg.evaluate("document.getElementById('reportsPg').innerText")
    # General Manager: listed under Reports, Total = Food + Beverage
    pg.evaluate("location.hash=''"); pg.wait_for_timeout(500)
    pg.click('#tabBar [data-t="reports"]'); pg.wait_for_timeout(400)
    assert 'General Manager' in pg.evaluate("document.querySelector('.psheet').innerText")
    pg.click('.psheet button:has-text("General Manager")'); pg.wait_for_timeout(900)
    g=pg.evaluate("document.getElementById('reportsPg').innerText")
    tot=1000+exp['B']+exp['G']
    assert 'Total sales' in g and 'AED '+money(tot) in g and 'AED 1,000' in g and 'AED '+money(exp['B']+exp['G']) in g,(tot,g[:500])
    pg.evaluate("[].forEach.call(document.querySelectorAll('.rsrow'),function(b){if(/^Beverage/.test(b.innerText))b.click();})"); pg.wait_for_timeout(200)
    assert 'Sofia' in pg.evaluate("document.querySelector('.rstree').innerText")
    assert pg.evaluate("window.__T.getS().chats.sofia.inv.map(function(i){return i.qty;}).join(',')")==pg.evaluate("window.__Q"),'report changed stock'
    assert not errs,errs[:3]
    print('sales-report OK')

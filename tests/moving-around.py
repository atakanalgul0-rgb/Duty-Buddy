# Run with the repo's index.html served on :8768.
# RULE: long lists have buttons that jump to a part; the chef menu can be searched, and an allergen search says how many dishes have no allergens listed;
# the title says whose page it is and leads to the other pages; going back from a search result shows the results again; the wine list is read first and
# changed one wine at a time; on a wide screen the cabinets or the stock list stay on the left. None of this changes a stock number.
from playwright.sync_api import sync_playwright
import re
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    def new(w,h):
        c=b.new_context(viewport={'width':w,'height':h}); c.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}"); c.route("**/fonts.*/**",lambda r:r.abort()); g=c.new_page(); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(6500)
        g.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}"); return g
    def go(g,h): g.evaluate("h=>{location.hash=h}",h); g.wait_for_timeout(700)
    ST="JSON.stringify(__T.getS().chats.sofia.inv.map(i=>[i.id,i.qty,i.open]))"
    g=new(393,852); s0=g.evaluate(ST)
    # E1: jump
    go(g,'sofia-stock'); g.locator('.jbar button',has_text='Red').first.click(); g.wait_for_timeout(500)
    x=g.evaluate("(()=>{const s=document.getElementById('stockPg'),h=[...s.querySelectorAll('[data-jump]')].find(e=>e.dataset.jump==='Red'),j=s.querySelector('.jbar').getBoundingClientRect();return [h.getBoundingClientRect().top-j.bottom,j.top-s.getBoundingClientRect().top,s.querySelector('.jbar .on').innerText,j.height]})()"); assert -2<=x[0]<=14 and abs(x[1])<2 and x[2]=='Red' and x[3]>=44,x
    g.evaluate("document.getElementById('stockPg').scrollTop=99999"); g.wait_for_timeout(500); assert g.evaluate("document.querySelector('#stockPg .jbar .on').innerText")=='Off menu'
    g.locator('.jbar button',has_text='Lowest first').click(); g.wait_for_timeout(300); L=g.evaluate("[...document.querySelector('#stockPg [data-jump=White]').querySelectorAll('.ct')].map(e=>parseFloat(e.innerText)).filter(n=>!isNaN(n))"); assert len(L)>5 and L==sorted(L),L[:12]
    g.evaluate("document.getElementById('stockPg').scrollTop=0"); g.fill('#stockPg input','dom'); g.wait_for_timeout(400); assert g.locator('#stockPg [data-jump]').count()>=1
    # E2: chef menu
    go(g,'marco-chefmenu'); n=g.locator('#modPg [data-jump] button').count(); g.fill('.cmsr input','gluten'); g.wait_for_timeout(300); rows=g.evaluate("[...document.querySelectorAll('#modPg [data-jump] button')].map(b=>b.innerText)"); assert 0<len(rows)<n and not [r for r in rows if not re.search(r'\bG\b|[Gg]luten',r)],[r for r in rows if not re.search(r'\bG\b|[Gg]luten',r)][:3]
    assert 'These dishes are listed with gluten' in g.inner_text('#modPg'); g.fill('.cmsr input','zzzz'); g.wait_for_timeout(200); assert 'Nothing on the menu matches' in g.inner_text('#modPg'); g.fill('.cmsr input',''); g.wait_for_timeout(200); assert g.locator('#modPg [data-jump] button').count()==n
    x=g.evaluate("(()=>{const r=n=>[...document.querySelectorAll('#modPg [data-jump] button')].find(b=>b.innerText.split(String.fromCharCode(10))[0]===n).innerText;return [r('Soft Shell Crab'),r('Tuna Sashimi')]})()"); assert 'in the kitchen list: ' in x[0] and 'Gluten' in x[0] and 'Dairy' in x[0] and 'Kitchen list: Gluten, Soy, Fish' in x[1] and 'no allergens' not in x[1],x
    # E3: margin
    go(g,'sofia-margin'); g.wait_for_timeout(4500); go(g,'sofia-wastage'); go(g,'sofia-margin'); P="[...document.querySelectorAll('#modPg .card > b')].map(e=>e.innerText)"
    L=[int(t[:-1]) for t in g.evaluate(P) if t.endswith('%')]; assert len(L)>20 and L==sorted(L,reverse=True),L[:10]
    # E4: title and the other pages
    go(g,'marco-wastage'); assert g.inner_text('#modTitle')=='Wastage' and 'Marco' in g.inner_text('#modView .ttw'); g.click('#modView .ttw'); g.wait_for_timeout(300); assert 'Chef menu' in g.inner_text('#ttPop') and 'Counting' in g.inner_text('#ttPop') and 'Wine cellar' not in g.inner_text('#ttPop'); g.locator('#ttPop button',has_text='Stock').click(); g.wait_for_timeout(600); assert g.evaluate("location.hash")=='#marco-stock' and g.locator('#ttPop').count()==0
    g.click('#stockView .ttw'); g.wait_for_timeout(200); g.mouse.click(200,820); g.wait_for_timeout(200); assert g.locator('#ttPop').count()==0
    # E5: the search is still there after going back; opening a chat by hand forgets it
    go(g,''); g.fill('#lSearch','perignon'); g.wait_for_timeout(400); g.locator('#gsRes .gsr').nth(1).click(); g.wait_for_timeout(600); assert not g.evaluate("document.body.classList.contains('searching')"); assert g.locator('#winePg').is_visible(); g.go_back(); g.wait_for_timeout(700); assert g.locator('#winePg').count()==0 and g.input_value('#lSearch')=='perignon' and g.locator('#gsRes .gsr').count()>1
    g.click('#lsX'); g.wait_for_timeout(500); go(g,'sofia'); go(g,''); assert g.input_value('#lSearch')=='' and g.locator('#chatList').is_visible()
    # E6: used most
    for _ in range(3): go(g,'sofia-pairing'); go(g,'sofia-info')
    t=g.inner_text('.pu4'); assert 'Pairing finder' in t and 'Counting' in t and g.locator('.pu4 button').count()==4,t
    # E7: wine list: read, one open at a time, nothing is saved without Save
    go(g,'sofia-wines'); assert g.locator('#wines .wedit').count()==0 and g.locator('#wines .wread').count()>200; h=g.evaluate("document.getElementById('wines').scrollHeight/document.getElementById('wines').clientHeight"); assert h<26,h
    a=g.evaluate("(()=>{const i=__T.getS().chats.sofia.inv.filter(x=>x.menu&&x.type==='Sparkling').sort((a,b)=>a.name.localeCompare(b.name))[2];return [i.id,i.price]})()"); g.locator('#wines .wread').nth(2).click(); g.wait_for_timeout(300); g.locator('#wines .wedit input').nth(1).fill('777'); g.locator('#wines .wedit input').nth(1).press('Tab'); g.wait_for_timeout(300)
    PR="id=>__T.getS().chats.sofia.inv.find(x=>x.id===id).price"; g.locator('#wines .wedit button',has_text='Close').click(); g.wait_for_timeout(300); assert '777' in g.locator('#wines .wread').nth(2).inner_text(); g.locator('#wines .savebar button',has_text='Discard').click(); g.wait_for_timeout(300); assert g.evaluate(PR,a[0])==a[1]
    # two columns
    g=new(790,860); u=g.evaluate("()=>{const c=__T.getS().chats.sofia,r=__T.celStore(c),I=c.inv.filter(i=>i.qty>0).slice(0,2),U=r.units.filter(u=>u.b==='e');r.units.forEach(x=>x.sh.forEach(h=>{h.w=[]}));U[0].sh[0].w=[{id:'a',wid:I[0].id,n:I[0].name,q:2}];U[1].sh[0].w=[{id:'b',wid:I[1].id,n:I[1].name,q:2}];r.mc=null;return [U[0].id,U[1].id]}"); s1=g.evaluate(ST)
    go(g,'sofia-counting-c'+u[0]); assert g.locator('#sideP').is_visible() and not g.locator('#sideP .on').inner_text().startswith('EuroCave 2'); g.locator('#modPg input').first.fill('3'); g.wait_for_timeout(900); assert 'Done' in g.locator('#sideP .on').inner_text(),g.locator('#sideP .on').inner_text()
    g.locator('#sideP button',has_text='EuroCave 2').click(); g.wait_for_timeout(500); assert 'EuroCave 2' in g.inner_text('#modPg') and 'EuroCave 2' in g.locator('#sideP .on').inner_text()
    g.locator('#modPg button',has_text='All locations').click(); g.wait_for_timeout(500); assert g.locator('#sideP').count()==0 and g.locator('#listView').is_visible()
    go(g,'sofia-stock'); W=g.locator('#stockPg button[aria-label^="Open wine page"]'); W.first.click(); g.wait_for_timeout(500); r=g.evaluate("[document.getElementById('winePg').getBoundingClientRect().left,document.getElementById('stockView').getBoundingClientRect().right,document.getElementById('stockView').getBoundingClientRect().left]"); assert abs(r[0]-r[1])<2 and r[2]<2,r
    n2=W.nth(3).inner_text(); W.nth(3).click(); g.wait_for_timeout(500); assert g.locator('#winePg').count()==1 and n2 in g.inner_text('#winePg'); g.locator('#winePg button',has_text='Done').first.click(); g.wait_for_timeout(500); assert not g.evaluate("document.body.classList.contains('stk2')") and g.evaluate("document.getElementById('stockView').getBoundingClientRect().left")>200
    W.first.click(); g.wait_for_timeout(400); g.set_viewport_size({'width':393,'height':852}); g.wait_for_timeout(500); assert g.evaluate("document.getElementById('winePg').getBoundingClientRect().left")==0; assert g.evaluate(ST)==s1
    assert not errs,errs; print('moving-around OK'); b.close()

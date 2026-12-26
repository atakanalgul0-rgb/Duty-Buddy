# Motion K1 to K4: short, never blocks, nothing left behind, off when the phone asks for less motion.
from playwright.sync_api import sync_playwright
def open_(b,rm):
    c=b.new_context(viewport={'width':393,'height':852},service_workers='block',reduced_motion=rm); c.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}"); c.route('**/fonts.*/**',lambda r:r.abort())
    g=c.new_page(); g.errs=[]; g.on('pageerror',lambda e:g.errs.append(str(e))); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(8000); return g
AN="()=>document.getAnimations().filter(a=>a.effect&&a.effect.getKeyframes().some(k=>k.transform)&&a.effect.getTiming().iterations===1).map(a=>[a.effect.target.id||a.effect.target.className,a.effect.getTiming().duration])"
NAV="async h=>{location.hash=h;await new Promise(r=>addEventListener('hashchange',r,{once:true}));return [document.querySelectorAll('.pgg').length,"+AN[4:]+"]}"
with sync_playwright() as p:
    b=p.chromium.launch(); g=open_(b,'no-preference')
    # 1. pages: the new page is there at once, the picture slides 250 ms, nothing stays behind
    r=g.evaluate(NAV,'sofia-stock'); assert r[0]==1 and all(d<=250 for _,d in r[1]) and any('stockView' in str(n) for n,_ in r[1]),r
    assert g.evaluate("()=>!document.getElementById('stockView').hidden"); g.wait_for_timeout(500); assert g.locator('.pgg').count()==0
    # fast there and back many times: one page, no left-overs
    for h in ('sofia-info','sofia-counting','sofia-info','sofia-stock','sofia'): g.evaluate("h=>{location.hash=h}",h); g.wait_for_timeout(40)
    g.wait_for_timeout(600); assert g.evaluate("()=>[document.querySelectorAll('.pgg').length,document.querySelectorAll('#app>.view:not([hidden])').length,document.getElementById('chatView').style.zIndex]")==[0,1,'']
    # back keeps the place on the page (rule 30)
    g.evaluate("()=>{location.hash='sofia-stock'}"); g.wait_for_timeout(700); g.evaluate("()=>{document.getElementById('stockPg').scrollTop=900}"); g.wait_for_timeout(200); g.evaluate("()=>{location.hash='sofia-info'}"); g.wait_for_timeout(600); g.evaluate("()=>history.back()"); g.wait_for_timeout(900); assert abs(g.evaluate("()=>document.getElementById('stockPg').scrollTop")-900)<20
    # 2. windows rise and sink, and a closed window is really closed at once
    g.evaluate("()=>{location.hash=''}"); g.wait_for_timeout(700); g.click('#restBtn'); g.wait_for_timeout(500); assert g.locator('.mmov').count()==1
    assert g.evaluate("async()=>{document.querySelector('.wx').click();await 0;await 0;return [document.querySelectorAll('.mmov').length,document.querySelectorAll('.wgone').length,document.querySelectorAll('.wgone [id]').length]}")==[0,1,0]
    g.wait_for_timeout(500); assert g.locator('.wgone').count()==0
    # 3. a removed row: gone at once, the rest moves up
    g.evaluate("()=>{location.hash='sofia-todo'}"); g.wait_for_timeout(700)
    for t in ('Call the supplier','Check the fridges'): g.locator('#modPg textarea:visible').first.fill(t); g.evaluate("()=>[...document.querySelectorAll('#modPg button')].find(b=>b.innerText.trim()==='Add reminder').click()"); g.wait_for_timeout(200)
    r=g.evaluate("()=>{[...document.querySelectorAll('#modPg button')].find(b=>b.innerText.trim()==='Delete').click();return [document.getElementById('modPg').innerText.includes('Call the supplier'),("+AN[4:]+").length>0]}"); assert r==[False,True],r
    # 4. a pressed button answers
    bx=g.locator('#modPg .btn').first.bounding_box(); g.mouse.move(bx['x']+20,bx['y']+20); g.mouse.down(); g.wait_for_timeout(250); assert g.evaluate("()=>getComputedStyle(document.querySelector('#modPg .btn')).scale")=='0.95'; g.mouse.move(5,400); g.mouse.up()
    assert not g.errs,g.errs
    # 5. less motion on the phone = no movement
    g=open_(b,'reduce'); r=g.evaluate(NAV,'sofia-stock'); assert r==[0,[]],r; g.evaluate("()=>{location.hash=''}"); g.wait_for_timeout(300); assert g.evaluate("async()=>{document.getElementById('restBtn').click();await 0;await 0;return "+AN[4:]+"}")==[]; assert not g.errs,g.errs
    b.close(); print('motion OK')

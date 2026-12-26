# Run with the repo's index.html served on :8768.
# RULE: the app lock asks on a new start and when the person comes back (as set), wrong codes wait, the recovery code opens it, Face ID / fingerprint works
# where the device has it, and nothing behind the lock can be read or tapped. View links never ask.
from playwright.sync_api import sync_playwright
import re
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    def new(): c=b.new_context(viewport={'width':393,'height':852}); c.route("**/fonts.*/**",lambda r:r.abort()); c.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}; window.__vis='visible'; Object.defineProperty(document,'visibilityState',{get:()=>window.__vis});"); return c
    def op(c): g=c.new_page(); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(2600); g.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}"); return g
    c=new(); g=op(c)
    def code(x,g_=None):
        for k in x: (g_ or g).locator(f'button[aria-label="{k}"]:visible').last.click()
        (g_ or g).wait_for_timeout(700)
    def away(ms):
        g.evaluate("()=>{window.__vis='hidden'; document.dispatchEvent(new Event('visibilitychange'))}"); g.wait_for_timeout(100); assert g.locator('#lockScr').is_visible(),'content visible in the app switcher'
        g.evaluate("ms=>{const d=Date.now; const t=d()+ms; Date.now=()=>t; window.__vis='visible'; document.dispatchEvent(new Event('visibilitychange')); Date.now=d}",ms); g.wait_for_timeout(200); assert g.locator('#lockScr [data-gb]').count()==0,'a back button lets everyone pass the lock'; return g.locator('#lockScr').count()==1
    def lockview():
        g.evaluate("location.hash=''"); g.wait_for_timeout(300); g.locator('#tabBar button',has_text='Settings').click(); g.wait_for_timeout(400); g.locator('.srow',has_text='App lock').click(); g.wait_for_timeout(300)
    lockview(); assert 'The lock is off' in g.locator('#setPg').inner_text(); g.screenshot(path='/tmp/l0.png')
    g.locator('#setPg button',has_text='Turn on').click(); code('1111'); assert 'Too easy' in g.locator('.mmbox').inner_text(); code('2719'); code('2718'); assert 'different' in g.locator('.mmbox').inner_text()
    code('2719'); g.screenshot(path='/tmp/l1.png'); code('2719'); rec=g.locator('#lkRec').inner_text(); assert re.match(r'^[A-Z2-9]{4}-[A-Z2-9]{4}$',rec),rec; g.locator('.mmbox button').last.click(); g.wait_for_timeout(400)
    st=g.evaluate("localStorage.getItem('dutybuddy.lock')"); assert '2719' not in st and rec.replace('-','') not in st
    if g.locator('.mmov').count(): g.locator('.mmbox button',has_text='Close').last.click()
    assert away(1000); g.screenshot(path='/tmp/l2.png'); assert g.evaluate("document.getElementById('app').inert")
    code('0000'); assert 'Wrong code' in g.locator('#lockScr').inner_text(); code('2719'); assert g.locator('#lockScr').count()==0 and not g.evaluate("document.getElementById('app').inert")
    # keyboard works too
    assert away(1000); g.keyboard.type('2719'); g.wait_for_timeout(700); assert g.locator('#lockScr').count()==0
    # after 5 minutes away
    if g.locator('#setPg').is_hidden(): lockview()
    g.locator('.srow',has_text='After 5 minutes').click(); assert not away(60000) and away(301000); code('2719')
    # picking a photo is not away
    g.evaluate("()=>{const x=JSON.parse(localStorage.getItem('dutybuddy.lock'));x.after=0;localStorage.setItem('dutybuddy.lock',JSON.stringify(x)); const i=document.createElement('input');i.type='file';document.body.appendChild(i);i.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true}))}"); assert not away(20000); assert away(1000); code('2719')
    # a reload does not ask, a new start does; five wrong codes wait; the recovery code opens and turns the lock off
    g.reload(); g.wait_for_timeout(2500); assert g.locator('#lockScr').count()==0
    g.close(); g=op(c); assert g.locator('#lockScr').is_visible()
    g.evaluate("location.hash='sofia'"); g.wait_for_timeout(400); assert g.locator('#lockScr').is_visible(),'going back opened the lock'
    for _ in range(5): code('9999')
    assert 'Too many wrong codes' in g.locator('#lockScr').inner_text(); code('2719'); assert g.locator('#lockScr').count()==1,'the wait can be skipped'
    g.evaluate("()=>{const x=JSON.parse(localStorage.getItem('dutybuddy.lock'));x.until=0;localStorage.setItem('dutybuddy.lock',JSON.stringify(x))}")
    g.get_by_text('Forgot the code?').click(); g.fill('#lockScr input','AAAA-AAAA'); g.get_by_text('Open the app').click(); g.wait_for_timeout(500); assert 'not the recovery code' in g.locator('#lockScr').inner_text()
    g.evaluate("()=>{const x=JSON.parse(localStorage.getItem('dutybuddy.lock'));x.until=0;localStorage.setItem('dutybuddy.lock',JSON.stringify(x))}"); g.fill('#lockScr input',rec.lower()); g.get_by_text('Open the app').click(); g.wait_for_timeout(600); assert g.locator('#lockScr').count()==0 and g.evaluate("localStorage.getItem('dutybuddy.lock')") is None
    # Face ID / fingerprint (a pretend sensor)
    c2=new(); g=c2.new_page(); cd=c2.new_cdp_session(g); cd.send('WebAuthn.enable'); a=cd.send('WebAuthn.addVirtualAuthenticator',{'options':{'protocol':'ctap2','transport':'internal','hasUserVerification':True,'isUserVerified':True,'hasResidentKey':True}})['authenticatorId']
    g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(2600); g.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    lockview(); g.locator('#setPg button',has_text='Turn on').click(); code('2719'); code('2719'); g.locator('.mmbox button').last.click(); g.wait_for_timeout(500); g.get_by_text('Use Face ID or fingerprint').click(); g.wait_for_timeout(900)
    assert g.evaluate("JSON.parse(localStorage.getItem('dutybuddy.lock')).face.length")>10
    g.evaluate("()=>{window.__vis='hidden'; document.dispatchEvent(new Event('visibilitychange')); window.__vis='visible'; document.dispatchEvent(new Event('visibilitychange'))}"); g.wait_for_timeout(1500); assert g.locator('#lockScr').count()==0,'face did not open'
    cd.send('WebAuthn.setUserVerified',{'authenticatorId':a,'isUserVerified':False}); g.evaluate("()=>{window.__vis='hidden'; document.dispatchEvent(new Event('visibilitychange')); window.__vis='visible'; document.dispatchEvent(new Event('visibilitychange'))}"); g.wait_for_timeout(1500); assert g.locator('#lockScr').count()==1,'opened with a wrong face'; code('2719'); assert g.locator('#lockScr').count()==0
    assert not errs,errs
    print('app-lock OK'); b.close()

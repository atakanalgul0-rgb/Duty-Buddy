# ArkWeb / HarmonyOS review items: toast above sheets, mic stays, share never silent, files shown not faked, no edge-swipe clash
from playwright.sync_api import sync_playwright
UA="Mozilla/5.0 (Phone; OpenHarmony 5.0; ArkWeb/4.1.6.1) AppleWebKit/537.36 Chrome/114.0 Mobile Safari/537.36 HarmonyOS"
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':412,'height':880},user_agent=UA,has_touch=True,is_mobile=True); pg=ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}; Object.defineProperty(navigator,'share',{value:function(){return Promise.resolve();},configurable:true});")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(3000)
    pg.evaluate("document.querySelectorAll('[class*=tour],[id*=tour],#dbSplash').forEach(e=>e.remove()); location.hash='james'"); pg.wait_for_timeout(900)
    # 1 toast above a sheet
    r=pg.evaluate("""()=>{const ov=document.createElement('div');ov.className='mmov';ov.id='tst';document.body.appendChild(ov);
      const t=document.getElementById('toast'); const z=parseInt(getComputedStyle(t).zIndex)||0; ov.remove(); return z}""")
    assert r>9999,'toast z-index %s not above sheets'%r
    # 2 mic stays visible after a speech error
    pg.evaluate("""()=>{window.webkitSpeechRecognition=function(){this.start=function(){var s=this;setTimeout(function(){s.onerror&&s.onerror({error:'service-not-allowed'});s.onend&&s.onend();},50)};this.stop=function(){}}}""")
    pg.click('#micBtn'); pg.wait_for_timeout(600)
    assert pg.evaluate("getComputedStyle(document.getElementById('micBtn')).display")!='none','mic button vanished'
    # 3 file save shows the text instead of faking a download
    pg.evaluate("window.__T.saveFile && window.__T.saveFile('Stock test.csv','code,name\\n1,Gin')"); pg.wait_for_timeout(600)
    has=pg.evaluate("!!document.querySelector('.mmov textarea')"); print('csv sheet',has)
    assert has,'csv not shown as text in HarmonyOS view'
    # 4 share sheet always offers copy
    pg.evaluate("window.__T.shareOut && window.__T.shareOut('Shift closed','Shift summary')"); pg.wait_for_timeout(1500)
    n=pg.evaluate("document.querySelectorAll('.mmov textarea').length"); assert n>=1,'share left nothing visible'
    # 5 edge swipe: HOS flag means goBack is never started from the screen edge
    pg.evaluate("document.querySelectorAll('.mmov').forEach(e=>e.remove()); location.hash='james-info'"); pg.wait_for_timeout(500)
    h0=pg.evaluate("location.hash")
    pg.evaluate("""()=>{function ev(t,x,y){var e=new Event(t,{bubbles:true});e.touches=t==='touchend'?[]:[{clientX:x,clientY:y}];e.changedTouches=[{clientX:x,clientY:y}];document.dispatchEvent(e);} ev('touchstart',5,400); ev('touchend',140,405);}""")
    pg.wait_for_timeout(500); assert pg.evaluate("location.hash")==h0,'edge swipe still goes back in HarmonyOS view'
    assert not errs,errs; print('harmony view OK')

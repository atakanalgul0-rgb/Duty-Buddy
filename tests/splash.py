# Run with the repo's index.html served on :8768.
# RULE 31: the opening film. First open in 6 h (dutybuddy.filmT, written only when the film really started) plays opening.mp4 (muted, inline, full screen, no controls) on the
# film's dark green from the first moment; later opens show only the still db logo (about 1 s). A tap skips it.
# If the film cannot start within 1 s the still logo shows. Always gone after 6 s. The whole logo stays on screen on a
# wide (unfolded) screen. The film is a separate file kept offline by sw.js (Range answered with 206).
# Part 1 blocks the film file to test the still-logo fallback; part 2 (Google Chrome if installed, else the bundled Chromium) plays the film.
from playwright.sync_api import sync_playwright
import time

def logo_box(pg):
    # where the db logo of the frame (x 106-612, y 580-978 of 720 x 1560) sits on screen
    return pg.evaluate("""()=>{var e=document.querySelector('#dbSplash video')||document.getElementById('dbLogo');var r=e.getBoundingClientRect(),k=r.width/720;
      return {l:r.left+106*k,t:r.top+580*k,r:r.left+612*k,b:r.top+978*k,w:innerWidth,h:innerHeight};}""")

def inside(b): return b['l']>=0 and b['t']>=0 and b['r']<=b['w'] and b['b']<=b['h']

with sync_playwright() as p:
    # --- film cannot load -> still logo after at most 1 s ---
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':390,'height':844}); pg=ctx.new_page(); pg.route("**/fonts.*/**",lambda r:r.abort()); pg.route("**/opening.mp4",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8768/index.html',wait_until='commit'); pg.wait_for_timeout(60)
    assert pg.evaluate("()=>!!document.getElementById('dbSplash')"), 'splash shows'
    bg=pg.evaluate("()=>getComputedStyle(document.getElementById('dbSplash')).backgroundColor")
    assert bg in ('rgb(13, 77, 71)','rgb(10, 90, 86)'), 'film green from the first moment: '+bg
    assert pg.evaluate("()=>getComputedStyle(document.documentElement).backgroundColor")=='rgb(13, 77, 71)', 'no white page behind'
    assert pg.evaluate("()=>!document.getElementById('dbSplash').classList.contains('q')"), 'first open is the film'
    v=pg.evaluate("()=>{var v=document.querySelector('#dbSplash video');return v&&{m:v.muted,pi:v.playsInline,c:v.controls,src:v.getAttribute('src')}}")
    assert v and v['m'] and v['pi'] and not v['c'] and v['src']=='opening.mp4', v
    pg.wait_for_timeout(1250)
    st=pg.evaluate("()=>window.__dbSplashState&&window.__dbSplashState()")
    assert st is None or st['done'] or st['still'], 'still logo after 1 s when the film cannot start: %s'%st
    pg.wait_for_timeout(1200); assert pg.evaluate("()=>!document.getElementById('dbSplash')"), 'fallback logo goes away'
    assert pg.evaluate("()=>getComputedStyle(document.documentElement).backgroundColor")!='rgb(13, 77, 71)', 'page colour back after'
    # the film did not play, so the 6 hours are not used up: the next open tries the film again
    assert pg.evaluate("()=>localStorage.getItem('dutybuddy.filmT')") is None, 'a film that never started must not be stamped'
    pg.evaluate("localStorage.setItem('dutybuddy.splashT',String(Date.now()))")  # what the old version (Sidekick 197) wrote
    pg.reload(wait_until='commit'); pg.wait_for_timeout(150)
    assert pg.evaluate("()=>{var d=document.getElementById('dbSplash');return d&&!d.classList.contains('q')&&!!d.querySelector('video')}"), 'film tried again (old splashT key is ignored)'
    pg.wait_for_timeout(2600)
    # quick open after the film really played: still logo only, about 1 s
    pg.evaluate("localStorage.setItem('dutybuddy.filmT',String(Date.now()))")
    pg.reload(wait_until='commit'); pg.wait_for_timeout(150)
    assert pg.evaluate("()=>{var d=document.getElementById('dbSplash');return d&&d.classList.contains('q')&&d.classList.contains('still')&&!d.querySelector('video')}"), 'quick open = still logo, no film'
    pg.wait_for_timeout(1900); assert pg.evaluate("()=>!document.getElementById('dbSplash')"), 'quick splash gone'
    # a tap skips it
    pg.evaluate("localStorage.removeItem('dutybuddy.filmT')"); pg.reload(wait_until='commit'); pg.wait_for_timeout(200)
    pg.mouse.click(195,420); pg.wait_for_timeout(650)
    assert pg.evaluate("()=>!document.getElementById('dbSplash')"), 'tap skips'
    assert not errs, errs
    b.close()

    # --- Google Chrome: the real film, wide screen, offline ---
    try: b=p.chromium.launch(channel='chrome')
    except Exception: b=p.chromium.launch()
    if b:
        ctx=b.new_context(viewport={'width':390,'height':844}); pg=ctx.new_page(); pg.route("**/fonts.*/**",lambda r:r.abort())
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        t0=time.time(); pg.goto('http://localhost:8768/index.html',wait_until='commit')
        pg.wait_for_function("()=>window.__dbSplashState&&window.__dbSplashState().started",timeout=5000)
        pg.wait_for_timeout(1200)
        st=pg.evaluate("()=>window.__dbSplashState()"); assert st['started'] and not st['still'], st
        assert pg.evaluate("()=>document.querySelector('#dbSplash video').currentTime")>0.5, 'film plays'
        assert inside(logo_box(pg)), 'logo on screen (phone)'
        pg.wait_for_function("()=>!document.getElementById('dbSplash')",timeout=6500)
        assert time.time()-t0<6.8, 'gone by 6 s'
        assert pg.evaluate("()=>!!localStorage.getItem('dutybuddy.filmT')"), 'a played film is stamped'
        pg.reload(wait_until='commit'); pg.wait_for_timeout(150)
        assert pg.evaluate("()=>{var d=document.getElementById('dbSplash');return d&&d.classList.contains('q')}"), 'next open within 6 h = logo only'
        pg.wait_for_timeout(1800)
        # unfolded / wide screen: the whole logo stays visible
        for w,h in [(1100,1220),(1440,900),(2200,1000)]:
            pg.set_viewport_size({'width':w,'height':h}); pg.evaluate("localStorage.removeItem('dutybuddy.filmT')"); pg.reload(wait_until='commit')
            pg.wait_for_function("()=>document.getElementById('dbLogo')&&document.getElementById('dbLogo').style.width",timeout=3000)
            bx=logo_box(pg); assert inside(bx), ('logo cut on %dx%d'%(w,h),bx)
        pg.set_viewport_size({'width':390,'height':844})
        # offline: the service worker keeps the film (range requests answered from the cache)
        pg.wait_for_function("()=>navigator.serviceWorker&&navigator.serviceWorker.controller",timeout=10000)
        pg.wait_for_function("()=>caches.open('dutybuddy-'+'%s').then(c=>c.match('opening.mp4')).then(r=>!!r)"%open('sw.js').read().split("'dutybuddy-")[1].split("'")[0],timeout=10000)
        ctx.set_offline(True); pg.evaluate("localStorage.removeItem('dutybuddy.filmT')"); pg.reload(wait_until='commit')
        pg.wait_for_function("()=>window.__dbSplashState&&window.__dbSplashState().started",timeout=5000)
        pg.wait_for_timeout(800); assert pg.evaluate("()=>document.querySelector('#dbSplash video').currentTime")>0.2, 'film plays offline'
        ctx.set_offline(False)
        assert not errs, errs
        b.close()
    print('splash OK')

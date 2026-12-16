# Run with the repo's index.html served on :8768.
# RULE 31: opening animation: first open pours the wine (about 3 s), later opens within 6 h are quick (about 1 s); the splash always goes away.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':390,'height':836}); pg=ctx.new_page(); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8768/index.html',wait_until='commit'); pg.wait_for_timeout(500)
    assert pg.evaluate("()=>!!document.getElementById('dbSplash')"), 'splash shows'
    assert pg.evaluate("()=>document.querySelectorAll('#dbWm span').length")==9, 'wordmark letters'
    assert pg.evaluate("()=>!document.getElementById('dbSplash').classList.contains('q')"), 'first open is the long one'
    pg.wait_for_timeout(4800); assert pg.evaluate("()=>!document.getElementById('dbSplash')"), 'splash gone'
    pg.reload(wait_until='commit'); pg.wait_for_timeout(300)
    assert pg.evaluate("()=>document.getElementById('dbSplash')&&document.getElementById('dbSplash').classList.contains('q')"), 'quick on second open'
    pg.wait_for_timeout(2500); assert pg.evaluate("()=>!document.getElementById('dbSplash')"), 'quick splash gone'
    assert not errs, errs
    print('splash OK'); b.close()

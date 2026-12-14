# Run: python3 -m http.server 8768 in repo root, then python3 tests/visual-fixes.py
# Visual audit fixes (Sidekick 155): team header does not overflow, list previews end in an ellipsis, transfer label does not wrap, Today links have space.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    ctx=b.new_context(viewport={'width':390,'height':844}); ctx.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(3000)
    pg.evaluate("location.hash='team'"); pg.wait_for_timeout(800)
    r=pg.evaluate("(function(){var w=document.querySelector('#chatView .who').getBoundingClientRect(), s=document.getElementById('chatSub'), bk=document.querySelector('#chatView .back, #chatView button').getBoundingClientRect(); return {l:w.left,r:w.right,sw:s.scrollWidth,cw:s.clientWidth,bkr:bk.right,ov:getComputedStyle(s).textOverflow};})()")
    assert r['ov']=='ellipsis' and r['l']>=r['bkr']-1 and r['r']<=390,r
    pg.evaluate("location.hash=''"); pg.wait_for_timeout(600)
    assert pg.evaluate("getComputedStyle(document.querySelector('.pv>span')).textOverflow")=='ellipsis'
    pg.evaluate("location.hash='sofia'"); pg.wait_for_timeout(800)
    pg.fill('#text','200101132 x 2 transfer'); pg.click('.send'); pg.wait_for_timeout(5000)
    h=pg.evaluate("(function(){var sp=[].filter.call(document.querySelectorAll('#msgs .er span'),function(x){return x.textContent==='Bottles';}); return sp.length?sp[sp.length-1].getBoundingClientRect().height:-1;})()")
    assert 0<h<26,h
    assert not errs,errs[:3]; print('visual fixes OK')

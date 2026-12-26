# Run: python3 -m http.server 8768 in repo root, then python3 tests/cost-pages.py
# Rule 58: the Bar costs (James) and Floor costs (Elena) tiles open their pages. The pages are
# registered under the same names the tiles and routes use (barcosts, floorcosts, winecosts).
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    ctx=b.new_context(viewport={'width':390,'height':844}); ctx.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(2500)
    for mgr,title,lst in [('james','Bar costs','Bar'),('elena','Floor costs','Floor')]:
        pg.evaluate("location.hash='%s-info'"%mgr); pg.wait_for_timeout(800)
        if pg.locator('.moreb').count(): pg.click('.moreb'); pg.wait_for_timeout(300)
        pg.locator('#info button:has-text("%s"), #info [role=button]:has-text("%s")'%(title,title)).first.click(); pg.wait_for_timeout(800)
        assert pg.evaluate("location.hash")=='#%s-%scosts'%(mgr,lst.lower()),pg.evaluate("location.hash")
        assert pg.evaluate("document.getElementById('app').dataset.v")=='mod','%s did not open'%title
        assert pg.evaluate("document.getElementById('modTitle').textContent")==title
        t=pg.evaluate("document.getElementById('modPg').innerText")
        assert ('Add item' in t) and ('Update costs now' in t),t[:300]
    assert not errs,errs[:3]
    print('cost-pages OK')

# Run: python3 -m http.server 8768 in repo root, then python3 tests/search-morph.py
# RULE 14: the chat search only BUILDS the typed command; stock changes only through the normal stock card.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':390,'height':780}).new_page(); pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(2000)
    pg.evaluate("location.hash='sofia'"); pg.wait_for_timeout(700)
    q0=pg.evaluate("window.__T.getS().chats.sofia.inv.filter(i=>/R de Ruinart$/.test(i.name))[0].qty")
    pg.click('#srchBtn'); pg.fill('#sqIn','200101132'); pg.wait_for_timeout(300)
    pg.click('.sqres .sqr >> nth=0'); pg.click('.sqact .qb >> nth=1'); pg.click('.sqact .ab[data-k=sold]'); pg.wait_for_timeout(4000)
    r=pg.evaluate("(()=>{var c=window.__T.getS().chats.sofia; var m=c.msgs.slice(-1)[0]; return [!!m.chg, c.inv.filter(i=>/R de Ruinart$/.test(i.name))[0].qty]})()")
    assert r[0],'must be a stock change card'; assert r[1]==q0,('stock must not change before confirm',q0,r)
    for sel in ['#lChips','#tabBar']: assert pg.locator(sel).count()==1
    # other managers search their own data, never wines they do not hold
    pg.evaluate("location.hash='karim'"); pg.wait_for_timeout(600); pg.click('#srchBtn'); pg.fill('#sqIn','ruinart'); pg.wait_for_timeout(300)
    assert pg.locator('.sqact').count()==0
    print('search morph rule OK',q0)
    b.close()

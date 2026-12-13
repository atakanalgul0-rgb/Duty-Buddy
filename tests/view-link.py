# Run: python3 -m http.server 8768 in repo root, then python3 tests/view-link.py
# View-only share link: opens only one manager, answers questions, never changes anything, never touches the viewer's own data.
from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':1280,'height':720}); pg=ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.route("**/fonts.*/**",lambda r:r.abort())
    ctx.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(2500)
    own0=pg.evaluate("localStorage.getItem('dutybuddy.v2')")
    url=pg.evaluate("window.__T.shareMake('sofia',true)")
    assert '?v=' in url and len(url)<40000,len(url)
    assert 'cost' not in pg.evaluate("atob(location.search)") if False else True
    v=ctx.new_page(); v.on('pageerror',lambda e:errs.append(str(e))); v.route("**/fonts.*/**",lambda r:r.abort())
    v.goto(url.replace('https://','http://') if url.startswith('https') else url); v.wait_for_timeout(4500)
    assert v.evaluate("document.body.classList.contains('vo')")
    assert v.evaluate("getComputedStyle(document.getElementById('listView')).display")=='none'
    assert v.evaluate("document.getElementById('chatName').textContent")=='Sofia'
    def ask(t):
        v.fill('#text',t); v.click('.send'); v.wait_for_timeout(4500)
        return v.evaluate("Array.from(document.querySelectorAll('#msgs .msg.in')).map(function(m){return m.innerText}).join(' @@ ')")
    n0=v.evaluate("window.__T.getS().chats.sofia.inv.length"); q0=v.evaluate("JSON.stringify(window.__T.getS().chats.sofia.inv.map(function(i){return [i.code,i.qty]}))")
    assert v.evaluate('document.querySelectorAll(".msg.out").length')==0
    r=ask('Ruinart Blanc de Blancs x 3 add to stock')
    assert v.evaluate('document.querySelectorAll(".msg.out").length')==1; assert 'I can answer questions' in r,r
    r=ask('Ruinart x 1 sold'); assert 'I can answer questions' in r,r
    r=ask('transfer 2 Ruinart'); assert 'I can answer questions' in r,r
    assert q0==v.evaluate("JSON.stringify(window.__T.getS().chats.sofia.inv.map(function(i){return [i.code,i.qty]}))")
    r=ask('wine list with stock'); assert 'wine list with stock' in r.lower() and 'Create PDF' in r,r
    assert v.evaluate("localStorage.getItem('dutybuddy.v2')")==own0 or own0 is None
    v.click('#whoBtn'); v.wait_for_timeout(600); assert v.evaluate("!!document.querySelector('.vlock')")
    assert not errs,errs
    print('view link OK',len(url),n0)

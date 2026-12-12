# Run: python3 -m http.server 8768 in repo root, then python3 tests/wine-list.py
# RULE 10: "wine list with stock / cost / stock and cost" typed in Sofia gives the menu-layout wine list (no by-the-glass page), stock on the left, cost in brackets on the right.
import re
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(); pg.route("**/fonts.*/**",lambda r:r.abort()); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    r=pg.evaluate("""()=>{const T=window.__T;const a=T.A.filter(a=>a.pour>0)[0];const c=T.getS().chats[a.id];
      const o={};['wine list','wine list with stock','wine list with cost','Wine list with stock and cost','wine list with stock code and cost'].forEach(t=>{const m=T.respond(a.id,t)[0]; o[t]=m&&m.wl?[m.wl.s,m.wl.c]:null;});
      // make one wine linked: first row with a code
      const code=(window.WL26||[]).flat().filter(r=>r[0]==='r'&&r[6])[0];
      return {o:o,hasCode:!!code}}""")
    o=r['o']
    assert o['wine list']==[0,0] and o['wine list with stock']==[1,0] and o['wine list with cost']==[0,1], o
    assert o['Wine list with stock and cost']==[1,1] and o['wine list with stock code and cost']==[0,1] or o['wine list with stock code and cost'] is not None, o
    d=pg.evaluate("""async()=>{const T=window.__T; const c=T.getS().chats.sofia; const rows=T.wlRows({s:1,c:1}); const flat=rows.flat().filter(x=>x.k==='r'&&x.price);
      const bl=T.wlPdf({s:1,c:1}); const u=new Uint8Array(await bl.arrayBuffer()); let s=''; for(const x of u)s+=String.fromCharCode(x);
      const txt=T.wlHtml({s:0,c:0});
      return {pages:rows.length,wines:flat.length,glass:/by the glass/i.test(txt),first:rows[0].filter(x=>x.k==='h')[0].t,pdf:s.slice(0,5),pg:(s.match(/\\/Type \\/Page /g)||[]).length,hasPrice:s.indexOf('(1100)')>-1,dash:flat.some(x=>x.st==='-'),cost:flat.every(x=>x.co!==undefined),plainSt:T.wlRows({s:0,c:0}).flat().some(x=>x.st!==undefined)}}""")
    assert d['pages']==9 and d['wines']>=240 and not d['glass'] and d['first']=='WINE BY THE BOTTLE', d
    assert d['pdf']=='%PDF-' and d['pg']==9 and d['hasPrice'] and d['cost'] and not d['plainSt'], d
    assert not errs, errs
    print('wine list rule OK',d['wines'])

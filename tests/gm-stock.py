# Run: python3 -m http.server 8768 in repo root, then python3 tests/gm-stock.py
# RULE 11: no manager's stock is mixed with another's. Leo (Guest Relations Manager) has his own wine stock, filled from the Library (names, codes), never from Sofia's numbers.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(); pg.route("**/fonts.*/**",lambda r:r.abort()); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    r=pg.evaluate("""()=>{const T=window.__T,S=T.getS(); const sq=()=>JSON.stringify(S.chats.sofia.inv.map(x=>[x.code,x.qty]));
      const s0=sq(), L=S.chats.leo; const out={};
      out.emptyList=T.respond('leo','wine list with stock')[0].wl===undefined;
      const m=T.respond('leo','Ruinart Blanc de Blancs x 3 add to stock')[0]; out.card=!!(m.chg&&m.chg.lines.length===1&&m.chg.lines[0].isNew&&m.chg.lines[0].code);
      out.noFeedback=!/feedback note/.test(m.text||'');
      // apply like the card does: add by code, as the chat card does
      const a=T.A.filter(x=>x.id==='leo')[0]; 
      out.sold=T.respond('leo','Ruinart Blanc de Blancs x 1 move')[0].text||''; 
      out.leoInv=L.inv.length; out.sameSofia=(s0===sq()); return out}""")
    assert r['emptyList'] and r['card'] and r['noFeedback'] and r['sameSofia'], r
    d=pg.evaluate("""()=>{const T=window.__T,S=T.getS(),L=S.chats.leo,so=S.chats.sofia.inv.filter(x=>x.code==='200110523')[0]; const sq=so.qty;
      L.inv.push({id:'t1',code:'200110523',name:so.name,qty:3,open:0,size:750,type:'Sparkling'}); L.inv.push({id:'t2',code:'200106847',name:'Dom Pérignon, Brut 2015',qty:0,open:0,size:750,type:'Sparkling'});
      const rows=T.wlRows({s:1,c:0,g:'leo'}).flat().filter(x=>x.k==='r'&&x.name&&x.st!==undefined);
      const sof=T.wlRows({s:1,c:0}).flat().filter(x=>x.k==='r'&&x.price);
      return {names:rows.map(x=>x.name+'='+x.st),n:sof.length,sofiaKept:so.qty===sq}}""")
    assert len(d['names'])==1 and d['names'][0].endswith('=3') and d['sofiaKept'], d
    assert d['n']>=240, d
    assert not errs, errs
    print('manager stock rule OK',d['names'])

# Run: python3 -m http.server 8768 in repo root (copy index.html there), then python3 tests/typed-sold.py
# RULE: "Wine name x 1 sold" typed in Sofia must ALWAYS become a stock change card, never a report.
from playwright.sync_api import sync_playwright
OK=["Moët & Chandon, Demi Sec, Ice Impérial x 1 sold","Moët & Chandon, Demi Sec, Ice Impérial x1 sold","Moët & Chandon, Demi Sec, Ice Impérial 1 sold","Oyster Bay Sauvignon Blanc x 2 sold","Oyster Bay Sauvignon Blanc sold","Moet Chandon Demi Sec Ice Imperial x 1 sold.","sold 1 Oyster Bay Sauvignon Blanc"]
REPORT=["sales last week","sold last month","show me sales","sales report"]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(); pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    def run(t):
        return pg.evaluate("""(t)=>{const T=window.__T;const a=T.A.filter(a=>a.pour>0)[0];const c=T.getS().chats[a.id];
          if(!c.inv.some(x=>/Demi Sec/.test(x.name)))c.inv.push({id:'m1',code:'555',name:'Moët & Chandon, Demi Sec, Ice Impérial',qty:4,open:0,size:750,type:'Sparkling'});
          const o=T.respond(a.id,t);return [!!(o[0]&&o[0].chg),!!(o[0]&&o[0].prep)]}""",t)
    bad=[]
    for t in OK:
        r=run(t)
        if not r[0] or r[1]: bad.append(('should be stock change',t,r))
    # several typed lines are one card, never a report (a year in the name must not look like a period)
    M="Oyster Bay Sauvignon Blanc x 2 received\nOpus One 2015 x 3 received"
    r=run(M); L=pg.evaluate("(t)=>{const T=window.__T,a=T.A.filter(a=>a.pour>0)[0],o=T.respond(a.id,t);return o.map(x=>x.chg&&[x.chg.mode,x.chg.lines.map(l=>[l.name,l.qty])])}",M)
    if not r[0] or r[1] or len(L)!=1 or [x[1] for x in sorted(L[0][1],key=lambda x:x[1])]!=[2,3]: bad.append(('several lines',M,L))
    L=pg.evaluate("(t)=>{const T=window.__T,a=T.A.filter(a=>a.pour>0)[0],o=T.respond(a.id,t);return o.map(x=>x.chg&&[x.chg.mode,x.chg.lines.length])}","Opus One 2015 x 1 sold\nOyster Bay Sauvignon Blanc x 2 received")
    if L!=[['sub',1],['add',1]]: bad.append(('sold and received together',L))
    for t in REPORT:
        r=run(t)
        if r[0]: bad.append(('should NOT be stock change',t,r))
    assert not bad, bad
    print('typed sold rule OK')

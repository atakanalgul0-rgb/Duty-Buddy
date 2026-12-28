# Run with the repo's index.html served on :8768. RULE: "Wine x 2 transfer" always asks FROM/TO outlet in a chat card; "x N add to stock" is always a stock add card.
from playwright.sync_api import sync_playwright
TR=["Moët & Chandon, Demi Sec, Ice Impérial x 2 transfer","Moët & Chandon, Demi Sec, Ice Impérial transfer","Moët & Chandon, Demi Sec, Ice Impérial 2 transfer","transfer 2 Moët & Chandon, Demi Sec, Ice Impérial","Moet Chandon Demi Sec Ice Imperial x 3 transfer from Restaurant to Nobu by the Beach"]
ADD=["Moët & Chandon, Demi Sec, Ice Impérial x 3 add to stock","Moët & Chandon, Demi Sec, Ice Impérial x 3 add","Moët & Chandon, Demi Sec, Ice Impérial x 3 received","add 3 Moët & Chandon, Demi Sec, Ice Impérial to stock"]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':400,'height':800}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    def run(t):
        return pg.evaluate("""(t)=>{const T=window.__T;const a=T.A.filter(a=>a.pour>0)[0];const c=T.getS().chats[a.id];
          if(!c.inv.some(x=>/Demi Sec/.test(x.name)))c.inv.push({id:'m1',code:'555',name:'Moët & Chandon, Demi Sec, Ice Impérial',qty:4,open:0,size:750,type:'Sparkling'});
          const o=T.respond(a.id,t);return [!!(o[0]&&o[0].trf),!!(o[0]&&o[0].chg),o[0]&&o[0].trf?JSON.stringify([o[0].trf.qty,o[0].trf.from,o[0].trf.to]):'']}""",t)
    bad=[]
    for t in TR:
        r=run(t)
        if not r[0]: bad.append(('should be transfer card',t,r))
    for t in ADD:
        r=run(t)
        if not r[1]: bad.append(('should be add card',t,r))
    print(run(TR[-1]))
    assert not bad, bad
    # full flow in the UI: transfer card -> choose outlets -> save -> record exists in Omar
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    pg.evaluate("""()=>{const T=window.__T;const a=T.A.filter(a=>a.pour>0)[0];T.openChat(a.id);const c=T.getS().chats[a.id];
      T.push(a.id,Object.assign({from:'bot'},T.respond(a.id,'Moët & Chandon, Demi Sec, Ice Impérial x 2 transfer')[0]));T.openChat(a.id)}""")
    pg.wait_for_timeout(600)
    sels=pg.locator('select[aria-label^="FROM"], select[aria-label^="TO"]'); print('outlet selects',sels.count())
    sels.nth(0).select_option('Restaurant'); sels.nth(1).select_option('Nobu by the Beach')
    pg.evaluate("()=>[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Save transfer').pop().click()"); pg.wait_for_timeout(500)
    rec=pg.evaluate("()=>{const t=window.__T.getS().chats.omar.tr;return t&&t.list&&JSON.stringify([t.list[0].from,t.list[0].to,t.list[0].lines[0].qty,t.list[0].lines[0].code])}")
    print(rec); assert rec and 'Restaurant' in rec and 'Nobu by the Beach' in rec, rec
    print('transfer + add-to-stock rules OK',errs)

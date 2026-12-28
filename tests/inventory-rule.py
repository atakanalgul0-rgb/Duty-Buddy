# Run with the repo's index.html served on :8768.
# RULE: stock (inventory) changes only through sold, add to stock, transfer (Restaurant in/out) and Excel import.
# Cellar shelves never change stock; "+" beyond the stock is refused with a "Problem" message.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':420,'height':860}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    # 1. shelf count never changes stock, even when asked to
    r=pg.evaluate("""()=>{const T=window.__T;const c=T.getS().chats.sofia;const r=T.celStore(c);
      const it=c.inv.filter(i=>i.qty>0)[0]; const before=it.qty;
      const sh=r.units[0].sh[0]; sh.w.push({id:'zz1',wid:it.id,n:it.name,q:before+50}); r.cnt.cq['zz1']=before+50; r.cnt.sd[sh.id]=1;
      T.celApply(c,r,true); return [before,it.qty]}""")
    assert r[0]==r[1], ('SHELF COUNT CHANGED STOCK',r)
    # 2. transfers: stock moves only for Restaurant / Restaurant Bar
    def tr(frm,to,q=2):
        return pg.evaluate("""([frm,to,q])=>{const T=window.__T;const c=T.getS().chats.sofia;const a=T.A.filter(a=>a.pour>0)[0];
          const m=T.respond(a.id,'Moët & Chandon, Demi Sec, Ice Impérial x '+q+' transfer')[0]; window.__wid=m.trf.wid; const it=c.inv.filter(i=>i.id===m.trf.wid)[0]; it.qty=10; it.open=0;
          T.openChat(a.id);T.push(a.id,Object.assign({from:'bot'},m));T.openChat(a.id);return a.id}""",[frm,to,q])
    def save(frm,to,q=2):
        tr(frm,to,q); pg.wait_for_timeout(500)
        pg.evaluate("""([frm,to])=>{const ec=[...document.querySelectorAll('.ec')].filter(e=>/FROM which outlet/.test(e.innerText)).pop();
          const ss=ec.querySelectorAll('select'); const f=[...ss].filter(s=>/FROM/.test(s.getAttribute('aria-label')))[0], t=[...ss].filter(s=>/^TO/.test(s.getAttribute('aria-label')))[0];
          f.value=frm; f.dispatchEvent(new Event('change')); t.value=to; t.dispatchEvent(new Event('change'));
          [...ec.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Save transfer')[0].click()}""",[frm,to]); pg.wait_for_timeout(500)
        return pg.evaluate("()=>{const c=window.__T.getS().chats.sofia;return c.inv.filter(i=>i.id===window.__wid)[0].qty}")
    res={}
    res['out']=save('Restaurant Bar','Ariana’s Persian Kitchen')
    res['in']=save('Ariana’s Persian Kitchen','Restaurant')
    res['other']=save('Nobu','Ariana’s Persian Kitchen')
    res['both']=save('Restaurant','Restaurant Bar')
    print(res)
    assert res=={'out':8,'in':12,'other':10,'both':10}, res
    # 3. manual stock edits are locked: typed "set stock", wine-page Count reason
    r=pg.evaluate("""()=>{const T=window.__T;const c=T.getS().chats.sofia;const a=T.A.filter(a=>a.pour>0)[0];
      const it=c.inv.filter(i=>i.qty>0)[0]; const b=it.qty;
      const m=T.respond(a.id,'change stock of '+it.name+' to '+(b+7)); return [b,it.qty,JSON.stringify(m).slice(0,200)]}""")
    assert r[0]==r[1], ('TYPED EDIT CHANGED STOCK',r)
    src=pg.evaluate("()=>document.documentElement.outerHTML.indexOf(\"['count','Count','set']\")")
    assert src<0, 'wine page still has a manual Count reason'
    print('inventory rule OK',errs)

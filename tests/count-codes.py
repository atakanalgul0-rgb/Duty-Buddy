# Run with the repo's index.html served on :8768.
# RULE: the stock code is the identity of a wine. Counting finds every stock wine, a hand-typed line is never lost silently,
# and two codes, two vintages or two bottle sizes are never taken for the same wine.
from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':390,'height':844}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6000)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    r=pg.evaluate("""()=>{const T=__T,c=T.getS().chats.sofia,o={};
      c.inv.push({id:'dp17',code:'200999017',name:'Dom Pérignon, Brut 2017',sheet:'CHAMPAGNE DOM PERIGNON BRUT 2017 750ML/EA',qty:6,open:0,size:750,type:'Sparkling',menu:false});
      const n0=c.inv.length, has=q=>T.celFind(c,q).some(i=>i.id==='dp17');
      o.find=['dom','dom p','dom per','Dom Pérignon 2017','200999017','2017','champagne 2017'].filter(q=>!has(q));
      o.miss=[]; c.inv.forEach(i=>{[i.name,i.sheet,i.code,i.name.split(/[ ,]+/).slice(0,2).join(' ')].forEach(q=>{if(q&&!T.celFind(c,q).includes(i))o.miss.push(q)})});
      // Excel: an unknown code is never put on a wine with a similar name; vintages stay apart
      const dp=c.inv.filter(i=>i.id==='dp17')[0]; c.inv.splice(c.inv.indexOf(dp),1);
      const P=T.stkParse(c,[['Stock code','Stock name','Counted'],['200999017','CHAMPAGNE DOM PERIGNON BLANC 2017 FRA 750ML/BT','6'],['','Dom Pérignon, Brut 2017','4'],[' 200106847.0 ','anything','3'],['200106847','again','9']]);
      o.xl=P.hit.map(h=>[h.it.code,h.n]); o.xmiss=P.miss.length;
      o.vint=0; o.size=0; o.self=0; c.inv.forEach(i=>{const m=i.name.match(/20\\d\\d/); if(m){const n=i.name.replace(m[0],String(+m[0]-7)); if(!c.inv.some(z=>z.name===n)&&T.celMatch(c,n)&&(T.celMatch(c,n).name.match(/20\\d\\d/)||[m[0]])[0]===m[0])o.vint++;} if(T.celMatch(c,i.name)!==i&&c.inv.filter(z=>z.name===i.name).length===1)o.self++; });
      // a delivery with a new code is not a sure match
      const bp=T.buildPlan(c,{type:'delivery',lines:[{code:'200999017',raw:'CHAMPAGNE DOM PERIGNON BRUT 2015 750ML',qty:6}]}).lines[0]; o.delivery=bp.strong;
      o.fm=T.findMatch(c,{name:c.inv[5].name,code:'299999999'}); c.inv.push(dp);
      const card=t=>{const x=T.respond('sofia',t)[0]; return x&&x.chg?x.chg.lines[0]:null};
      o.t17=(card('Dom Perignon Brut 2017 x 3 received')||{}).id; o.t16=(card('Dom Perignon Brut 2016 x 3 received')||{}).isNew;
      // a confirmed card changes exactly the wine on the card, also without codes and with near-identical names
      const mk=(id,n)=>{c.inv.push({id:id,code:'',name:n,qty:5,open:0,size:750,type:'Red',menu:false});};
      mk('x1','Test & Sons Estate and Hill'); mk('x2','Test & Sons Estate and Hill Reserve'); mk('x3','Test & Sons Estate and Hill Reserve 2019');
      const b0=c.inv.map(i=>[i.id,i.qty]); ['x1','x2','x3'].forEach((id,k)=>{const w=c.inv.filter(i=>i.id===id)[0]; T.applyChg('sofia',{from:'bot',chg:{mode:k==1?'add':'sub',done:0,why:k==1?'':'sold',lines:[{id:id,code:'',name:w.name,qty:k+1,gl:false,k:'ok'}]}});});
      o.card=['x1','x2','x3'].map(id=>c.inv.filter(i=>i.id===id)[0].qty); o.others=c.inv.filter(i=>!/^x/.test(i.id)&&(b0.filter(z=>z[0]===i.id)[0]||[])[1]!==i.qty).length; o.len=c.inv.length-n0;
      // full count: every wine on several shelves, shuffled; each code gets its own total
      const R=T.celStore(c); R.units.forEach(u=>u.sh.forEach(h=>h.w=[])); R.mc=null; const e=R.units.filter(u=>u.b==='e');
      c.inv.forEach((i,k)=>{e[k%8].sh[(k>>3)%5].w.push({id:'s'+k,wid:i.id,n:i.name,q:null}); if(k%3==0)e[(k+1)%8].sh[0].w.push({id:'t'+k,wid:i.id,n:i.name,q:null});});
      const mc=T.mcStore(R), exp={}; let v=1; T.mcUnits(R).forEach(mu=>mc.lists[mu.key].forEach(x=>{x.q=v; exp[x.wid]=(exp[x.wid]||0)+v; v=v%17+1;})); e.forEach(u=>u.sh.forEach(h=>h.w.reverse())); T.mcStore(R);
      mc.lists[T.mcUnits(R)[0].key].push({id:'zz',wid:'',n:'Dom Perignon 2017',q:9,man:true});
      o.unl=T.cnPlan(c,R,null).unl; o.linked=T.cnLink(c,R,'dom perignon 2017',dp); o.unl2=T.cnPlan(c,R,null).unl.length; exp.dp17+=9;
      const codes=JSON.stringify(c.inv.map(i=>[i.id,i.code,i.name])); T.cnRecs(c,R,T.cnFinish(c,R)).forEach(x=>{R.mc.rc.a[x.it.id]={ok:1,f:x.f}}); T.cnUseStock(c,R);   // rule 62: every difference confirmed in the recount
      o.wrong=c.inv.filter(i=>Math.abs(i.qty-exp[i.id])>.001).length; o.codes=codes===JSON.stringify(c.inv.map(i=>[i.id,i.code,i.name])); return o}""")
    print(json.dumps(r,ensure_ascii=False))
    assert not r['find'] and not r['miss'], (r['find'],r['miss'][:5])
    assert r['xl']==[['200106847',3]] and r['xmiss']==3, r['xl']
    assert r['vint']==0 and r['self']==0 and r['delivery'] is False and r['fm'] is None, r
    assert r['t17']=='dp17' and r['t16'] is True, r
    assert r['card']==[4,7,2] and r['others']==0 and r['len']==3, r
    assert r['unl']==[{'n':'Dom Perignon 2017','q':9}] and r['linked']==1 and r['unl2']==0 and r['wrong']==0 and r['codes'], r
    # on the screen
    key=pg.evaluate("()=>{const T=__T,R=T.celStore(T.getS().chats.sofia); const l=T.mcStore(R).lists.e1; R.mc.fin=null; l.push({id:'hh',wid:'',n:'Hand Typed Wine',q:2,man:true}); return 'e1'}")
    pg.evaluate("location.hash='sofia-counting-ce1'"); pg.wait_for_timeout(700)
    pg.locator('button:visible',has_text='+ Add wine').first.click(); pg.locator('input[placeholder^="Menu name"]').fill('dom p'); pg.wait_for_timeout(200)
    assert pg.locator('#celPickOut [data-wid=dp17]').is_visible() and 'Code 200999017' in pg.locator('#celPickOut [data-wid=dp17]').inner_text()
    pg.screenshot(path='/tmp/cc1.png')
    pg.locator('input[placeholder^="Menu name"]').fill('zzqq'); pg.wait_for_timeout(200); assert 'Nothing found' in pg.locator('#celPickOut').inner_text()
    pg.get_by_text('Not in your stock? Type the name by hand').click(); pg.locator('input[aria-label="Wine name typed by hand"]').fill('Dom Perignon Vintage 2017'); pg.get_by_text('Add as typed').click(); pg.wait_for_timeout(200)
    assert pg.locator('#celPickSure [data-wid=dp17]').is_visible(); pg.screenshot(path='/tmp/cc2.png'); pg.locator('.mmbox button',has_text='Close').last.click()
    pg.evaluate("location.hash='sofia-counting'"); pg.wait_for_timeout(600); assert 'Not linked to a stock code' in pg.locator('#cnCheck').inner_text(); pg.locator('#cnCheck').scroll_into_view_if_needed(); pg.screenshot(path='/tmp/cc3.png')
    pg.locator('#cnStock button').first.click(); pg.wait_for_timeout(300); assert pg.locator('[data-unl="Hand Typed Wine"]').is_visible(); pg.screenshot(path='/tmp/cc4.png')
    assert not errs, errs
    print('count-codes OK'); b.close()

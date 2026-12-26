# Run with the repo's index.html served on :8768.
# RULE 59 (step 1 of "Stock codes and counting", Sidekick 200):
#  - a count photo with the same code on two lines adds them (2 + 3 = 5) and says so on the card;
#  - a code and a name that do not belong together are never decided by the app: the line asks, nothing is saved before;
#  - Dom Perignon 2015 = 200001002 and 2017 = 200001001 (the 1002 / 1001 of BUILD.md) with the same menu name stay apart (photo, Excel, Add stock list);
#  - on the real stock list a correct code + name line is never flagged.
from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':390,'height':844}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6000)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    r=pg.evaluate("""()=>{const T=__T,S=T.getS(),c=S.chats.sofia,o={};
      // real stock list: no correct line is flagged
      o.fp=[]; c.inv.filter(i=>i.code).forEach(i=>{[i.sheet,i.name,(i.sheet||i.name).split(/\\s+/).slice(0,3).join(' ')].forEach(n=>{if(n&&T.nameDiffers(n,i))o.fp.push([i.code,n])})});
      c.inv.push({id:'dp15',code:'200001002',name:'Dom Pérignon',sheet:'CHAMPAGNE DOM PERIGNON BRUT 2015 750ML/EA',qty:2,open:0,size:750,type:'Sparkling',menu:true});
      c.inv.push({id:'dp17',code:'200001001',name:'Dom Pérignon',sheet:'CHAMPAGNE DOM PERIGNON BRUT 2017 750ML/EA',qty:9,open:0,size:750,type:'Sparkling',menu:true});
      o.ok15=T.nameDiffers('CHAMPAGNE DOM PERIGNON BRUT 2015 750ML/EA',c.inv.filter(i=>i.id==='dp15')[0]);
      o.cross=T.nameDiffers('CHAMPAGNE DOM PERIGNON BRUT 2015 750ML/EA',c.inv.filter(i=>i.id==='dp17')[0]);
      o.size=T.nameDiffers('DOM PERIGNON BRUT 2017 1500ML',c.inv.filter(i=>i.id==='dp17')[0]);
      // photo plan: 1001 twice (2 + 2), 1002 once (7), and a paper line with code 1001 but the 2015 name
      const pl=T.buildPlan(c,{type:'count',lines:[{code:'200001001',raw:'CHAMPAGNE DOM PERIGNON BRUT 2017 750ML/EA',qty:2},{code:'200001002',raw:'CHAMPAGNE DOM PERIGNON BRUT 2015 750ML/EA',qty:7},{code:'200001001',raw:'CHAMPAGNE DOM PERIGNON BRUT 2017 750ML/EA',qty:2}]});
      o.planW=pl.lines.map(l=>l.wid); o.dupes=T.cntDupes(pl.lines);
      const bad=T.buildPlan(c,{type:'count',lines:[{code:'200001001',raw:'CHAMPAGNE DOM PERIGNON BRUT 2015 750ML/EA',qty:3}]}).lines[0];
      o.bad={wid:bad.wid,clash:!!bad.clash,own:bad.clash&&bad.clash.own,name:bad.clash&&bad.clash.name,first:bad.cands[0]};
      // Excel count: code and name that differ are listed, never matched
      const P=T.stkParse(c,[['Stock code','Stock name','Counted'],['200001001','CHAMPAGNE DOM PERIGNON BRUT 2017 750ML/EA','4'],['200001002','CHAMPAGNE DOM PERIGNON BRUT 2015 750ML/EA','7']]);
      o.xl=P.hit.map(h=>[h.it.id,h.n]);
      const Q=T.stkParse(c,[['Stock code','Stock name','Counted'],['200001001','CHAMPAGNE DOM PERIGNON BRUT 2015 750ML/EA','4']]);
      o.xlBad=[Q.hit.length,(Q.clash||[]).length];
      // Add stock list (pasted sheet): the clash line asks, and Yes to all never answers it
      const sr=T.stockRowsP(c,'200001001\\tCHAMPAGNE DOM PERIGNON BRUT 2015 750ML/EA\\t3\\n200001002\\tCHAMPAGNE DOM PERIGNON BRUT 2015 750ML/EA\\t7',{},false).rows;
      o.paste=sr.map(x=>[x.st,!!x.clash,x.ch&&x.ch.id,x.cands[0]&&x.cands[0].id]);
      return o}""")
    print(json.dumps(r,ensure_ascii=False))
    assert not r['fp'], ('correct lines flagged', r['fp'][:5])
    assert r['ok15'] is False and r['cross'] is True and r['size'] is True, r
    assert r['planW']==['dp17','dp15','dp17'], r['planW']
    assert len(r['dupes'])==1 and r['dupes'][0]['t']==4 and r['dupes'][0]['q']==[2,2], r['dupes']
    assert r['bad']['wid'] is None and r['bad']['clash'] and r['bad']['own']=='dp17' and r['bad']['name']=='dp15', r['bad']
    assert r['xl']==[['dp17',4],['dp15',7]] and r['xlBad']==[0,1], r
    assert r['paste'][0][:3]==['check',True,None] and r['paste'][0][3]=='dp17' and r['paste'][1][:3]==['ok',False,'dp15'], r['paste']

    # --- on the card: the count photo plan in the chat ---
    def post(lines):
        pg.evaluate("""(L)=>{const T=__T,c=T.getS().chats.sofia; const pl=T.buildPlan(c,{type:'count',lines:L});
          c.msgs.push({id:'pt'+Date.now(),from:'bot',text:'I read the count.',plan:pl,ts:Date.now()}); T.save&&T.save(); location.hash='sofia'; }""",lines)
        pg.wait_for_timeout(900); pg.evaluate("location.hash='team'"); pg.wait_for_timeout(300); pg.evaluate("location.hash='sofia'"); pg.wait_for_timeout(900)
        pg.locator('button:visible',has_text='Let me check').last.click(); pg.wait_for_timeout(600)
    post([{'code':'200106847','raw':'CHAMPAGNE DOM PERIGNON BLANC FRA 750ML/BT','qty':2},{'code':'200106847','raw':'CHAMPAGNE DOM PERIGNON BLANC FRA 750ML/BT','qty':3}])
    dup=pg.locator('#printOv .cntdup').last
    assert dup.is_visible(), 'sum note on the card'
    assert '200106847 is on 2 lines: 2 + 3 = 5' in dup.inner_text(), dup.inner_text()
    dup.scroll_into_view_if_needed(); pg.screenshot(path='/tmp/sum-card.png')
    pg.locator('#printOv button',has_text='Save count').last.click(); pg.wait_for_timeout(500)
    P=pg.evaluate("()=>{const c=__T.getS().chats.sofia; return c.countPend&&c.countPend.rows.map(r=>[r.code,r.q])}")
    assert P==[['200106847',5]], P
    assert pg.evaluate("()=>{const m=__T.getS().chats.sofia.msgs; return m[m.length-1].text}").find('2 + 3 = 5')>-1
    pg.evaluate("()=>{__T.getS().chats.sofia.countPend=null}")

    post([{'code':'200001001','raw':'CHAMPAGNE DOM PERIGNON BRUT 2015 750ML/EA','qty':3}])
    w=pg.locator('#printOv [data-clash]').last
    assert w.is_visible() and 'Code and name differ' in w.inner_text(), 'clash shown'
    w.scroll_into_view_if_needed(); pg.screenshot(path='/tmp/clash-card.png')
    q0=pg.evaluate("()=>JSON.stringify(__T.getS().chats.sofia.inv.map(i=>[i.id,i.qty]))")
    pg.locator('#printOv button',has_text='Save count').last.click(); pg.wait_for_timeout(400)
    assert pg.evaluate("()=>__T.getS().chats.sofia.countPend")is None, 'nothing saved before the answer'
    assert pg.evaluate("()=>JSON.stringify(__T.getS().chats.sofia.inv.map(i=>[i.id,i.qty]))")==q0
    pg.locator('#printOv select.cgs').last.select_option('dp15'); pg.locator('#printOv button',has_text='Save count').last.click(); pg.wait_for_timeout(400)
    P=pg.evaluate("()=>{const c=__T.getS().chats.sofia; return c.countPend&&c.countPend.rows.map(r=>[r.wid,r.q])}")
    assert P==[['dp15',3]], P
    assert not errs, errs
    print('count-codes-sum OK'); b.close()

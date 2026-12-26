# Run with the repo's index.html served on :8768.
# RULE 79 (step 7 of "Stock codes and counting", Sidekick 207): every manager with a stock counts with the own data.
#  - BUILD test 12: tests 1 (codes never mix), 7 (not counted is asked), 8 (recount replaces), 9 (unknown, glasses) for James, Marco and Elena,
#    with a code that also exists at Sofia: nothing of Sofia moves;
#  - "All items" until there is a location; own locations; an item in no location is never forgotten; a typed number goes along;
#  - own unit and decimals (2.5 portions); glasses only where the item is poured by the glass; Excel out and in; closing loses nothing.
import sys
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright
SHOT=sys.argv[1] if len(sys.argv)>1 else None
def run(who):
  with sync_playwright() as p:
      b=p.chromium.launch(); pg=b.new_page(viewport={'width':390,'height':844}); pg.route("**/fonts.*/**",lambda r:r.abort())
      errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
      pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}")
      pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6500)
      X=pg.evaluate("""()=>{const S=__T.getS(), x=S.chats.sofia.inv.find(i=>i.code&&i.qty>0), t=Date.now();
        for(const m of ['james','marco','elena']){const c=S.chats[m]; c.cellar=null; c.log=[]; c.waste=[]; if(c.stk)c.stk.hist=[];
          const mk=(k,code,sheet,name,qty,o)=>Object.assign({id:m+k,code,sheet,name,qty,open:0,pour:0,src:null,type:'Other',glass:false,menu:true,size:750,price:'100',gprice:'',cost:40},o||{});
          c.inv=[mk(1,String(x.code),'STOCK NAME 2017 KG/EA','Dom Same',5),mk(2,'1002','STOCK NAME 2015 KG/EA','Dom Same',7),mk(3,'1003','CC THIRD','Third',6),mk(4,'1004','DD FOURTH','Fourth',4,m==='james'?{glass:true,price:'1000',gprice:'200',cost:300,type:'Red'}:{}),mk(5,'','Fifth','Fifth',2.5,{nmAuto:true}),mk(6,'1006','FF SIXTH','Sixth',0)];
          c.waste=[{id:m+'w',ts:t-9e4,date:'2026-01-01',name:'Dom Same',sid:m+1,code:String(x.code),qty:1,unit:'bottle',why:'expired',take:false}];}
        delete S.chats.elena.inv[2].type; __T.save(); return String(x.code)}""")
      sof=lambda: pg.evaluate("()=>{const c=__T.getS().chats.sofia; return JSON.stringify([c.inv.map(i=>[i.id,i.code,i.qty,i.open||0]),c.cellar||null,c.stk||null,c.log||[],c.waste||[]])}")
      s0=sof()
      def go(h): pg.evaluate("location.hash='sofia'"); pg.wait_for_timeout(200); pg.evaluate("(h)=>{location.hash=h}",h); pg.wait_for_timeout(500)
      def fab(l): pg.evaluate("()=>{const f=document.getElementById('pfab'); if(!f.classList.contains('on'))f.click();}"); pg.wait_for_timeout(450); pg.evaluate("(l)=>[...document.querySelectorAll('.pfi')].filter(b=>b.innerText.trim()===l)[0].click()",l); pg.wait_for_timeout(350)
      def st(m): return pg.evaluate("(m)=>__T.getS().chats[m].inv.map(i=>[i.id.slice(m.length),i.qty,i.open||0])",m)
      def line(m,k): return pg.locator('#modPg input[aria-label^="Counted number"]').nth(k)
      def ids(m,u): return pg.evaluate("([m,u])=>{const r=__T.cntStore(__T.getS().chats[m]); return r.mc.lists[r.units.find(x=>x.title===u).id].map(x=>[x.wid.slice(m.length),x.q])}",[m,u])
      def typ(m,u,d):
          go(m+'-counting-c'+pg.evaluate("([m,u])=>__T.cntStore(__T.getS().chats[m]).units.find(x=>x.title===u).id",[m,u]))
          L=[x[0] for x in ids(m,u)]
          for k,v in d.items(): line(m,L.index(k)).fill(str(v))
          pg.wait_for_timeout(500)
      def place(name,ks,m):
          go(m+'-counting'); fab('Add location'); pg.fill('#cnLocN',name); pg.click('#cnLocOk'); pg.wait_for_timeout(450); assert 'counting-cl' in pg.url
          pg.click('#cnAddItems'); pg.wait_for_timeout(250)
          for k in ks: pg.check('[data-tick="%s"]'%(m+k))
          if SHOT and m=='james' and len(ks)>2: pg.screenshot(path=SHOT+'step7-tick.png')
          pg.click('#cnTickOk'); pg.wait_for_timeout(400)
      for m in (who,):
          q0=st(m); go(m+'-info'); pg.wait_for_timeout(300); assert 'Counting' in pg.inner_text('#infoPg' if pg.locator('#infoPg').count() else 'body')
          go(m+'-counting'); t=pg.inner_text('#modPg'); assert 'All items' in t and 'EuroCave' not in t and '0 of 6' in t and 'wine' not in t.lower(), t
          if SHOT and m=='marco': pg.wait_for_timeout(3000); pg.screenshot(path=SHOT+'step7-all.png')
          # a number typed under All items goes along
          typ(m,'All items',{'3':2}); place('Main bar',['1','2','3','4'],m); assert dict(ids(m,'Main bar'))=={'1':None,'2':None,'3':2,'4':None}, ids(m,'Main bar')
          assert sorted(x[0] for x in ids(m,'Not in a location'))==['5','6']
          place('Fridge 1',['2','1'],m)
          go(m+'-counting'); fab('Add location'); pg.fill('#cnLocN','main BAR'); pg.click('#cnLocOk'); pg.wait_for_timeout(200); assert 'already a location' in pg.inner_text('#toast'); pg.keyboard.press('Escape'); pg.evaluate("()=>document.querySelectorAll('.mmov').forEach(x=>x.remove())")
          # test 1: 4 on the first code, 7 on 1002, same menu name, two places, mixed order
          typ(m,'Fridge 1',{'2':3,'1':1}); typ(m,'Main bar',{'2':4,'1':3,'3':'','4':3.6 if m=='james' else 3.5})
          if SHOT and m=='james': pg.wait_for_timeout(500); pg.screenshot(path=SHOT+'step7-bar.png')
          go(m+'-counting'); t=pg.inner_text('#modPg'); assert 'Main bar' in t and 'Fridge 1' in t and 'Not in a location' in t, t
          if SHOT and m=='james': pg.screenshot(path=SHOT+'step7-home.png')
          a=pg.evaluate("(m)=>{const c=__T.getS().chats[m]; const W=__T.cnAnalyze(c,__T.cntStore(c)).W; return [1,2,4].map(k=>W[m+k].q)}",m); assert a==[4,7,3.6 if m=='james' else 3.5], a
          # finish, closed in the middle, recount
          pg.locator('#cnStock button',has_text='I finished the count').click(); pg.wait_for_timeout(400); pg.locator('.mmbox button',has_text='Finish').first.click(); pg.wait_for_timeout(500); assert st(m)==q0
          go(m+'-counting-rec'); rc=lambda k: pg.locator('[data-rc="%s"]'%(m+k)); assert pg.locator('[data-rc]').count()==4 and rc('6').count()==0 and rc('2').count()==0
          assert 'You did not count this. Is it 0?' in rc('3').inner_text() and 'In no location' not in rc('5').inner_text()
          pg.click('#cnRcUse'); pg.wait_for_timeout(250); assert pg.locator('.mmbox').count()==0 and st(m)==q0, 'no answer, no stock'
          rc('3').locator('button').click(); rc('1').locator('button').click()
          if m=='marco': pg.wait_for_timeout(1600); pg.reload(); pg.wait_for_timeout(6500); go(m+'-counting-rec'); assert '2 of 4 answered' in pg.inner_text('#cnRcN')
          rc('5').locator('input').fill('2.25'); rc('4').locator('button').click()
          if SHOT and m=='marco': pg.screenshot(path=SHOT+'step7-recount.png')
          pg.click('#cnRcUse'); pg.wait_for_timeout(400); pg.locator('.mmbox button',has_text='Use as stock').click(); pg.wait_for_timeout(800); assert m+'-counting-res' in pg.url
          assert st(m)==[['1',4,0],['2',7,0],['3',0,0],['4',3,3] if m=='james' else ['4',3.5,0],['5',2.25,0],['6',0,0]], st(m)
          # test 9: 1 short and 1 expired = nothing unknown; glasses only at the bar
          r=pg.evaluate("(m)=>{const c=__T.getS().chats[m], s=c.cellar.own.mc.reps[0]; return [s.mr.miss.map(x=>[x.id.slice(m.length),x.u,x.price,x.cost]),s.mr.waste.map(x=>x.u),__T.mrHtml(c,s)]}",m); un={'james':'bottle','marco':'portion','elena':'item'}[m]
          assert r[0]==[['3','6 '+un+'s',600,240],['4','2 glasses',400,120] if m=='james' else ['4','0.5 '+un+'s',50,20],['5','0.25 '+un+'s',25,10]], r[0]
          assert r[1]==['1 '+un] and m.capitalize() in r[2] and 'Dom Same' not in r[2], r[1:]
          if SHOT and m=='james': pg.locator('#cnMr').scroll_into_view_if_needed(); pg.screenshot(path=SHOT+'step7-report.png')
          # test 8: a new count, first 4 then recount 5 = 5, never 9
          go(m+'-counting'); fab('Start new count'); pg.locator('.mmbox button',has_text='Clear numbers').click(); pg.wait_for_timeout(400)
          typ(m,'Main bar',{'1':2,'2':7,'3':0,'4':3.6 if m=='james' else 3.5}); typ(m,'Fridge 1',{'1':1,'2':0}); typ(m,'Not in a location',{'5':2.25,'6':0})
          go(m+'-counting'); pg.locator('#cnStock button',has_text='I finished the count').click(); pg.wait_for_timeout(600); go(m+'-counting-rec'); assert pg.locator('[data-rc]').count()==1; rc('1').locator('input').fill('5'); assert 'First count 3, recount 5' in rc('1').inner_text()
          pg.click('#cnRcUse'); pg.wait_for_timeout(400); pg.locator('.mmbox button',has_text='Use as stock').click(); pg.wait_for_timeout(700); assert st(m)[0]==['1',5,0], st(m)
          # Excel: out and in, one number
          go(m+'-counting'); fab('Start new count'); pg.locator('.mmbox button',has_text='Clear numbers').click(); pg.wait_for_timeout(300)
          R=pg.evaluate("(m)=>{const c=__T.getS().chats[m]; return __T.mcRows(c,__T.cntStore(c))[0].rows}",m); assert len(R)==8 and R[-1][1]==('TOTAL BOTTLES' if m=='james' else 'TOTAL'), R
          with pg.expect_file_chooser() as f: fab('Import')
          f.value.set_files({'name':'c.csv','mimeType':'text/csv','buffer':('Stock code,Stock name,Count\n%s,STOCK NAME 2017 KG/EA,3\n1002,STOCK NAME 2015 KG/EA,8\n,TOTAL,11'%X).encode()}); pg.wait_for_timeout(700); assert m+'-counting-xl' in pg.url and pg.locator('[data-xp]').count()==0
          pg.click('#cnXlRec'); pg.wait_for_timeout(500); a=pg.evaluate("(m)=>{const c=__T.getS().chats[m]; const W=__T.cnAnalyze(c,__T.cntStore(c)).W; return [1,2].map(k=>W[m+k].q)}",m); assert a==[3,8], a
          # remove a location: its items are not forgotten
          go(m+'-counting-c'+pg.evaluate("(m)=>__T.cntStore(__T.getS().chats[m]).units[0].id",m)); fab('Remove location'); pg.locator('.mmbox button',has_text='Remove').click(); pg.wait_for_timeout(400)
          assert sorted(x[0] for x in ids(m,'Not in a location'))==['3','4','5','6'], ids(m,'Not in a location')
          assert sof()==s0, 'Sofia moved'
      pg.wait_for_timeout(1500); z=pg.evaluate("()=>['james','marco','elena'].map(m=>JSON.stringify(__T.getS().chats[m].inv.map(i=>i.qty)))"); pg.reload(); pg.wait_for_timeout(6000)
      assert z==pg.evaluate("()=>['james','marco','elena'].map(m=>JSON.stringify(__T.getS().chats[m].inv.map(i=>i.qty)))") and len(pg.evaluate("(m)=>__T.getS().chats[m].cellar.own.mc.reps.filter(r=>r.mr)",who))==2
      # Leo has a stock too; Omar, Hana and the General Manager have none
      go('leo-counting'); assert 'All items' in pg.inner_text('#modPg')
      for m in ('omar','hana','admin'): go(m+'-counting'); assert 'All items' not in pg.inner_text('#modPg') or not pg.locator('#modPg').is_visible(), m
      assert not errs, errs; b.close(); return who
if __name__=='__main__':
  with ProcessPoolExecutor(3) as ex: print('every manager OK',list(ex.map(run,('james','marco','elena'))))

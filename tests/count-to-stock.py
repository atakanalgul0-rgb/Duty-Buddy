# Run: python3 -m http.server 8768 in repo root, then python3 tests/count-to-stock.py
# Rule 52 + 62: a finished count becomes the stock only after the recount is answered and the confirm. Later sales are kept.
import sys
from playwright.sync_api import sync_playwright
SHOT=sys.argv[1] if len(sys.argv)>1 else None
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':412,'height':900}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.add_init_script("""(function(){var D=Date,off=(function(){var n=new D(),t=new D(n);t.setHours(18,30,0,0);return t-n;})(); function F(){var a=[].slice.call(arguments); return a.length?new (Function.prototype.bind.apply(D,[null].concat(a)))():new D(D.now()+off);} F.prototype=D.prototype; F.now=function(){return D.now()+off;}; F.parse=D.parse; F.UTC=D.UTC; window.Date=F;})();""")   # always 18:30, the test also runs at night
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(7000)
    # w0..w7 on shelf A, w1 also on shelf B; w6 never counted, w7 stays off the shelves
    pg.evaluate("""()=>{const T=window.__T,c=T.getS().chats.sofia,r=T.celStore(c),us=r.units.filter(u=>u.b==='e'); r.units.forEach(x=>x.sh.forEach(h=>{h.w=[]})); r.mc=null; c.log=[];
      const its=c.inv.filter(i=>i.code&&i.type==='Red').slice(0,8); its.forEach(i=>{i.qty=10;i.open=0;delete i.gml;delete i.pmax;i.size=750}); window.__I=its.map(i=>i.id);
      its.slice(0,7).forEach((i,k)=>us[0].sh[0].w.push({id:'a'+k,wid:i.id,n:i.name,q:1})); us[1].sh[0].w.push({id:'b1',wid:its[1].id,n:its[1].name,q:1}); us[1].sh[0].w.push({id:'b5',wid:its[5].id,n:its[5].name,q:1}); window.__U=[us[0].id,us[1].id]; location.hash='sofia-counting-c'+us[0].id}""")
    pg.wait_for_timeout(900)
    def lst(u,v): pg.evaluate("([u,v])=>{const L=window.__T.getS().chats.sofia.cellar.mc.lists; const k=Object.keys(L).filter(k=>k===window.__U[u]||L[k].some(x=>x.wid===window.__I[u?5:0]&&(u||1)))[0]; L[window.__U[u]].forEach(x=>{const i=window.__I.indexOf(x.wid); if(v[i]!=null)x.q=v[i];})}",[u,v])
    q=lambda: pg.evaluate("()=>window.__I.map(i=>{const w=window.__T.getS().chats.sofia.inv.find(x=>x.id===i);return [w.qty,w.open||0]})")
    def say(t):      # typed in Sofia's chat like a person, then Save on the card
        pg.evaluate("()=>{location.hash='sofia'}"); pg.wait_for_timeout(600); n=pg.locator('.msgs button').count(); pg.fill('#text',t); pg.evaluate("()=>document.querySelector('button.send').click()"); pg.wait_for_timeout(3000)
        l=pg.evaluate("()=>[...document.querySelectorAll('.ec button, .msg button')].filter(b=>b.offsetParent).slice(-6).map(b=>b.innerText.trim())"); say.l=l
        pg.evaluate("()=>{const b=[...document.querySelectorAll('.ec button, .msg button')].filter(b=>b.offsetParent&&/^✓ /.test(b.innerText.trim())).pop(); if(b)b.click()}"); pg.wait_for_timeout(2500)
    name=lambda i: pg.evaluate("(i)=>window.__T.getS().chats.sofia.inv.find(x=>x.id===window.__I[i]).code",i)
    def go(h): pg.evaluate("()=>{location.hash=''}"); pg.wait_for_timeout(250); pg.evaluate("(h)=>{location.hash=h}",h); pg.wait_for_timeout(700)
    def press(t): pg.evaluate("(t)=>{const b=[...document.querySelectorAll('.mmbox button, #cnStock button')].filter(b=>b.innerText.trim()===t); b[0].click()}",t); pg.wait_for_timeout(700)
    def answer():   # recount: confirm every line; a not counted one gets its old number typed
        go('sofia-counting-rec')
        pg.evaluate('''()=>[...document.querySelectorAll('#modPg [data-rc]')].forEach(d=>{const b=d.querySelector('button[aria-pressed]'),i=d.querySelector('input'); if(b.getAttribute('aria-pressed')==='true'||i.value)return;
          if(b.innerText.trim()==='It is correct')b.click(); else {i.value=/Stock ([\\d.]+\\d|\\d)/.exec(d.innerText)[1]; i.dispatchEvent(new Event('input',{bubbles:true}))}})''')
        pg.wait_for_timeout(600)
    lst(0,[8,4,12,10,2.4,3,None,None]); lst(1,[None,5])        # w1 = 4+5, w5 counted in one place only
    go('sofia-counting'); s0=q(); assert all(x==[10,0] for x in s0),s0
    if SHOT: pg.evaluate("document.getElementById('cnStock').scrollIntoView({block:'end'})"); pg.screenshot(path=SHOT+'cs1.png')
    # 2 finished earlier by Matching (report only), sales typed afterwards, then used as stock
    pg.evaluate("()=>{const f=document.getElementById('pfab'); if(!f.classList.contains('on'))f.click();}"); pg.wait_for_timeout(500)
    pg.evaluate("()=>[...document.querySelectorAll('.pfi')].filter(b=>b.innerText.trim()==='Matching')[0].click()"); pg.wait_for_timeout(400); press('Finish'); assert q()==s0,'Matching changed stock'
    press('Use as stock'); assert 'sofia-counting-rec' in pg.url and q()==s0,'use as stock must wait for the recount'
    answer(); go('sofia-counting-res'); press('Use as stock'); t=pg.inner_text('.mmbox'); print(t); assert '3 go down, 1 go up, 0 go to 0' in t,t; press('Not yet'); assert q()==s0; go('sofia-counting-res')
    assert 'not changed yet' in pg.inner_text('#modPg')
    say('sold 2 '+name(0)); say(name(2)+' x 3 add to stock'); say('sold 2 glasses '+name(3)); pg.wait_for_timeout(200)
    print('after moves',q(),say.l); assert q()[0]==[8,0] and q()[2]==[13,0] and q()[3]==[9,3],q()
    pg.evaluate("()=>{const c=window.__T.getS().chats.sofia,w=c.inv.find(x=>x.id===window.__I[1]); w.qty-=1; c.log.push({id:'old',date:'2020-01-01',ts:Date.now(),kind:'out',lines:[{code:w.code,name:w.name,qty:1}]})}")   # an old day typed in late
    go('sofia-counting-res'); press('Use as stock'); t=pg.inner_text('.mmbox'); assert 'typed after the count are kept (3 wines)' in t and '1 line. Not taken off again' in t,t; pg.evaluate("()=>[...document.querySelectorAll('.mmbox button')].find(b=>b.innerText.trim()==='Use as stock').click()"); pg.wait_for_timeout(700)
    want=[[6,0],[9,0],[15,0],[9,3],[2,2],[10,0],[10,0],[10,0]]; got=q(); print('stock',got); assert got==want,got
    t=pg.inner_text('#modPg'); assert 'This count is your stock' in t and 'Update the stock again' not in t,t
    if SHOT: pg.evaluate("document.getElementById('cnStock').scrollIntoView({block:'end'})"); pg.screenshot(path=SHOT+'cs3.png')
    R="()=>{const c=window.__T.getS().chats.sofia,m=c.cellar.mc,s=m.reps[m.reps.length-1];return {n:m.reps.length,under:s.under.map(x=>[x.e,x.q]),over:s.over.map(x=>[x.e,x.q]),ap:!!s.ap,h:c.stk.hist.length,cur:c.stk.cur,log:c.log.length,row:c.stk.hist[0].rows.find(x=>x[0]===window.__I[4])}}"
    r=pg.evaluate(R); print(r); assert r['n']==1 and r['h']==1 and r['ap'] and not r['cur'] and sorted(r['under'])==[[10,2.4],[10,8],[10,9]] and r['over']==[[10,12]],r
    # 3 selling continues from the new stock; a correction of the count does not count the sales twice
    say('sold 1 '+name(0)); assert q()[0]==[5,0]
    lst(0,[None,None,None,None,3]); go('sofia-counting'); assert 'Recount' in pg.inner_text('#cnStock'); answer(); go('sofia-counting'); press('Update the stock again'); pg.evaluate("()=>[...document.querySelectorAll('.mmbox button')].find(b=>b.innerText.trim()==='Use as stock').click()"); pg.wait_for_timeout(700)
    want[0]=[5,0]; want[4]=[3,0]; assert q()==want,q(); r=pg.evaluate(R); assert r['n']==1 and r['h']==1 and r['row'][1]==10 and [10,3] in r['under'],r
    # 4 next month: old count is closed
    pg.evaluate("()=>{const m=window.__T.getS().chats.sofia.cellar.mc,s=m.reps[0];s.ft-=20*864e5;s.t-=20*864e5;m.fin=s.t}"); go('sofia-counting'); assert pg.locator('#cnStock button').count()==0
    assert not errs,errs; print('OK count-to-stock'); b.close()

# Run with the repo's index.html served on :8768.
# RULE: a change is added to the newer copy, never written over it. Two or three phones on the cloud, two windows on one device and a full
# phone storage must not lose a sale, a delivery, a count, a message or a booking, and must not count one twice.
from playwright.sync_api import sync_playwright
import json,re,os,sys
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cloud-sync.py')).read(); exec(src[:src.index('with sync_playwright()')])
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    def page(ctx):
        pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(3000)
        pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}"); return pg
    def phone(cloud=True):
        ctx=b.new_context(viewport={'width':393,'height':852}); ctx.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}"); ctx.route("**/fonts.*/**",lambda r:r.abort())
        ctx.route('**/*.supabase.co/**',handler); return ctx,page(ctx)
    ctx,A=phone()
    # ---- 1. the joining itself, 3000 random cases: bottles + glasses always add up, both ways round give the same, nothing doubled
    r=A.evaluate("""()=>{const T=__T,o={bad:[],n:0}; const base0=T.serial().chats.sofia; const cl=x=>JSON.parse(JSON.stringify(x)); const c0=cl(base0); c0.msgs=c0.msgs.slice(-3); c0.kb=null; c0.mm=null; c0.sheets=[]; c0.micros={}; c0.costBook=null; c0.log=[]; c0.waste=[]; c0.cellar=null;
      const pool=c0.inv.filter(i=>i.qty>3).slice(0,12); c0.inv=pool; let seed=7; const R=n=>{seed=(seed*48271)%2147483647;return Math.floor(seed/2147483647*n)};
      const G=i=>T.glassesPer(c0,i);
      const act=(c,who,k)=>{const i=c.inv[R(c.inv.length)],g=G(i); const t=R(3); let d=0; if(t===0&&i.qty>=1){i.qty-=1;d=-g}else if(t===1){let tot=i.qty*g+i.open; if(tot>=1){tot-=1; i.qty=Math.floor(tot/g+1e-9); i.open=Math.round(tot-i.qty*g); d=-1}}else {i.qty+=2;d=2*g} if(d){c.log.push({id:who+k,ts:1e12+R(1e6),kind:d<0?'out':'in',lines:[{name:i.name,qty:t===2?2:1,...(t===1?{gl:1}:{})}]}); c.msgs.push({from:'me',ts:2e12+R(1e9),text:who+k});} return [i.id,d]};
      for(let n=0;n<3000;n++){const B=cl(c0); B.inv.forEach(i=>{i.open=R(G(i)); i.qty=4+R(9)}); const l=cl(B),r=cl(B),D={}; for(const [c,w] of [[l,'L'],[r,'R']])for(let k=0;k<R(4);k++){const [id,d]=act(c,w,k); D[id]=(D[id]||0)+d;}
        if(l.inv.some((z,q)=>z.qty!==B.inv[q].qty&&z.qty===r.inv[q].qty&&z.open===r.inv[q].open))o.same=(o.same||0)+1; const m1=T.mgMerge('sofia',B,l,r),m2=T.mgMerge('sofia',B,r,l); o.n++;
        for(const m of [m1,m2]){B.inv.forEach(i=>{const x=m.inv.filter(z=>z.id===i.id)[0]; const w=i.qty*G(i)+i.open+(D[i.id]||0), h=x.qty*G(i)+(x.open||0); if(Math.abs(w-h)>1e-6||x.open<0||x.qty<0)o.bad.push([i.name,i.qty,i.open,w,h])});
          const ids=m.log.map(z=>z.id); if(new Set(ids).size!==ids.length||ids.length!==l.log.length+r.log.length)o.bad.push('log'); const tx=m.msgs.map(z=>z.text); if(l.msgs.concat(r.msgs).some(z=>tx.indexOf(z.text)<0)||m.inv.length!==B.inv.length)o.bad.push('msgs'); if(m.inv.some((z,i)=>z.id!==B.inv[i].id))o.bad.push('order');}}
      // the same count made the stock on two devices is one count, and a count next to a sale takes the sale off
      const B2=cl(c0), l2=cl(B2), r2=cl(B2); const k0=B2.inv[0]; k0.qty=10;k0.open=0; [l2,r2].forEach(z=>{z.inv[0].open=0;z.inv[0].qty=8}); o.cnt1=T.mgMerge('sofia',B2,l2,r2).inv[0].qty; r2.inv[0].qty=9; r2.log.push({id:'q',ts:1,kind:'out',lines:[{name:k0.name,qty:1}]}); o.cnt2=T.mgMerge('sofia',B2,l2,r2).inv[0].qty;
      // two transfers with one number
      const o1=cl(T.serial().chats.omar), o2=cl(o1), o3=cl(o1); [o1,o2,o3].forEach(z=>z.tr={n:4,list:[]}); o2.tr={n:5,list:[{id:'a',no:5,ts:1,lines:[]}]}; o3.tr={n:5,list:[{id:'b',no:5,ts:2,lines:[]}]}; const tr=T.mgMerge('omar',o1,o2,o3).tr; o.tr=[tr.n,tr.list.map(z=>z.no).sort()];
      // other lists: a count on two phones, a wine moved on a shelf, one booking changed while the other adds one, deleting
      const f=cl(base0), X=cl(f), Y=cl(f); const L=c=>c.cellar.mc.lists.e1, w=f.cellar&&f.cellar.mc?1:0; o.mc=w;
      f.rsv={list:[{id:'b1',name:'A',pax:2},{id:'b2',name:'B',pax:4}]}; const x=cl(f), y=cl(f); x.rsv.list[0].pax=3; y.rsv.list[0].table='12'; y.rsv.list.push({id:'b3',name:'C',pax:2}); x.rsv.list.splice(1,1);
      x.inv.push({id:'nx',code:'299111222',name:'New one',qty:6,open:0,size:750,type:'Red'}); y.inv.push({id:'ny',code:'299111222',name:'New one',qty:2,open:0,size:750,type:'Red'}); y.rem=[{id:'z',w:'ny'}];
      const m=T.mgMerge('sofia',f,x,y); o.rsv=m.rsv.list; o.nw=m.inv.filter(i=>i.code==='299111222').map(i=>[i.qty,m.rem[0].w===i.id]); o.said=m.msgs[m.msgs.length-1].text; return o}""")
    assert r['n']==3000 and not r['bad'],r['bad'][:5]
    assert r['same']>50 and r['cnt1']==8 and r['cnt2']==7 and r['tr']==[6,[5,6]],(r.get('same'),r['cnt1'],r['cnt2'],r['tr'])
    assert r['rsv']==[{'id':'b1','name':'A','pax':3,'table':'12'},{'id':'b3','name':'C','pax':2}],r['rsv']
    assert r['nw']==[[8,True]] and 'one line with both amounts' in r['said'],r
    # ---- 2. two windows on one device
    W=page(ctx); I="(k)=>__T.getS().chats.sofia.inv.filter(i=>i.qty>5&&i.code).slice(0,3).map(i=>[i.code,i.qty])"; st=A.evaluate(I); q=lambda pg,c:pg.evaluate("k=>__T.getS().chats.sofia.inv.filter(i=>i.code===k)[0].qty",c)
    def sell(pg,code,n=1):
        pg.evaluate("location.hash='sofia'"); pg.wait_for_timeout(500); pg.fill('#text',f'{code} x {n} sold'); pg.click('button.send'); pg.wait_for_timeout(2600); pg.locator('#chatView button:visible').filter(has_text='Confirm sold').last.click(); pg.wait_for_timeout(700)
    sell(A,st[0][0]); assert q(W,st[0][0])==st[0][1]-1,'the other window did not hear it'
    sell(W,st[1][0]); sell(A,st[1][0],2); sell(W,st[2][0]); sell(A,st[0][0])
    W.close(); A.reload(); A.wait_for_timeout(3000); assert [q(A,s[0]) for s in st]==[st[0][1]-2,st[1][1]-3,st[2][1]-1],[q(A,s[0]) for s in st]
    # ---- 3. three phones on the cloud, one of them without internet
    def sync(*P):
        for x in P: x.evaluate("__T.cloudSync(true)"); x.wait_for_timeout(1300)
    for x in (A,): x.evaluate("__T.cloudSignIn('a@b.c','password1')"); x.wait_for_timeout(3000)
    cb,B=phone(); cc,C=phone()
    for x in (B,C): x.evaluate("__T.cloudSignIn('a@b.c','password1')"); x.wait_for_timeout(3000)
    st=A.evaluate(I); c0,c1,c2=[s[0] for s in st]; assert all(q(x,c0)==st[0][1] for x in (B,C))
    cc.set_offline(True); sell(C,c0); sell(C,c1,2)
    sell(A,c0); sell(B,c0); sell(B,c2)                      # the same wine on three phones
    if '-v' in sys.argv: print('sold',[(n,[q(x,k) for k in (c0,c1,c2)]) for n,x in (('A',A),('B',B),('C',C))],'cloud',[ [i['qty'] for i in json.loads(DB['chats']['sofia']['data']['json'])['inv'] if i.get('code')==k][0] for k in (c0,c1,c2)])
    sync(A,B,A); cc.set_offline(False); sync(C,A,B,C,A,B)
    want=[st[0][1]-3,st[1][1]-2,st[2][1]-1]
    for n,x in (('A',A),('B',B),('C',C)): assert [q(x,k) for k in (c0,c1,c2)]==want,(n,[q(x,k) for k in (c0,c1,c2)],want)
    lg=[x.evaluate("()=>__T.getS().chats.sofia.log.map(e=>e.id).sort()") for x in (A,B,C)]; assert lg[0]==lg[1]==lg[2] and len(set(lg[0]))==len(lg[0]),'sales lines differ'
    rv=[x.evaluate("()=>__T.getS().chats.sofia.rev") for x in (A,B,C)]; assert len(set(rv))==1 and DB['chats']['sofia']['rev']==rv[0],rv
    # both write in the same moment: the database lets one through, the other joins and tries again
    A.evaluate("k=>{const c=__T.getS().chats.sofia; c.inv.filter(i=>i.code===k)[0].qty-=1; c.log.push({id:'z'+Math.random(),ts:Date.now(),date:'2026-12-25',kind:'out',lines:[{code:k,name:'',qty:1}]}); __T.save()}",c1); B.evaluate("k=>{const c=__T.getS().chats.sofia; c.inv.filter(i=>i.code===k)[0].qty-=1; c.log.push({id:'z'+Math.random(),ts:Date.now(),date:'2026-12-25',kind:'out',lines:[{code:k,name:'',qty:1}]}); __T.save()}",c1)
    A.evaluate("()=>{__T.cloudSync(true)}"); B.evaluate("()=>{__T.cloudSync(true)}"); A.wait_for_timeout(2500); sync(A,B,C,A)
    assert [q(x,c1) for x in (A,B,C)]==[want[1]-2]*3,[q(x,c1) for x in (A,B,C)]
    # the second memory of a phone was cleaned: its sale is still added to the cloud copy
    sell(A,c1); sync(A); B.evaluate("()=>new Promise(k=>{const q=indexedDB.deleteDatabase('dutybuddy-extra');q.onsuccess=q.onerror=q.onblocked=()=>k()})"); cb.set_offline(False)
    B.evaluate("()=>{const c=__T.getS().chats.sofia; c.rev=c.rev}"); want[1]-=2; sell(B,c1); sync(B,A,B); want[1]-=2
    assert [q(x,c1) for x in (A,B)]==[want[1]]*2,('cleaned memory',[q(x,c1) for x in (A,B)],want)
    # a count typed on one phone while the other sells, with the count page open: the typed number stays, also in the page
    A.evaluate("location.hash='sofia-counting-ce1'"); A.wait_for_timeout(900); bx=A.locator('#modPg input[aria-label^="Counted number"]').first; nm=bx.get_attribute('aria-label'); bx.fill('9'); A.wait_for_timeout(100)
    sell(B,c2); sync(B); A.wait_for_timeout(700); sync(A); bx2=A.locator('#modPg input[aria-label^="Counted number"]').nth(1); bx2.fill('4'); A.wait_for_timeout(900); sync(A,B)
    cnt="()=>{const c=__T.getS().chats.sofia; return c.cellar.mc.lists.e1.slice(0,2).map(x=>x.q)}"; assert A.evaluate(cnt)==[9,4] and B.evaluate(cnt)==[9,4],(A.evaluate(cnt),B.evaluate(cnt))
    assert B.evaluate("()=>{const l=__T.getS().chats.sofia.cellar.mc.lists.e1; return l.length===new Set(l.map(x=>x.wid||x.n)).size||l.length}") in (True,) or A.evaluate("()=>__T.getS().chats.sofia.cellar.mc.lists.e1.length")==B.evaluate("()=>__T.getS().chats.sofia.cellar.mc.lists.e1.length")
    assert q(A,c2)==want[2]-1
    # the same card confirmed on two phones is said
    A.evaluate("location.hash='sofia'"); A.wait_for_timeout(400); A.fill('#text',f'{c0} x 1 sold'); A.click('button.send'); A.wait_for_timeout(2700); sync(A,B); B.evaluate("location.hash='sofia'"); B.wait_for_timeout(500)
    for x in (A,B): x.locator('#chatView button:visible').filter(has_text='Confirm sold').last.click(); x.wait_for_timeout(100)
    A.wait_for_timeout(600); sync(A,B,A); assert any('confirmed on two devices' in t for t in A.evaluate("()=>__T.getS().chats.sofia.msgs.map(m=>m.text)")),'double confirm not said'
    for x in (cb,cc): x.close()
    # ---- 4. the storage of the phone is full
    cd,D=phone(); st=D.evaluate(I); D.evaluate("()=>{let n=1<<20,i=0;while(n>10){try{localStorage.setItem('zz'+(i++),'x'.repeat(n))}catch(e){n=n>>1}}}")
    sell(D,st[0][0]); assert D.locator('#noSave').is_visible() and 'full' in D.locator('#noSave').inner_text(); D.screenshot(path='/tmp/nosave.png'); D.wait_for_timeout(500)
    D.close(); D=page(cd); D.wait_for_timeout(1500); assert q(D,st[0][0])==st[0][1]-1,'lost after a full storage'
    D.evaluate("()=>{Object.keys(localStorage).filter(k=>/^zz/.test(k)).forEach(k=>localStorage.removeItem(k)); __T.save()}"); D.wait_for_timeout(500); assert D.locator('#noSave').count()==0
    D.close(); D=page(cd); assert q(D,st[0][0])==st[0][1]-1,'taken twice or lost'
    assert not errs,errs
    print('no-lost-changes OK'); b.close()

# Rules 99, 101: 46 report papers in one design. They only read: no stock number, no record changes. Real numbers or a plain "nothing yet", never invented ones.
import sys,re,os,subprocess
from playwright.sync_api import sync_playwright
OUT=sys.argv[1] if len(sys.argv)>1 else ''
SEED="""()=>{const T=window.__T,S=T.getS(),c=S.chats.sofia,d=new Date(),iso=x=>{const y=new Date(x);return y.getFullYear()+'-'+('0'+(y.getMonth()+1)).slice(-2)+'-'+('0'+y.getDate()).slice(-2)},t=iso(d),W=c.inv.filter(i=>i.name).slice(0,6);
 W.forEach((i,k)=>{i.qty=10;i.price=String(100*(k+1));i.gprice='50';i.cost=30*(k+1);i.pmax=k?0:12;});
 const ln=(i,q,gl,why)=>({code:i.code||'',name:i.name,qty:q,gl:gl?1:0,why:why});
 c.log=[{id:'a',date:t,kind:'out',lines:[ln(W[0],2,0,'sold'),ln(W[1],3,0,'sold'),ln(W[2],4,1,'sold')]},{id:'b',date:t,kind:'in',po:'PO-77',lines:[ln(W[3],6,0,'in')]}];
 S.chats.victor.sales=[{id:'f',date:t,food:1200,bev:0,other:0,covers:20}]; S.chats.victor.costs=[{id:'k',date:t,cat:'Food cost',amount:360},{id:'l',date:t,cat:'Staff',amount:500}];
 c.waste=[{id:'w',ts:1,date:t,name:W[0].name,sid:W[0].id,code:W[0].code,qty:1,unit:'bottle',why:'corked',take:false}];
 S.chats.omar.sOrd=[{id:'o',ts:Date.now(),st:0,lines:[{id:W[4].id,name:W[4].name,q:7}]}];
 S.chats.omar.tr=Object.assign(S.chats.omar.tr||{},{list:[{id:'t',no:12,ts:Date.now(),from:'Restaurant',to:'Elements',by:'Omar',note:'',lines:[{code:W[5].code,stock:W[5].name,menu:'',qty:2,unit:'BT'}]}]});
 const R=S.chats.hana.rsv; if(R){R.date=t;R.list=[{id:'r1',time:'19:00',name:'Ms Hill',pax:2,table:'4',status:'booked',note:'ALLERGY: nuts'},{id:'r2',time:'20:00',name:'Mr Khan',pax:4,table:'7',status:'booked',note:''}];}
 c.cellar=c.cellar||{}; c.cellar.mc=Object.assign(c.cellar.mc||{lists:{}},{fin:5,reps:[{t:5,ts:5,date:t,pct:100,all:[{id:W[0].id,c:W[0].code||'',n:W[0].name,e:10,q:8},{id:W[1].id,c:W[1].code||'',n:W[1].name,e:10,q:11},{id:W[2].id,c:'',n:W[2].name,e:10,q:10}]}]});
 const m=new Date(d); m.setDate(m.getDate()-(m.getDay()+6)%7); S.chats.karim.staff=(S.chats.karim.staff||[]).concat([{id:'x1',name:'Ana Lopez',pos:'Waiter'},{id:'x2',name:'Ben Cole',pos:'Bartender'}]); S.chats.karim.rota={weeks:{[iso(m)]:{rows:[{sid:'x1',v:['O','M','OFF','O','SICK','','O']},{sid:'x2',v:['M','M','M','OFF','OFF','O','O']}]}}};
 S.chats.zara.events=[{id:'ev1',title:'Hill dinner',date:t,time:'20:00',host:'Ms Hill',pax:12,status:'confirmed',food:[{n:'Set menu',q:12,p:320}],drinks:[],deposit:0,paid:0,allergies:'1 guest, milk',place:'Table 21',notes:[],check:{0:1}}];
 S.chats.leo.guests=[{id:'g1',name:'Ms Hill',allergies:'Nuts',visits:[{date:t,pax:2,spend:400,table:'4'},{date:t,pax:2,spend:600,table:'4'}]}]; S.chats.chloe.svc=Object.assign(S.chats.chloe.svc||{},{notes:[{id:'n1',ts:Date.now(),text:'Ice machine is broken',seen:0}]}); S.chats.elena.lg={items:[{n:'NAPKIN',p:''}],reps:[{no:1,n:1,date:t,time:'10:00',outlet:'',lines:[{item:'NAPKIN',drop:'180',pick:'178'}]}],n:1};
 S.chats.sofia.orders=[{id:'o1',ts:Date.now(),lines:[{id:W[4].id,code:W[4].code,name:W[4].name,qty:7,got:2}]}]; c.rep=[{k:'push',name:'Duck salad',ts:1}]; c.log.unshift({id:'old',date:'2026-01-02',kind:'out',lines:[ln(W[5],1,0,'sold')]});
 window.__W=W.map(i=>i.name); return !!R}"""
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':393,'height':852},accept_downloads=True); c.add_init_script("window.__DB_TEST__=o=>{window.__T=Object.assign(window.__T||{},o)};localStorage.setItem('dutybuddy.tour','1')"); c.route('**/*supabase.co/**',lambda r:r.abort()); c.route('**/fonts.*/**',lambda r:r.abort())
    pg=c.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e))); pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(7000)
    pg.evaluate("()=>{location.hash='hana-bookings'}"); pg.wait_for_timeout(600); pg.evaluate(SEED)
    # the door: Reports tab, first row
    pg.evaluate("()=>{location.hash=''}"); pg.wait_for_timeout(400); pg.evaluate("()=>document.querySelector('#tabBar [data-t=reports]').click()"); pg.wait_for_selector('#papDoor'); pg.evaluate("()=>document.getElementById('papDoor').click()"); pg.wait_for_timeout(600)
    n=pg.locator('[data-pap]').count(); assert n==46,n
    if OUT: pg.screenshot(path=OUT+'rp_page.png'); 
    SNAP="()=>{const S=__T.getS();return JSON.stringify(Object.keys(S.chats).filter(k=>S.chats[k]).map(k=>[k,S.chats[k].inv,S.chats[k].log,S.chats[k].waste,S.chats[k].sales,S.chats[k].costs,S.chats[k].sOrd,(S.chats[k].cellar||{}).units,((S.chats[k].cellar||{}).mc||{}).reps]))}"
    before=pg.evaluate(SNAP)
    # the two that need Duty Table say so and open nothing
    for k in('voids','cash'):
        pg.evaluate("(k)=>document.querySelector('[data-pap='+k+']').click()",k); pg.wait_for_timeout(150); assert pg.evaluate("()=>document.getElementById('printOv').hidden"),k; assert 'Duty Table' in pg.inner_text(f'[data-pap={k}]')
    pk={x:'sofia' for x in('stock','count','moves','inout','low','slow','recount')}; dish=pg.evaluate("()=>{const m=__T.cmGet?__T.cmGet():null; return m&&m.items.filter(x=>x.t==='f')[0].id}")
    LOGO=False
    day=pg.evaluate("()=>{const y=new Date();return y.getFullYear()+'-'+('0'+(y.getMonth()+1)).slice(-2)+'-'+('0'+y.getDate()).slice(-2)}"); TX={}
    for k in pg.evaluate("()=>__T.PAPERS.filter(p=>!p.wait).map(p=>p.k)"):
        r=pg.evaluate("([k,d,i])=>__T.papOpen(k,d,i)",[k,day,dish if k=='dish' else 'ev1' if k=='event' else 'chloe:open' if k=='check' else pk.get(k,'')]); assert r,k
        if r.get('no'): print('nothing yet:',k,r['no']); TX[k]=''; continue
        pg.wait_for_timeout(350); f=pg.frame_locator('#printOv iframe').locator('body'); h=' | '.join(f.locator('text').all_text_contents()); np=f.locator('svg.pg').count(); assert np>=1 and h.count('Printed')==np and f.locator('.lg').count()==np and h.count('Duty Buddy')==np,(k,np); assert not re.search(r'\b(Sofia|James|Marco|Chloe|Victor)\b',h.split('Dishes come')[0]),(k,'the name of an assistant is on the paper')
        assert not re.search(r'NaN|undefined|\[object|Infinity',h),(k,re.findall(r'.{30}(?:NaN|undefined|\[object|Infinity).{20}',h)[:3])
        if OUT and k in('sales','stock','resv'): pg.screenshot(path=OUT+f'rp_{k}.png')
        with pg.expect_download() as dl: pg.click('#printOv .pbar button:has-text("Save PDF")')
        fn=(OUT or '/tmp/')+f'rep_{k}.pdf'; dl.value.save_as(fn); t=subprocess.run(['pdftotext','-layout',fn,'-'],capture_output=True,text=True).stdout; TX[k]=t; assert 'Page 1 of' in t and 'Duty Buddy' in t,(k,t[:200])
        assert not LOGO or 'jpeg' in subprocess.run(['pdfimages','-list',fn],capture_output=True,text=True).stdout,(k,'no company logo in the PDF')
        pg.evaluate("()=>[...document.querySelectorAll('#printOv .pbar button')].filter(b=>b.textContent==='Close')[0].click()")
    # numbers: 2x100 + 3x200 + 4 glasses x50 = 1000 beverage, 1200 food
    assert '2,200' in TX['sales'] and '1,200' in TX['sales'] and '1,000' in TX['sales'],TX['sales']
    assert re.search(r'Total\s+5\s+4\s+1,000',TX['items']),TX['items']
    assert re.search(r'Profit before tax\s+1,340',TX['pl']),TX['pl']
    assert 'Report ID' in TX['trans'] and 'TR-0012' in TX['trans'] and 'Elements' in TX['trans'] and 'Requester' in TX['trans'] and 'Due Date' in TX['trans'] and re.search(r'Total\s+2\.00',TX['trans']),TX['trans']
    assert 'PO-77' in TX['deliv'] and re.search(r'Total\s+6',TX['deliv']); assert re.search(r'Total\s+7',TX['order']),TX['order']
    assert 'Corked' in TX['waste'] and re.search(r'Total\s+30',TX['waste']); assert 'Ms Hill' in TX['resv'] and re.search(r'Total\s+6',TX['resv'])
    assert re.search(r'Missing at cost',TX['count']) and re.search(r'\b60\b',TX['count']),TX['count']
    assert re.search(r'Working days',TX['hours']) and 'Ana Lopez' in TX['rota'] and 'Ben Cole' in TX['hours'],TX['hours']
    assert 'Owner and Finance only' in TX['sales'] and 'Owner and Finance only' not in TX['resv']+TX['trans']+TX['check']
    import json; A,B=json.loads(before),json.loads(pg.evaluate(SNAP)); NM=['','stock','log','wastage','sales','costs','orders','shelves','counts']
    for x,y in zip(A,B):
        for i in range(1,9): assert x[i]==y[i],('a report changed',x[0],NM[i],[(a,b) for a,b in zip(re.findall(r'\{[^{}]*\}',json.dumps(x[i])),re.findall(r'\{[^{}]*\}',json.dumps(y[i]))) if a!=b][:3])
    assert len(A)==len(B)
    # rule 102: every page is the same template, no bars, no line is lost, the same sizes everywhere
    N=__import__('collections').Counter(re.findall(r'^\s*(2\d{8})\s',TX['stock'],re.M)); codes=pg.evaluate("()=>__T.getS().chats.sofia.inv.filter(i=>i.name&&/^2\\d{8}$/.test(i.code||'')).map(i=>i.code)"); assert sum(N.values())==len(codes),(sum(N.values()),len(codes))
    g=pg.evaluate("""()=>{let row=n=>'<table><tr><th>No.</th><th>What</th></tr>'+Array.from({length:n},(_,i)=>'<tr><td>'+(i+1)+'</td><td>Line</td></tr>').join('')+'</table><div class="sg"><span>Checked by: name, signature, date</span></div>'; const P=n=>__T.docLay('Test',row(n),{sub:'x'}).pages.map(p=>p.op.filter(a=>a.o==='t'&&a.t==='Line').length); let n=1; while(P(n).length===1)n++; const z=new Set(); __T.docLay('Test',row(40),{}).pages.forEach(p=>p.op.forEach(a=>a.o==='t'&&z.add(a.z))); const D=__T.docLay('Test',row(n),{}).pages; return {fit:n-1,over:P(n),big:P(3*n),z:[...z].sort(),sg:D.map(p=>p.op.filter(a=>a.t==='Checked by').length),ti:D.map(p=>p.op.filter(a=>a.t==='Test').length),low:Math.min(...D.map(p=>Math.min(...p.op.filter(a=>a.t==='Line').map(a=>a.y))))}}""")
    assert g['over']==[g['fit'],1] and sum(g['big'])==3*(g['fit']+1) and max(g['big'])==g['fit'] and g['sg']==[1,1] and g['ti']==[1,1] and g['low']>100 and set(g['z'])<={8.2,10,12,16},g
    # an empty day says so and prints nothing
    r=pg.evaluate("()=>__T.papOpen('sales','2020-01-05','')"); assert 'No sales' in r['no'] and pg.evaluate("()=>document.getElementById('printOv').hidden")
    # no other logo in any report
    s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','index.html'),encoding='utf8').read(); m=re.search(r'function printDoc\(.*?\n\}\n',s,re.S).group(0); assert 'LOGO_' not in m
    assert not er,er; print('reports ok')

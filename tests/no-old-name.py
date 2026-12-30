# RULE 100: the old name of the restaurant, its logos and the hotel brand are nowhere. Data that still holds the name is read as "Restaurant".
# 1. no file of the project holds it  2. a phone full of old data: every page, every window behind a button, every paper and every file is clean  3. stock, wine names and amounts stay the same
import re,os,sys,json,io,zipfile,subprocess
from playwright.sync_api import sync_playwright
L='Li'+'ng'; OLD=L+' '+L; H='Atl'+'antis'; RX=re.compile('(?i)l(ing)[ _-]?l\\1|atl'+'antis'); ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def files():
    bad=[]
    for f in subprocess.run(['git','ls-files','-co','--exclude-standard'],cwd=ROOT,capture_output=True,text=True).stdout.split('\n'):
        p=os.path.join(ROOT,f)
        if not f or not os.path.isfile(p): continue
        d=open(p,'rb').read(); T=[d.decode('utf8','ignore')]
        if f.endswith('.xlsx'): z=zipfile.ZipFile(io.BytesIO(d)); T=[z.read(n).decode('utf8','ignore') for n in z.namelist()]
        if f.endswith('.pdf'):
            try: T=[subprocess.run(['pdftotext',p,'-'],capture_output=True,text=True).stdout]
            except FileNotFoundError: T=[]
        for t in T:
            t=re.sub(r'base64,[A-Za-z0-9+/=]+','',t); m=RX.search(t)
            if m: bad.append((f,t[max(0,m.start()-40):m.end()+40]))
    return bad
b=files(); assert not b,('the old name is in a file',b[:5])
# the only pictures inside the page are the two db signs: a logo of a brand would be a third one
pic=re.findall(r'data:image/(?:png|jpeg|webp|gif);base64,[A-Za-z0-9+/=]{800,}',open(ROOT+'/index.html',encoding='utf8').read()); assert len(pic)==2 and all(len(x)<8000 for x in pic),[len(x) for x in pic]
# everything that can be read on the screen: text, inputs, labels, papers in frames, pictures of the old logo
SEE="""()=>{const o=[document.title],W=d=>{const w=d.createTreeWalker(d.body,NodeFilter.SHOW_ELEMENT|NodeFilter.SHOW_TEXT,{acceptNode:n=>n.nodeType===1&&/^(SCRIPT|STYLE)$/.test(n.tagName)?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT}); let e; while(e=w.nextNode()){if(e.nodeType===3){o.push(e.data);continue;} for(const a of ['aria-label','title','placeholder','alt'])if(e.hasAttribute(a))o.push(e.getAttribute(a)); if(typeof e.value==='string')o.push(e.value); if(e.tagName==='IFRAME')try{if(e.contentDocument&&e.contentDocument.body)W(e.contentDocument)}catch(x){}}}; W(document); const s=o.join('\\n'), i=s.search(/l(ing)[ _-]?l\\1|atl[a]ntis/i); return i<0?null:s.slice(Math.max(0,i-70),i+70)}"""
with sync_playwright() as p:
    B=p.chromium.launch(); c=B.new_context(viewport={'width':393,'height':852},accept_downloads=True); c.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort())
    c.add_init_script("window.__DB_TEST__=t=>{window.__T=Object.assign(window.__T||{},t)};localStorage.setItem('dutybuddy.tour','1');window.print=()=>{}")
    pg=c.new_page(); er=[]; pg.on('pageerror',lambda e:er.append((e.stack or str(e))[:330])); pg.on('dialog',lambda d:d.dismiss())
    def boot(): pg.goto('http://localhost:8768/index.html'); pg.wait_for_function('window.__T'); pg.wait_for_timeout(6800)
    def go(h,t=350): pg.evaluate("h=>{location.hash=h}",h); pg.wait_for_timeout(t)
    boot(); go('omar-transfers'); go('elena-rota'); go('marco-chefmenu'); go('hana-bookings'); go('zara-evmenu'); pg.evaluate("()=>__T.save()"); pg.wait_for_timeout(1500)
    KEEP="()=>{const S=__T.getS();return JSON.stringify(Object.keys(S.chats).map(k=>[k,(S.chats[k].inv||[]).map(i=>[i.code,i.qty,i.open,i.cost,i.price])]))}"
    keep=pg.evaluate(KEEP)
    # an old phone: the name in messages, transfers, outlets, bookings, rota, dishes, staff, notes, waste, orders, events, changes
    pg.evaluate("""([N,H])=>{const k='dutybuddy.v2',s=JSON.parse(localStorage.getItem(k)),C=s.chats,ts=Date.now(),d=new Date(),iso=d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);
      for(const id in C){const c=C[id]; c.msgs=(c.msgs||[]).concat([{from:'bot',text:'Welcome to '+N+' and '+N.toUpperCase()+' Bar',ts:ts},{from:'me',text:N.replace(' ','')+' opens at 7',ts:ts},{from:'bot',text:'Line one\\n'+N+'\\u2019s bar',ts:ts}]); c.instr=N+' style';
        if(id!=='team'){c.rep=[{k:'86',name:N+' Slaw',ts:ts}]; c.waste=[{id:'w'+id,ts:ts,date:iso,name:N+' Martini',qty:1,unit:'glass',why:'spilled',take:false,note:N}];}}
      const o=C.omar; o.tr=Object.assign(o.tr||{},{v:3,outlets:[{n:N,g:H+' The Royal',no:'7001'},{n:N+' Bar',g:H+' The Royal'},{n:'Nobu',g:H+' The Palm'},{n:'Main Store',g:'Central'}],n:2,list:[{id:'t1',no:1,ts:ts,from:N,to:'Nobu',by:'Omar',note:'for '+N,lines:[{code:'1',stock:'Wine',menu:'',qty:2,unit:'BT'}]},{id:'t2',no:2,ts:ts,from:'Nobu',to:N+' Bar',by:'Omar',note:'',lines:[{code:'1',stock:'Wine',menu:'',qty:1,unit:'BT'}]}]});
      C.karim.staff=[{id:'x1',name:'Ana Lopez',pos:'Waiter',note:N,email:'ana@'+N.replace(' ','').toLowerCase()+'.example'}]; const m=new Date(d); m.setDate(m.getDate()-(m.getDay()+6)%7); const mo=m.getFullYear()+'-'+('0'+(m.getMonth()+1)).slice(-2)+'-'+('0'+m.getDate()).slice(-2);
      for(const id in C)if(C[id].rota)C[id].rota={weeks:{[mo]:{rows:[{sid:'x1',g:'FOH',v:['12:00|'+N+' Prep','M','S:'+N,'O','OFF','','O']}]}},outlets:[N,'Nobu'],cur:mo};
      C.hana.rsv={date:iso,tables:[],buf:15,durs:[90,120,120,150],list:[{id:'r1',time:'20:00',name:'Ms Hill',pax:2,table:'',status:'booked',note:N+' regular'}]};
      const cm=C.marco.cmenu; if(cm&&cm.items)cm.items.filter(x=>x.t==='f').slice(0,2).forEach((x,i)=>{x.n=N+(i?' Omakase Sushi Set':' Dessert Platter')});
      C.zara.events=[{id:'e1',name:N+' party',title:N+' party',date:iso,time:'20:00',pax:20,notes:[],check:{},status:'ok',place:N}]; if(C.leo)C.leo.guests=[{id:'g1',name:'Ms Hill',note:'loves '+N,visits:[]}];
      localStorage.setItem(k,JSON.stringify(s)); localStorage.setItem('dutybuddy.old',JSON.stringify(s)); window.__STOP=1;
      const ck=Object.keys(localStorage).find(x=>/chg|changes/i.test(x)&&/"e":/.test(localStorage.getItem(x)||'')); if(ck){const L=JSON.parse(localStorage.getItem(ck)); L.e.push([ts,'sofia','x',N+' Martini','qty','1','2','typed '+N,0,0,0]); localStorage.setItem(ck,JSON.stringify(L));} }""",[OLD,H])
    old=pg.evaluate("()=>localStorage.getItem('dutybuddy.old')"); assert RX.search(old)
    c.add_init_script("if(!sessionStorage.getItem('o')&&localStorage.getItem('dutybuddy.old')){sessionStorage.setItem('o','1');localStorage.setItem('dutybuddy.v2',localStorage.getItem('dutybuddy.old'));localStorage.removeItem('dutybuddy.old')}")
    boot(); S=pg.evaluate("()=>JSON.stringify(__T.getS())"); left=[m.group(0) for m in re.finditer(r'.{30}(?i:l(ing)[ _-]?l\1).{30}',S)]
    assert left and all('ana@' in x for x in left),('only the e-mail address stays',left[:4]); assert 'Welcome to Restaurant and RESTAURANT Bar' in S and '"Omakase Sushi Set"' in S and '"Dessert Platter"' in S
    assert pg.evaluate(KEEP)==keep,'stock changed'
    pg.evaluate("()=>{__T.getS().chats.karim.staff[0].email='ana@example.ae';__T.save()}")
    IDS=pg.evaluate("()=>Object.keys(__T.getS().chats)"); assert 'atl'+'antis the' not in pg.evaluate("()=>JSON.stringify(__T.getS())").lower(); SUB=re.search(r"\(staff\|events\|[a-z|]+\)",open(ROOT+'/index.html',encoding='utf8').read()).group(0)[1:-1].split('|')
    FULL='--all' in sys.argv; HOME=json.loads(pg.evaluate("()=>JSON.stringify(Object.fromEntries(Object.entries(__T.MODBTN||{}).flatMap(([k,v])=>v.map(x=>[x[1],k]))))")) # the short run opens every page once, at the manager it belongs to; --all opens it at every manager (15 minutes)
    R=['']+IDS+[f'{i}-{x}' for i in IDS for x in('info','stock','reports')]+['sofia-glass','sofia-wines','sofia-off','sofia-lib','sofia-wrep','sofia-prep','sofia-crep','james-recipes','hana-seating','omar-transfers-outlets','omar-transfers-t1','elena-rota','sofia-counting-ce1','sofia-cellar-p1','sofia-cellar-e1s1']+[f'{i}-{x}' for x in SUB for i in IDS if i!='team' and (FULL or HOME.get(x,'sofia')==i)]
    import time; T0=time.time(); say=lambda *a:print(int(time.time()-T0),*a,flush=True) if '-v' in sys.argv else None
    n=0; pages=[]; seen=set()
    for h in R:
        go(h,130); x=pg.evaluate(SEE); assert not x,('page',h,x); n+=1
        a=pg.evaluate("()=>location.hash.slice(1)")
        if a==h and h not in seen: seen.add(h); pages.append(h)
    say('pages done')
    # typed: the old name is understood, the answer says Restaurant; stock moves as before
    w=pg.evaluate("()=>{const i=__T.getS().chats.sofia.inv.filter(x=>x.code&&x.qty>4)[0];return [i.code,i.qty]}"); go('sofia',400); pg.fill('#text',f'{w[0]} x 2 transfer from {OLD} to Nobu'); pg.click('.send'); pg.wait_for_timeout(2500)
    m=pg.evaluate("()=>__T.getS().chats.sofia.msgs.filter(m=>m.trf).slice(-1)[0].trf"); assert m['from']=='Restaurant' and m['to']=='Nobu',m; assert not pg.evaluate(SEE)
    assert pg.evaluate("()=>[__T.noOld('Wine to Nobu restaurant'),__T.trfOutMatch('Nobu restaurant'),__T.trfOutMatch('restaurant'),__T.trfOutMatch('the restaurant bar')]")==['Wine to Nobu restaurant','Nobu','Restaurant','Restaurant Bar']
    # every button that opens something, on every page: tap, look, close
    CLR="()=>{[...document.body.children].forEach(n=>{if(!['app','pfab','toast','dbSplash'].includes(n.id)&&n.tagName!=='SCRIPT'&&n.tagName!=='STYLE'&&getComputedStyle(n).position==='fixed'){if(n.id)n.hidden=true;else n.remove()}})}"
    NO=re.compile(r'(?i)delete|remove|clear|reset|sign|cloud|restore|send|reload|refresh|check now|update|new restaurant|record|mic|photo|camera|scan|import|load|save$|finish|switch|^×$|^✕$')
    k=0; deep=[h for h in pages if h in('', 'team') or h.split('-')[0] in('sofia','omar','marco','elena','hana','zara','karim','leo','victor','chloe','james','admin','lina')]
    if not FULL: deep=[h for h in deep if h in('','sofia','marco') or h.endswith('-info') or (h.count('-') and not h.endswith(('-stock','-reports'))) or h in('sofia-stock','james-stock','admin-reports')]
    for h in deep:
        say(h,k)
        go(h,150); T=pg.evaluate("()=>[...document.querySelectorAll('#app button,#pfab,.pfi,#modPg select')].map((b,i)=>[i,(b.textContent||b.getAttribute('aria-label')||'').trim().slice(0,40),!!b.offsetWidth])"); did=set()
        for i,t,v in T:
            if not v or not t or t in did or NO.search(t) or len(did)>(14 if FULL else 9): continue
            did.add(t); say('  ',h,t); pg.evaluate("i=>{const b=[...document.querySelectorAll('#app button,#pfab,.pfi,#modPg select')][i]; if(b)b.click()}",i); pg.wait_for_timeout(90); x=pg.evaluate(SEE); assert not x,('button',h,t,x); k+=1; pg.evaluate(CLR)
            if pg.evaluate("()=>location.hash.slice(1)")!=h: go(h,120)
    # settings, restaurants, papers
    go('',400); pg.evaluate("()=>document.querySelector('#tabBar [data-t=set]').click()"); pg.wait_for_timeout(400); rows=pg.evaluate("()=>[...document.querySelectorAll('#setPg button')].map((b,i)=>[i,b.innerText.trim().slice(0,30)])")
    for i,t in rows:
        if NO.search(t): continue
        pg.evaluate("i=>{const b=[...document.querySelectorAll('#setPg button')][i]; if(b)b.click()}",i); pg.wait_for_timeout(150); x=pg.evaluate(SEE); assert not x,('settings',t,x); pg.evaluate("()=>{const s=document.getElementById('setPg'); if(s)s.hidden=false; [...document.body.children].forEach(n=>{if(!['app','pfab','toast','setPg','dbSplash'].includes(n.id)&&n.tagName!=='SCRIPT'&&n.tagName!=='STYLE'&&getComputedStyle(n).position==='fixed'&&!n.id)n.remove()})}"); k+=1
    pg.evaluate("()=>{const s=document.getElementById('setPg'); if(s)s.hidden=true}"); go('',300); pg.evaluate("()=>document.getElementById('restBtn').click()"); pg.wait_for_timeout(300); assert 'Restaurant' in pg.inner_text('body') and not pg.evaluate(SEE); pg.evaluate(CLR)
    day=pg.evaluate("()=>new Date().toLocaleDateString('en-CA')"); q=0
    for K in pg.evaluate("()=>__T.PAPERS.filter(p=>!p.wait).map(p=>[p.k,p.pick||''])"):
        r=pg.evaluate("([k,d,i])=>__T.papOpen(k,d,i)",[K[0],day,'sofia' if K[1]=='mgr' else 'chloe:open' if K[1]=='chk' else pg.evaluate("()=>__T.cmGet().items.filter(x=>x.t==='f')[0].id") if K[1] else ''])
        if r and r.get('no'): continue
        pg.wait_for_timeout(200); x=pg.evaluate(SEE); assert not x,('paper',K[0],x)
        with pg.expect_download() as dl: pg.click('#printOv .pbar button:has-text("Save PDF")')
        dl.value.save_as('/tmp/noname.pdf'); assert not RX.search(dl.value.suggested_filename); t=subprocess.run(['pdftotext','/tmp/noname.pdf','-'],capture_output=True,text=True).stdout; assert t and not RX.search(t),('pdf',K[0]); q+=1; pg.evaluate("()=>[...document.querySelectorAll('#printOv .pbar button')].filter(b=>b.textContent==='Close')[0].click()")
    say('papers done')
    # an old backup and the copy of the cloud come in clean
    r=pg.evaluate("""(N)=>{const S=__T.getS(),c=JSON.parse(JSON.stringify(S.chats.leo)); c.msgs.push({from:'bot',text:'Back at '+N,ts:Date.now()}); const x=__T.normChat('leo',c,null); return x.msgs.slice(-1)[0].text}""",OLD); assert r=='Back at Restaurant',r
    assert not er,er; print('no old name OK:',n,'addresses,',len(pages),'pages,',k,'buttons,',q,'papers')

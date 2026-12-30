# Run: python3 -m http.server 8768 in repo root, then python3 tests/file-link.py
# Rule 51: in the Huawei app shell every PDF / Excel leaves the phone as a real file (link -> browser -> download).
# The finished count and the stock numbers are never touched by an export.
import sys, io, zipfile, subprocess
from playwright.sync_api import sync_playwright
OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/'
UA="Mozilla/5.0 (Phone; OpenHarmony 5.0; ArkWeb/4.1.6.1) AppleWebKit/537.36 Chrome/114.0 Mobile Safari/537.36 HarmonyOS"
SEED="""()=>{const T=window.__T,c=T.getS().chats.sofia,r=T.celStore(c),u=r.units.filter(u=>u.b==='e')[0]; r.units.forEach(x=>x.sh.forEach(h=>{h.w=[]})); r.mc=null;
 const its=c.inv.slice(0,160); its.forEach((i,k)=>{u.sh[k%u.sh.length].w.push({id:'t'+k,wid:i.id,n:i.name,q:1})}); location.hash='sofia-counting-c'+u.id}"""
STATE="()=>{const c=window.__T.getS().chats.sofia;return JSON.stringify([c.inv.map(i=>[i.id,i.qty]),c.cellar.mc.lists,c.cellar.mc.reps,c.cellar.mc.fin])}"
def fab(pg,l):
    pg.evaluate("()=>{const f=document.getElementById('pfab'); if(!f.classList.contains('on'))f.click();}"); pg.wait_for_timeout(500)
    pg.evaluate("(l)=>[...document.querySelectorAll('.pfi')].filter(b=>b.innerText.trim()===l)[0].click()",l); pg.wait_for_timeout(500)
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    ctx=b.new_context(viewport={'width':412,'height':880},user_agent=UA); pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(7000); pg.evaluate(SEED); pg.wait_for_timeout(1200)
    n=pg.evaluate("()=>{const c=window.__T.getS().chats.sofia,L=c.cellar.mc.lists;let n=0;Object.keys(L).forEach(k=>L[k].forEach((x,i)=>{x.q=i%7;n++}));return n}"); assert n>=150,n
    pg.evaluate("()=>{location.hash='sofia-counting'}"); pg.wait_for_timeout(700); fab(pg,'Matching')
    pg.evaluate("()=>{const b=[...document.querySelectorAll('.mmbox button')].filter(b=>/Finish/.test(b.innerText))[0]; if(b)b.click()}"); pg.wait_for_timeout(700)
    before=pg.evaluate(STATE)
    links={}; codes={}
    def grab(key):
        pg.wait_for_selector('#fileSheet',timeout=4000); links[key]=pg.evaluate("()=>[...document.querySelectorAll('#fileSheet button')].filter(b=>b._link)[0]._link")
        if '#' not in links[key]: # a big file: page address first, then the code in the box of get.html
            pg.evaluate("()=>{window.__cp=''; const x=document.execCommand.bind(document); document.execCommand=function(c){window.__cp=document.activeElement.value; return true;}; [...document.querySelectorAll('#fileSheet button')].filter(b=>b.innerText.trim()==='2. Copy file code')[0].click(); document.execCommand=x;}"); codes[key]=pg.evaluate('window.__cp'); assert len(codes[key])>30000,len(codes[key])
        if key=='all': pg.screenshot(path=OUT+'fl_sheet.png')
        pg.evaluate("()=>[...document.querySelectorAll('#fileSheet button')].filter(b=>b.innerText.trim()==='Close')[0].click()"); pg.wait_for_timeout(200)
    def pdf(key):
        t=pg.evaluate("()=>[...document.querySelectorAll('#printOv .pbar button')].map(b=>b.textContent)"); assert 'Save PDF' in t and 'Print' not in t,t
        pg.click('#printOv .pbar button:has-text("Save PDF")'); grab(key); pg.evaluate("()=>[...document.querySelectorAll('#printOv .pbar button')].filter(b=>b.textContent==='Close')[0].click()"); pg.wait_for_timeout(200)
    fab(pg,'See issues'); pdf('issues')
    for lab,key in (('Matching PDF','match'),('All counted wines','all'),('Matching Excel','matchx'),('Month-end count','month')):
        fab(pg,'Export'); pg.evaluate("(l)=>[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&b.innerText.trim().indexOf(l)===0)[0].click()",lab); pg.wait_for_timeout(500)
        pdf(key) if key in('match','all') else grab(key)
    assert set(codes)<={'month','issues'},codes.keys() # 170 wines that all differ: ten pages, the file code is used for it
    assert pg.evaluate(STATE)==before,'an export changed the count or the stock'
    # the browser side: open the link, tap Download, get the real file
    c2=b.new_context(accept_downloads=True,viewport={'width':412,'height':700})
    for k,l in links.items():
        g=c2.new_page(); g.goto(l)
        if k in codes: g.fill('#t',codes[k]); g.click('#b')
        g.wait_for_selector('#b:has-text("Download")',timeout=5000)
        if k=='all': g.screenshot(path=OUT+'fl_get.png')
        with g.expect_download() as d: g.click('#b')
        f=OUT+'fl_'+k+('.pdf' if k in('issues','match','all') else '.xlsx'); d.value.save_as(f); raw=open(f,'rb').read(); print(k,d.value.suggested_filename,len(raw),'link',len(codes.get(k) or l))
        if f.endswith('.pdf'):
            tx=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout; assert raw[:5]==b'%PDF-' and 'Stock code' in tx and 'Page 1 of' in tx,tx[:300]
        else:
            z=zipfile.ZipFile(io.BytesIO(raw)); assert z.testzip() is None and 'xl/workbook.xml' in z.namelist()
        g.close()
    g=c2.new_page(); g.goto(links['all'][:-400]); g.wait_for_timeout(500); assert 'not complete' in g.inner_text('#h'); g.fill('#t',links['all']); g.click('#b'); g.wait_for_selector('#b:has-text("Download")')
    # a new shell writes the file itself
    pg.evaluate("()=>{window.DutyShell={saveFile:function(n,d){window.__n=[n,atob(d).slice(0,5)]}}; window.__T.saveFile&&window.__T.saveFile('x.pdf','%PDF-1')}"); pg.wait_for_timeout(300)
    if pg.evaluate("()=>!!window.__T.saveFile"): assert pg.evaluate("window.__n")==['x.pdf','%PDF-']
    # Huawei's own browser downloads normally
    c3=b.new_context(user_agent=UA+' HuaweiBrowser/5.0',accept_downloads=True); h=c3.new_page(); h.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}"); h.goto('http://localhost:8768/index.html'); h.wait_for_timeout(2500)
    if h.evaluate("()=>!!window.__T.saveFile"):
        with h.expect_download() as d: h.evaluate("window.__T.saveFile('x.pdf','%PDF-1')")
        assert d.value.suggested_filename=='x.pdf'
    assert not errs,errs; print('OK file-link'); b.close()

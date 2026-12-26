# Run with the repo's index.html served on :8768.
# RULE 77 (step 5 of "Stock codes and counting", Sidekick 205): the count goes to Excel and comes back by stock code.
#  - BUILD test 10: export, change one number, import: only that code changes; the same file again changes nothing;
#  - the shelf numbers are never written over; a new shelf number counts again; empty = not counted (asked), 0 = 0;
#  - unknown code, code twice, code and name that differ, no number: solved or skipped before Import works; TOTAL BOTTLES is skipped;
#  - "Import and use as stock" gives the same stock and report as a count in the app; what nobody counted is still asked;
#  - BUILD test 2 for Excel: every item of the real list with random numbers, out and in: every code its own number.
import sys, io, re, zipfile
from playwright.sync_api import sync_playwright
SHOT=sys.argv[1] if len(sys.argv)>1 else None
def xlsx(data,change):
    """the exported file with other cells: change = {stock code: new count or None}"""
    zi=zipfile.ZipFile(io.BytesIO(data)); out=io.BytesIO(); zo=zipfile.ZipFile(out,'w'); n=[0]
    for i in zi.namelist():
        d=zi.read(i)
        if i=='xl/worksheets/sheet1.xml':
            def row(m):
                r=m.group(0); c=re.search(r'<c r="A\d+"[^>]*>.*?<t[^>]*>([^<]*)</t>',r)
                if not c or c.group(1) not in change: return r
                v=change[c.group(1)]; n[0]+=1; num=re.search(r'r="(\d+)"',r).group(1)
                return re.sub(r'<c r="D\d+"[^>]*?(/>|>.*?</c>)','<c r="D%s"/>'%num if v is None else '<c r="D%s"><v>%s</v></c>'%(num,v),r,count=1)
            d=re.sub(r'<row .*?</row>',row,d.decode()).encode()
        zo.writestr(i,d)
    zo.close(); assert n[0]==len(change),(n,change); return out.getvalue()
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':390,'height':844}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6500)
    # 0: 10 in stock, 4+3 on two shelves  1: 3, counted 3  2: 6, not counted  3: 8, partly (6, empty)  4: 5, counted 5  5: 2, in no location
    I=pg.evaluate("""()=>{const T=__T,c=T.getS().chats.sofia,r=T.celStore(c),us=r.units.filter(u=>u.b==='e'); r.units.forEach(x=>x.sh.forEach(h=>{h.w=[]})); r.mc=null; c.log=[];
      const seen={}, its=c.inv.filter(i=>i.code&&i.type==='Red'&&i.sheet&&!seen[i.code]&&(seen[i.code]=1)).slice(0,6); c.inv.forEach(i=>{i.qty=0;i.open=0}); [10,3,6,8,5,2].forEach((n,k)=>{its[k].qty=n; delete its[k].pmax});
      const put=(u,s,k)=>us[u].sh[s].w.push({id:'t'+u+s+k,wid:its[k].id,n:its[k].name,q:null}); [0,1,2,3,4].forEach(k=>put(0,0,k)); put(1,0,0); put(1,0,3);
      const mc=T.mcStore(r); mc.lists[us[0].id].forEach(x=>{x.q=[4,3,null,6,5][its.findIndex(i=>i.id===x.wid)]}); mc.lists[us[1].id].forEach(x=>{x.q=x.wid===its[0].id?3:null}); window.__u=us[0].id; T.save(); return its.map(i=>[i.id,String(i.code),i.sheet,i.name])}""")
    C=[x[1] for x in I]
    def q(): return pg.evaluate("(I)=>I.map(i=>{const w=__T.getS().chats.sofia.inv.find(x=>x.id===i[0]); return Math.round((w.qty+(w.open||0)/__T.glassesPer(__T.getS().chats.sofia,w))*100)/100})",I)
    def shelves(): return pg.evaluate("()=>{const T=__T,m=T.mcStore(T.celStore(T.getS().chats.sofia)); return Object.values(m.lists).map(l=>l.map(x=>[x.wid,x.q])).flat()}")
    def go(h): pg.evaluate("location.hash='sofia'"); pg.wait_for_timeout(250); pg.evaluate("(h)=>{location.hash=h}",h); pg.wait_for_timeout(600)
    def fab(l): pg.evaluate("()=>{const f=document.getElementById('pfab'); if(!f.classList.contains('on'))f.click();}"); pg.wait_for_timeout(450); pg.evaluate("(l)=>[...document.querySelectorAll('.pfi')].filter(b=>b.innerText.trim()===l)[0].click()",l); pg.wait_for_timeout(300)
    def export():
        go('sofia-counting'); fab('Export')
        with pg.expect_download() as d: pg.locator('[role=dialog] button',has_text='Current count').click()
        return open(d.value.path(),'rb').read()
    def load(name,data):
        go('sofia-counting')
        with pg.expect_file_chooser() as f: fab('Import')
        f.value.set_files({'name':name,'mimeType':'application/octet-stream','buffer':data}); pg.wait_for_timeout(1500)
        for _ in range(20):
            if 'counting-xl' in pg.url: break
            pg.wait_for_timeout(500)
        assert 'counting-xl' in pg.url, pg.inner_text('#toast')
    rows=pg.evaluate("()=>{const T=__T,c=T.getS().chats.sofia; return T.mcRows(c,T.celStore(c))[0].rows}")
    assert rows[0]==['Stock code','Stock name','Menu name','Count','System stock','Difference','Where'], rows[0]
    by={r[0]:r for r in rows[1:-1]}; assert len(by)==6 and rows[-1][1]=='TOTAL BOTTLES' and rows[-1][3]==21, rows
    assert by[C[0]][1:6]==[I[0][2],I[0][3],7,10,-3] and 'shelf 1: 4' in by[C[0]][6], by[C[0]]
    assert by[C[2]][3]=='' and 'not counted' in by[C[2]][6] and by[C[3]][3]==6 and by[C[5]][3:7]==['',2,'','In no location'], by
    s0,h0=q(),shelves(); f=export()
    # the same file changes nothing
    load('count.xlsx',f); assert pg.inner_text('#cnXlSum').startswith('0 counts change') and pg.locator('[data-xp]').count()==0, pg.inner_text('#modPg')
    # test 10: one number changed
    load('count.xlsx',xlsx(f,{C[0]:9})); assert pg.locator('[data-xc]').count()==1 and '7 → 9' in pg.inner_text('#cnXlChg'), pg.inner_text('#modPg')
    if SHOT: pg.wait_for_timeout(3500); pg.screenshot(path=SHOT+'step5-import.png')
    pg.click('#cnXlRec'); pg.wait_for_timeout(800); assert 'counting-rec' in pg.url and q()==s0 and shelves()==h0, 'stock and shelf numbers stay'
    t=pg.inner_text('[data-rc="%s"]'%I[0][0]); assert 'counted 9' in t and '1 short' in t and 'Total from Excel: 9' in t, t
    assert pg.locator('[data-rc]').count()==4 and pg.locator('[data-rc="%s"]'%I[1][0]).count()==0
    v=pg.evaluate("()=>{const T=__T,c=T.getS().chats.sofia; return Object.fromEntries(T.mcRows(c,T.celStore(c))[0].rows.slice(1,-1).map(r=>[r[0],r[3]]))}")
    assert v=={C[0]:9,C[1]:3,C[2]:'',C[3]:6,C[4]:5,C[5]:''}, v
    # it survives closing; a new number on a shelf counts again
    pg.wait_for_timeout(1500); pg.reload(); pg.wait_for_timeout(6500); go('sofia-counting-c'+pg.evaluate("Object.keys(__T.getS().chats.sofia.cellar.mc.lists)[0]"))
    assert 'Total from Excel: 9' in pg.inner_text('#modPg')
    if SHOT: pg.screenshot(path=SHOT+'step5-shelf.png')
    i0=pg.locator('#modPg input[aria-label^="Counted number"]').first; i0.fill('5'); pg.wait_for_timeout(700); assert 'Total from Excel' not in pg.inner_text('#modPg')
    a=pg.evaluate("(i)=>{const T=__T,c=T.getS().chats.sofia; return T.cnAnalyze(c,T.celStore(c)).W[i].q}",I[0][0]); assert a==8, a
    i0.fill('4'); pg.wait_for_timeout(700)
    # lines that have to be solved first
    oth=pg.evaluate("(I)=>{const c=__T.getS().chats.sofia; const i=c.inv.find(x=>x.code&&x.type==='White'&&x.sheet&&!I.some(y=>y[0]===x.id)&&c.inv.filter(z=>z.sheet===x.sheet).length===1&&c.inv.filter(z=>z.code===x.code).length===1); return [i.id,String(i.code),i.sheet]}",I)
    csv='\n'.join(['Stock code;Stock name;Count','999999;Mystery wine;2','%s;"%s";2'%(C[1],I[1][2]),'%s;"%s";3'%(C[1],I[1][2]),'%s;"%s";4'%(C[4],oth[2]),'%s;"%s";five'%(C[2],I[2][2]),'%s;"%s";'%(C[0],I[0][2]),'888888;Not ours;',';TOTAL BOTTLES;11'])
    load('count.csv',csv.encode()); k=pg.evaluate("()=>[...document.querySelectorAll('[data-xp]')].map(x=>x.dataset.xp)"); assert sorted(k)==['code','diff','num','two'], k
    assert pg.locator('#cnXlRec').count()==0 and '4 lines still need' in pg.inner_text('#cnXlLeft') and 'TOTAL' not in pg.inner_text('#modPg')
    if SHOT: pg.screenshot(path=SHOT+'step5-solve.png',full_page=False)
    def pr(k): return pg.locator('[data-xp="%s"]'%k)
    pr('code').locator('button',has_text='Skip this line').click(); assert 'Skipped' in pr('code').inner_text()
    tw=pr('two').locator('button').all_inner_texts(); assert tw[:3]==['Add: 2 + 3 = 5','Use 2','Use 3'], tw
    pr('two').locator('button',has_text='Add:').click()
    d=pr('diff').inner_text(); assert I[4][2] in d and 'Which one was counted?' in d, d
    assert pr('diff').locator('[data-xi="%s"]'%oth[0]).count()==1; pr('diff').locator('[data-xi="%s"]'%I[4][0]).click(); assert '✓' in pr('diff').inner_text()
    pr('num').locator('input').fill('-1'); pr('num').locator('button',has_text='OK').click(); assert pg.locator('#cnXlRec').count()==0
    pr('num').locator('input').fill('0'); pr('num').locator('button',has_text='OK').click()
    x=pg.inner_text('#cnXlChg'); assert '3 → 5' in x and '5 → 4' in x and 'not counted → 0' in x and '→ not counted' in x, x
    if SHOT: pg.screenshot(path=SHOT+'step5-solved.png')
    # use as stock: the file is the answer for short and extra; empty, partly counted and in no location are still asked
    pg.click('#cnXlUse'); pg.wait_for_timeout(1200); assert 'counting-rec' in pg.url and q()==s0
    un=pg.evaluate("()=>[...document.querySelectorAll('[data-rc]')].filter(x=>!x.innerText.includes('✓')).map(x=>x.dataset.rc)"); assert sorted(un)==sorted([I[0][0],I[3][0],I[5][0]]), un
    pg.locator('[data-rc="%s"] input'%I[0][0]).fill('9'); pg.locator('[data-rc="%s"] button'%I[3][0]).click(); pg.locator('[data-rc="%s"] button'%I[5][0]).click()
    pg.click('#cnRcUse'); pg.wait_for_timeout(600); pg.locator('.mmbox button',has_text='Use as stock').click(); pg.wait_for_timeout(900)
    assert q()==[9,5,0,6,4,0], q()
    rp=pg.evaluate("()=>{const m=__T.getS().chats.sofia.cellar.mc, s=m.reps[m.reps.length-1]; return [!!s.ap,Object.fromEntries(s.all.map(x=>[x.id,x.q]))]}"); assert rp==[True,{I[k][0]:v for k,v in enumerate([9,5,0,6,4,0])}], rp
    # a recounted number goes out as the count
    v=pg.evaluate("()=>{const T=__T,c=T.getS().chats.sofia; return Object.fromEntries(T.mcRows(c,T.celStore(c))[0].rows.slice(1,-1).map(r=>[r[0],r[3]]))}"); assert v[C[0]]==9 and v[C[2]]==0, v
    # Start new count forgets the Excel numbers
    go('sofia-counting'); fab('Start new count'); pg.locator('.mmbox button',has_text='Clear numbers').click(); pg.wait_for_timeout(500)
    assert pg.evaluate("()=>{const T=__T,c=T.getS().chats.sofia; return [c.cellar.mc.xl,T.cnAnalyze(c,T.celStore(c)).done]}")==[None,0]
    # a complete file on an empty count: at once the stock
    f2=pg.evaluate("()=>{const T=__T,c=T.getS().chats.sofia; return T.mcRows(c,T.celStore(c))[0].rows}")
    csv='\n'.join(['Stock code,Stock name,Count']+['%s,"%s",%d'%(C[k],I[k][2],n) for k,n in enumerate([8,5,1,6,4,2])]); load('full.csv',csv.encode()); pg.click('#cnXlUse'); pg.wait_for_timeout(1000)
    assert 'counting-res' in pg.url and 'Use this count as your stock?' in pg.inner_text('.mmbox') and q()==[9,5,0,6,4,0]; pg.locator('.mmbox button',has_text='Use as stock').click(); pg.wait_for_timeout(800); assert q()==[8,5,1,6,4,2], q()
    # a file without the columns
    go('sofia-counting')
    with pg.expect_file_chooser() as fc: fab('Import')
    fc.value.set_files({'name':'x.csv','mimeType':'text/csv','buffer':b'a,b\n1,2'}); pg.wait_for_timeout(500); assert 'Stock code and Count' in pg.inner_text('#toast') and 'counting-xl' not in pg.url
    # every coded item, random numbers, out and in: every code its own number and no question
    r=pg.evaluate("""()=>{const T=__T,c=T.getS().chats.sofia,r=T.celStore(c),n={}; c.inv.forEach(i=>{if(i.code)n[i.code]=(n[i.code]||0)+1}); const its=c.inv.filter(i=>i.code&&n[i.code]===1), out=[]; let ask=0;
      for(let k=0;k<20;k++){r.mc.xl=null; const want={}, R=T.mcRows(c,r)[0].rows, have=new Set(R.map(x=>x[0])); its.forEach(i=>{want[i.id]=Math.floor(Math.random()*30)}); const G=[['Stock code','Stock name','Menu name','Count']].concat(its.map(i=>[String(i.code),i.sheet||i.name,i.name,String(want[i.id])]).sort(()=>Math.random()-.5)); const X=T.xlPlan(c,r,T.xlRead(G,null)); ask+=X.p.length; T.xlApply(c,r,X,false); const W=T.cnAnalyze(c,r).W; its.forEach(i=>{if(!W[i.id]||W[i.id].q!==want[i.id])out.push(i.code)});} return [its.length,ask,out.slice(0,5)]}""")
    assert r[0]>300 and r[1]==0 and r[2]==[], r
    assert not errs, errs; print('count excel OK',r[0],'codes'); b.close()

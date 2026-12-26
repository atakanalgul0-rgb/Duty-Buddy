# One look: six text sizes, three weights, red in Stock only for 86 and 85, one kind of box on every page.
from playwright.sync_api import sync_playwright
P='sofia-stock sofia-cellar sofia-counting sofia-parlevel sofia-smartorder sofia-match sofia-reports james-stock leo-guests omar-transfers hana-bookings chloe-checklist sofia-info'.split()
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]; c=b.new_context(viewport={'width':393,'height':852},service_workers='block'); c.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}"); c.route('**/fonts.*/**',lambda r:r.abort())
    g=c.new_page(); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(4000)
    def go(h): g.evaluate("h=>{location.hash=h}",h); g.wait_for_timeout(700)
    for h in P:
        go(h); r=g.evaluate("""()=>{const v=[...document.querySelectorAll('#app .view:not([hidden])')].filter(e=>e.id!=='listView').pop(),f={},w={},x=[];v.querySelectorAll('*').forEach(e=>{if(!e.offsetWidth||e.closest('svg'))return;const s=getComputedStyle(e);if([...e.childNodes].some(n=>n.nodeType===3&&n.data.trim())){f[s.fontSize]=e.className;w[s.fontWeight]=e.className;const r=e.getBoundingClientRect(),q=parseFloat(s.paddingLeft),z=parseFloat(s.paddingRight);if(!e.closest('.jbar,.chips,.mmchips')&&!e.closest('.bar')&&(r.left+q<8||r.right-z>386))x.push((e.innerText||'').slice(0,30))}});return {f:f,w:w,x:x,c:[...v.querySelectorAll('.info>.card')].filter(e=>e.offsetHeight).map(e=>e.getBoundingClientRect().left+'/'+getComputedStyle(e).borderTopLeftRadius)}}""")
        assert set(r['f'])<={'12px','14px','16px','18px','22px','28px'},(h,r['f']); assert set(r['w'])<={'400','600','700'},(h,r['w']); assert not r['x'],(h,r['x']); assert set(r['c'])<={'12/20px'},(h,r['c'])
    # a count page: every row stands 12 px from the edge and nothing of the red Remove shows
    u=g.evaluate("()=>{const c=__T.getS().chats.sofia,r=__T.celStore(c),i=c.inv.filter(x=>x.code&&x.qty>3),u=r.units.filter(u=>u.b==='e')[0];u.sh[0].w=[0,1].map(k=>({id:'t'+k,wid:i[k].id,n:i[k].name,q:4}));r.mc=null;return u.id}"); go('sofia-counting-c'+u)
    r=g.evaluate("()=>[...document.querySelectorAll('[data-cline]')].map(e=>[e.getBoundingClientRect().left,getComputedStyle(e).borderTopLeftRadius,getComputedStyle(e.parentElement).borderTopLeftRadius])"); assert r and all(x==[12,'12px','12px'] for x in r),r
    # red only for 86 and 85
    g.evaluate("()=>{const L=__T.getS().chats.sofia.inv.filter(i=>i.menu&&i.qty!=null);[0,1,2,5].forEach((q,k)=>{L[k].qty=q;L[k].open=0});window.__n=L.slice(0,4).map(i=>i.name)}"); go(''); go('sofia-stock')
    o=g.evaluate("()=>__n.map(n=>{const r=[...document.querySelectorAll('#stockPg .wr')].find(x=>x.innerText.startsWith(n));return r.querySelector('.ct').style.color!==''})"); assert o==[True,True,False,False],o
    assert not errs,errs; b.close(); print('one-look OK')

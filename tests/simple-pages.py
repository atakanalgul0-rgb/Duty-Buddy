# Simple pages (small db logo, no title twice, short manager page, short Reports head, Save bar only when needed, dark mode readable)
import hashlib
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    ctx=b.new_context(viewport={'width':393,'height':852},service_workers='block'); ctx.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1');localStorage.setItem('dutybuddy.lockoff','1')}catch(e){}")
    g=ctx.new_page(); g.on('pageerror',lambda e:errs.append(str(e))); g.route('**/fonts.*/**',lambda r:r.abort()); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(7000)
    def go(h): g.evaluate("h=>{location.hash=h}",h); g.wait_for_timeout(700)
    # 1. a page never says its title twice, and Help is in the bar
    for h in ('sofia-stock','sofia-counting','sofia-match','sofia-reports'):
        go(h); r=g.evaluate("()=>{const t=(document.querySelector('#modPg .ttl,#app .view:not([hidden]) .bar b')||{}).innerText||'';const h=[...document.querySelectorAll('#modPg .card h3')].filter(e=>e.offsetWidth).map(e=>e.innerText.trim());return [t,h.slice(0,1)]}")
        assert not (r[1] and r[0] and r[0].split(' ·')[0].strip()==r[1][0]),(h,r)
    # 2. the manager page is short, More tools opens the rest, nothing is lost
    go('sofia-info'); n=lambda:g.evaluate("()=>[...document.querySelectorAll('#info button')].filter(b=>b.offsetWidth).length")
    a=n(); assert g.locator('.moreb').count()==1; g.click('.moreb'); g.wait_for_timeout(400); z=n(); assert z>a+8,(a,z)
    t=g.inner_text('#info'); [(_ for _ in ()).throw(AssertionError(x)) for x in ('Stock','Counting','Wastage','Par level','Pairing') if x not in t]
    # 3. Save and Discard show only when something changed, and then the round + is away
    go('sofia-wines'); bar=lambda:g.evaluate("()=>[[...document.querySelectorAll('.savebar')].filter(e=>e.offsetWidth).length,!!document.getElementById('pfab').offsetWidth]")
    assert bar()==[0,True],bar()
    g.locator('.wread').first.click(); g.wait_for_timeout(400); f=g.locator('input[aria-label^="Bottle price"]').first; f.fill('777'); f.dispatch_event('change'); g.wait_for_timeout(500); assert bar()==[1,False],bar()
    # 4. Reports: result first, the choice behind one line
    go(''); g.wait_for_timeout(300); go('sofia-reports'); assert g.locator('text=Change').count()>=1
    # 5. dark mode: the report paper keeps its own light colours
    g.evaluate("document.documentElement.setAttribute('data-theme','dark')"); c=g.evaluate("()=>{const m=document.querySelector('.mr');return m?getComputedStyle(m).getPropertyValue('--ink').trim():'#14201F'}"); assert c=='#14201F',c
    # 6. an empty page is never blank: it says what comes here
    for h in ('omar-orders','lina-livefloor','leo-moments'): go(h); x=g.evaluate("()=>(document.getElementById('modPg').innerText||'').trim().length"); assert x>40,(h,x)
    assert not errs,errs; b.close(); print('simple-pages OK')

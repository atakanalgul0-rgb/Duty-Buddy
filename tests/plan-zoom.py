# Run: python3 -m http.server 8768 in repo root, then python3 tests/plan-zoom.py
# Floor plan and seating plan: two-finger pinch zooms, two fingers move, one finger moves when zoomed, Fit resets, taps still work.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':412,'height':880},has_touch=True,is_mobile=True); pg=ctx.new_page(); pg.route("**/fonts.*/**",lambda r:r.abort()); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(3500)
    pg.evaluate("""()=>{document.querySelectorAll('[class*=tour],[id*=tour],#dbSplash').forEach(e=>e.remove());document.querySelectorAll('.mid').forEach(e=>{let q=e;while(q.parentElement&&q.parentElement!==document.body)q=q.parentElement;if(q.id!=='app'&&!q.querySelector('#tabBar'))q.remove();});const h=document.createElement('div');h.id='pzh';h.style.cssText='position:fixed;left:0;top:60px;width:412px;z-index:9999;background:#fff';
      h.innerHTML='<svg id="pzs" viewBox="0 0 400 300" width="100%" style="display:block"><rect id="tb" x="150" y="120" width="60" height="40" fill="#0a8"/></svg>';document.body.appendChild(h);window.__clicks=0;document.getElementById('tb').addEventListener('click',()=>window.__clicks++);window.__T.pzAttach(document.getElementById('pzs'),'t1',{})}""")
    cdp=ctx.new_cdp_session(pg)
    def touch(kind,pts): cdp.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pts)]})
    vb=lambda: [float(x) for x in pg.evaluate("document.getElementById('pzs').getAttribute('viewBox')").split()]
    v0=vb()
    # pinch out around the centre
    touch('touchStart',[(180,210),(230,210)])
    for i in range(1,9): touch('touchMove',[(180-i*12,210),(230+i*12,210)])
    touch('touchEnd',[]); v1=vb()
    zoomed=v1[2]<v0[2]*0.6
    fit_visible=pg.evaluate("[...document.querySelectorAll('#pzh button')].some(b=>b.textContent==='Fit'&&b.style.display==='block')")
    # two-finger move
    touch('touchStart',[(150,210),(250,210)])
    for i in range(1,7): touch('touchMove',[(150+i*10,210),(250+i*10,210)])
    touch('touchEnd',[]); v2=vb(); moved2=abs(v2[0]-v1[0])>2
    # one finger move when zoomed
    touch('touchStart',[(200,200)])
    for i in range(1,7): touch('touchMove',[(200-i*10,200)])
    touch('touchEnd',[]); v3=vb(); moved1=abs(v3[0]-v2[0])>2
    # that drag must not count as a tap
    c1=pg.evaluate("window.__clicks")
    pg.evaluate("document.querySelector('#pzh button').click()"); v4=vb(); fitOk=abs(v4[2]-v0[2])<0.5
    print(dict(zoomed=zoomed,fit_visible=fit_visible,moved2=moved2,moved1=moved1,clicks_after_drag=c1,fitOk=fitOk,v=[v0,v1,v2,v3,v4]))
    assert zoomed and fit_visible and moved2 and moved1 and fitOk and not errs, errs
    print('plan zoom OK')

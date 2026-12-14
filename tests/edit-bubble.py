from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':412,'height':880},has_touch=True,is_mobile=True); pg=ctx.new_page(); pg.route("**/fonts.*/**",lambda r:r.abort()); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(2500)
    pg.evaluate("""()=>{const S=window.__T.getS(),h=S.chats.hana; const tb=[];let n=1;for(let r=0;r<9;r++)for(let c=0;c<6;c++){tb.push({id:'t'+n,name:String(n),x:20+c*58,y:20+r*60,seats:4,fl:undefined});n++;} h.rsv.tables=tb; h.rsv.date=new Date().toISOString().slice(0,10); h.rsv.list=[];
      document.querySelectorAll('[class*=tour],[id*=tour],#dbSplash').forEach(e=>e.remove()); location.hash='hana'; }""")
    pg.wait_for_timeout(1200)
    pg.evaluate("window.__T.setUnlock(true); window.__T.seatFull('hana','t52')"); pg.wait_for_timeout(800)
    pg.evaluate("window.__T.fsV.edit=true; window.__T.fsV.fit=true; window.__T.fsRender('hana')"); pg.wait_for_timeout(800)
    def rects():
        return pg.evaluate("""()=>{const g=document.querySelector('#seatFull g[data-tid="t52"]'),b=document.querySelector('#seatFull .fsb');const r=g&&g.getBoundingClientRect(),q=b&&b.getBoundingClientRect();return [r&&[r.left,r.top,r.right,r.bottom].map(Math.round),q&&[q.left,q.top,q.right,q.bottom].map(Math.round),innerHeight]}""")
    print('edit open',rects()); pg.screenshot(path='/tmp/fs1.png')
    for i in range(6):
        pg.evaluate("""()=>{const bs=[...document.querySelectorAll('#seatFull .fsb button')].filter(x=>x.textContent==='+');bs[0]&&bs[0].click()}"""); pg.wait_for_timeout(250)
    print('after +seats',rects())
    for i in range(8):
        pg.evaluate("()=>{const bs=[...document.querySelectorAll('#seatFull .fsb button')].filter(x=>x.textContent==='+');bs[1]&&bs[1].click()}"); pg.wait_for_timeout(200)
    r=rects(); print('after +size',r)
    assert r[0][3]<=r[1][1]-4 and r[0][1]>=60, 'table hidden behind edit sheet: %s'%r
    # zoomed in, table off screen: must be brought into view above the sheet
    pg.evaluate("(()=>{const v=window.__T.fsV; v.sel='t52'; v.z=2.6; v.x=-250; v.y=-760; v.pk=''; window.__T.fsRender('hana')})()"); pg.wait_for_timeout(700)
    r=rects(); print('zoomed',r)
    assert r[0][3]<=r[1][1]-4 and r[0][1]>=60, 'zoomed: table hidden: %s'%r
    print('edit-bubble OK'); pg.screenshot(path='/tmp/fs2.png'); print(errs)

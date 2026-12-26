# Run with the repo's index.html served on :8768.
# RULE 81 (App improvements part C, Sidekick 209): faster counting. Nothing here changes a stock number.
#  - Previous / Next above the keyboard follow the shelf order; an empty box that is passed stays "not counted" (never 0);
#  - "Show only what is left" never changes a count; the wine just typed stays until the box is left;
#  - a complete location offers the next one that is not finished; back still leads to the list of locations;
#  - the screen stays on only while a location is open; a swipe on the header turns to the next cabinet and never removes a wine.
import sys
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright
SHOT=sys.argv[1] if len(sys.argv)>1 else None
WL="""window.__wl=[];Object.defineProperty(navigator,'wakeLock',{configurable:true,value:{request:()=>{const l={on:true,h:[],addEventListener(n,f){this.h.push(f)},release(){this.on=false;this.h.forEach(f=>f());return Promise.resolve()}};window.__wl.push(l);return Promise.resolve(l)}}});"""
def run(part):
  with sync_playwright() as p:
    b=p.chromium.launch(); cx=b.new_context(viewport={'width':393,'height':852},has_touch=part!='mouse',is_mobile=part!='mouse'); pg=cx.new_page(); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}"+(WL if part!='mouse' else "try{Object.defineProperty(navigator,'wakeLock',{configurable:true,value:undefined})}catch(e){}"))
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6500)
    def go(h): pg.evaluate("(h)=>{location.hash=h}",h); pg.wait_for_timeout(500)
    inv=lambda: pg.evaluate("()=>JSON.stringify(__T.getS().chats.sofia.inv.map(i=>[i.id,i.qty,i.open||0]))")
    q=lambda k='e1': pg.evaluate("(k)=>__T.cntStore(__T.getS().chats.sofia).mc.lists[k].map(x=>x.q)",k)
    foc=lambda: pg.evaluate("()=>[...document.querySelectorAll('#modPg [data-cline]')].findIndex(r=>r.contains(document.activeElement))")
    on=lambda: pg.evaluate("()=>window.__wl.filter(l=>l.on).length")
    box=lambda k: pg.locator('#modPg input[aria-label^="Counted number"]').nth(k)
    go('sofia-counting'); i0=inv()
    if part=='mouse':
        go('sofia-counting-ce1'); box(0).click(); pg.wait_for_timeout(300); assert pg.locator('#cnKb:visible').count()==0,'a computer has an Enter key'
        pg.keyboard.type('3'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200); assert foc()==1 and q()[0]==3; go('sofia-counting')
    if part=='keys':
        assert on()==0; go('sofia-counting-ce1'); pg.wait_for_timeout(200); assert on()==1,'screen on'
        n=len(q()); box(0).tap(); pg.wait_for_timeout(500); assert pg.inner_text('#cnKbT')=='2 left on this shelf' and pg.locator('#cnKbP').is_disabled(), pg.inner_text('#cnKbT')
        r=pg.evaluate("()=>{const b=document.getElementById('cnKb').getBoundingClientRect(), a=document.activeElement.getBoundingClientRect(); return [Math.abs(b.bottom-innerHeight)<2,a.bottom<b.top,b.height>=44]}"); assert r==[True]*3,r
        if SHOT: pg.keyboard.type('2'); pg.wait_for_timeout(200); pg.screenshot(path=SHOT+'step-c1.png'); pg.keyboard.press('Backspace')
        # keyboard of the phone: the visible part gets smaller, the bar goes up with it
        pg.tap('#cnKbN'); pg.wait_for_timeout(450); assert foc()==1 and q()[0] is None,'an empty box that is passed is not 0'
        pg.keyboard.type('4'); pg.wait_for_timeout(100); assert pg.inner_text('#cnKbT')=='1 left on this shelf'; pg.tap('#cnKbN'); pg.wait_for_timeout(450); assert foc()==2
        pg.tap('#cnKbP'); pg.wait_for_timeout(450); assert foc()==1 and q()[:3]==[None,4,None]
        for k in range(n): 
            if pg.inner_text('#cnKbN')=='Done': break
            pg.tap('#cnKbN'); pg.wait_for_timeout(60)
        assert foc()==n-1 and pg.inner_text('#cnKbN')=='Done'; pg.tap('#cnKbN'); pg.wait_for_timeout(400); assert not pg.locator('#cnKb').is_visible() and q().count(None)==n-1
        go('sofia-counting-hist'); pg.wait_for_timeout(200); assert on()==0,'screen lock let go'
        go('sofia-counting-ce2'); assert on()==1; go('sofia'); assert on()==0 and not pg.locator('#cnKb').is_visible()
    if part=='left':
        go('sofia-counting-ce1'); box(1).tap(); pg.keyboard.type('4'); pg.wait_for_timeout(100); a=q(); vis=lambda: pg.locator('#modPg [data-cline]:visible').count(); n=len(a)
        pg.locator('#cnLeft').tap(); pg.wait_for_timeout(400); assert vis()==n-1 and q()==a
        if SHOT: pg.screenshot(path=SHOT+'step-c2.png')
        pg.locator('#modPg input[aria-label^="Counted number"]:visible').first.tap(); pg.keyboard.type('12'); pg.wait_for_timeout(300); assert vis()==n-1,'stays while typing'
        pg.tap('#cnKbN'); pg.wait_for_timeout(600); assert vis()==n-2 and foc()==2 and q()[0]==12, (vis(),foc())
        assert pg.locator('#modPg [data-sh="1"]').is_hidden(),'an empty shelf has no heading'
        assert pg.locator('#cnNext button').count()==0
        pg.evaluate("()=>{const r=__T.cntStore(__T.getS().chats.sofia); r.mc.lists.e1.forEach(x=>{if(x.q==null)x.q=0}); r.mc.lists.e2.forEach(x=>{x.q=1});}"); go('sofia-counting'); go('sofia-counting-ce1')
        assert 'Nothing left here.' in pg.inner_text('#modPg') and pg.inner_text('#cnNext').strip()=='Next: EuroCave 3', pg.inner_text('#cnNext')
        pg.locator('#cnLeft').tap(); pg.wait_for_timeout(300); assert vis()==n
        if SHOT: pg.evaluate("document.getElementById('modPg').scrollTop=99999"); pg.wait_for_timeout(500); pg.screenshot(path=SHOT+'step-c3.png')
        pg.locator('#cnNext button').tap(); pg.wait_for_timeout(500); assert pg.evaluate("location.hash")=='#sofia-counting-ce3'
        pg.tap('#modBack'); pg.wait_for_timeout(500); assert pg.evaluate("location.hash")=='#sofia-counting','back to the list'
        pg.go_back(); pg.wait_for_timeout(500); assert not errs
    if part=='swipe':
        go('sofia-counting-ce1'); a=[q('e1'),q('e2')]; sh=pg.evaluate("()=>JSON.stringify(__T.getS().chats.sofia.cellar.units)")
        def swipe(sel,dx,dy=0,k=0):
            r=pg.locator(sel).nth(k).bounding_box(); x=r['x']+r['width']*(.8 if dx<0 else .2)-(60 if sel!='#cnTurn' else 0); y=r['y']+20
            pg.mouse.move(x,y); pg.mouse.down(); [pg.mouse.move(x+dx*t/5,y+dy*t/5) for t in range(1,6)]; pg.mouse.up(); pg.wait_for_timeout(500)
        h=lambda: pg.evaluate("location.hash")
        swipe('#cnTurn',-160); assert h()=='#sofia-counting-ce2',h(); swipe('#cnTurn',160); assert h()=='#sofia-counting-ce1'
        swipe('#cnTurn',160); assert h()=='#sofia-counting-ce1','nothing before the first'; swipe('#cnTurn',-40); swipe('#cnTurn',-90,80); assert h()=='#sofia-counting-ce1','a small or slanting move does nothing'
        swipe('#modPg [data-cline]',-140,0,1); assert h()=='#sofia-counting-ce1' and pg.evaluate("()=>[...document.querySelectorAll('#modPg [data-cline]')][1].style.transform")=='translateX(-84px)','a wine row still opens Remove'
        assert pg.evaluate("()=>JSON.stringify(__T.getS().chats.sofia.cellar.units)")==sh and [q('e1'),q('e2')]==a
        pg.keyboard.press('Escape'); pg.wait_for_timeout(500) # a mouse drag ends with a click that opens the wine; a finger does not
        pg.tap('#modBack'); pg.wait_for_timeout(400); assert h()=='#sofia-counting'
    assert inv()==i0,'stock'; assert not errs,errs; b.close(); return part
if __name__=='__main__':
  with ProcessPoolExecutor(4) as ex: print('faster counting OK',list(ex.map(run,('keys','left','swipe','mouse'))))

# Run with the repo's index.html served on :8768.
# RULE 80 (App improvements part A, Sidekick 208): repairs for every screen size.
#  - at no scroll place does a tap on a visible count box hit the round +; it goes while scrolling down and while a number is typed, and comes back;
#  - a message stands above an open window, and the message of the page before goes when a window opens;
#  - touch areas of 44 px that do not overlap; a phone on its side stays one page; the save button of a window stays in sight;
#  - the rota bar is one line on the bottom edge and the last row can scroll above it; the list marks the manager whose page is open; readable colours.
import sys
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright
def run(z):
  w,h=z
  with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':w,'height':h}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6500); split=w>=700 and h>=500
    def go(x,t=500): pg.evaluate("(h)=>{location.hash=h}",x); pg.wait_for_timeout(t)
    # A1
    go('sofia-counting-ce1')
    r=pg.evaluate("""async()=>{const s=document.getElementById('modPg'), f=document.getElementById('pfab'), W=t=>new Promise(r=>setTimeout(r,t)), bad=[]; let shown=0; const M=s.scrollHeight-s.clientHeight, P=[]; for(let y=0;y<=M;y+=160)P.push(y); P.push(M); for(const y of P.concat([...P].reverse())){s.scrollTop=y; await W(60); const vis=getComputedStyle(f).pointerEvents!=='none'; shown+=vis;
      s.querySelectorAll('input[aria-label^="Counted"],.t44').forEach(i=>{const q=i.getBoundingClientRect(); [[.1,.1],[.9,.1],[.5,.5],[.1,.9],[.9,.9]].forEach(k=>{const x=q.left+q.width*k[0], z=q.top+q.height*k[1]; if(z<0||z>innerHeight-1)return; const e=document.elementFromPoint(x,z); if(e&&f.contains(e))bad.push([y,i.getAttribute('aria-label')||i.textContent]);});});}
      s.scrollTop=M; await W(700); return {bad,shown,end:getComputedStyle(f).pointerEvents!=='none'&&+getComputedStyle(f).opacity>.9}}""")
    assert not r['bad'] and r['end'],(z,r)
    pg.evaluate("document.getElementById('modPg').scrollTop=0"); pg.wait_for_timeout(300); pg.locator('#modPg input[aria-label^="Counted"]').first.click(); pg.wait_for_timeout(500); assert pg.evaluate("document.getElementById('app').classList.contains('fabaway')"),'typing'; pg.evaluate("document.activeElement.blur()")
    # A3: real touch areas, arrows next to each other
    T="""(q)=>{const o=[]; document.querySelectorAll(q).forEach(b=>{b.scrollIntoView({block:'center'}); const r=b.getBoundingClientRect(), x=r.left+r.width/2, y=r.top+r.height/2, H=(a,c)=>{const e=document.elementFromPoint(a,c); return !!e&&(e===b||b.contains(e))}; if(!r.width||!H(x,y))return; let u=0,d=0; while(u<30&&H(x,y-u-1))u++; while(d<30&&H(x,y+d+1))d++; let l=0,g=0; while(l<30&&H(x-l-1,y))l++; while(g<30&&H(x+g+1,y))g++; o.push([(b.innerText||b.ariaLabel).trim().slice(0,14),l+g+1,u+d+1]);}); return o}"""
    a=pg.evaluate(T,'#modPg .arw'); assert len(a)>20 and all(x[1]>=39 and x[2]>=43 for x in a),(z,a[:4])
    a=pg.evaluate(T,'#modPg .t44'); assert a and all(x[2]>=42 for x in a),(z,a[:4])
    go('sofia-cellar-e1s1'); a=pg.evaluate(T,'#modPg .arw,#modPg .t44n'); assert a and all(x[2]>=43 for x in a),(z,a)
    go('james-stock'); a=pg.evaluate(T,'#app>.view:not([hidden]) .t44,#app>.view:not([hidden]) .chip,#app>.view:not([hidden]) .btn.sm'); assert a and all(x[2]>=42 for x in a),(z,a)
    # A4, A2
    go('sofia-stock'); assert pg.evaluate("getComputedStyle(document.getElementById('listView')).display!=='none'&&document.getElementById('listView').offsetWidth>0")==split,z
    if split: assert pg.evaluate("[...document.querySelectorAll('#chatList .row[aria-current=true]')].map(a=>a.hash)")==['#sofia']
    pg.evaluate("()=>document.getElementById('pfab').click()"); pg.wait_for_timeout(450)
    pg.locator('.pfi',has_text='Add new wine').click(); pg.wait_for_timeout(500); v=pg.evaluate("()=>{const r=document.getElementById('saAdd').getBoundingClientRect(), e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2); return [r.bottom<=innerHeight+1,e.id]}"); assert v==[True,'saAdd'],(z,v)
    pg.click('#saAdd'); pg.wait_for_timeout(200); o=pg.evaluate("()=>{const t=document.getElementById('toast'), a=t.getBoundingClientRect(); return [t.hidden,[...document.querySelectorAll('.wbox button,.wbox input')].filter(b=>{const r=b.getBoundingClientRect(); return r.left<a.right&&r.right>a.left&&r.top<a.bottom&&r.bottom>a.top}).length,a.top>=0]}"); assert o==[False,0,True],(z,o)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
    # A5 and the old message
    go('elena-rota'); pg.locator('button',has_text='Load 9').first.click(); pg.wait_for_timeout(900); assert not pg.evaluate("document.getElementById('toast').hidden")
    r=pg.evaluate("""async()=>{const p=document.getElementById('rtPal'), v=document.getElementById('modPg').getBoundingClientRect(), a=p.getBoundingClientRect(); const top=[Math.abs(a.bottom-Math.min(innerHeight,v.bottom))<=2,a.height<=70,new Set([...p.querySelectorAll('span')].map(x=>x.offsetTop)).size]; const L=[...document.querySelectorAll('#modPg td[data-ri]')].pop(); const s=document.getElementById('modPg'); let ok=false; for(let y=0;y<=s.scrollHeight;y+=20){s.scrollTop=y; const r=L.getBoundingClientRect(); if(document.elementFromPoint(r.left+4,r.top+r.height/2)===L){ok=true;break;}} return top.concat(ok)}"""); assert r==[True,True,1,True],(z,r)
    pg.evaluate("document.getElementById('modPg').scrollTop=0"); pg.locator('#modPg td[data-ri]').first.click(); pg.wait_for_timeout(700); assert pg.locator('.mmbox').count()==1 and pg.evaluate("document.getElementById('toast').hidden"),'old message'
    pg.keyboard.press('Escape'); go('sofia'); assert pg.locator('#rtAdd').count()==0
    # A7
    pg.evaluate("document.documentElement.setAttribute('data-theme','dark')"); go('sofia-counting-ce1')
    C="""()=>{const P=s=>(s.match(/[\\d.]+/g)||[]).map(Number), L=c=>{const f=v=>{v/=255; return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)}; return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])}, o=[]; document.querySelectorAll('#modPg *').forEach(e=>{if(![...e.childNodes].some(n=>n.nodeType==3&&n.data.trim())||!e.offsetWidth||e.closest('button:disabled'))return; let x=e,b; while(x){b=P(getComputedStyle(x).backgroundColor); if(b.length==3||b[3]===1)break; x=x.parentElement;} const f=P(getComputedStyle(e).color), a=L(f), z=L(b||[255,255,255]), k=(Math.max(a,z)+.05)/(Math.min(a,z)+.05); if(k<4.5)o.push([k.toFixed(1),e.textContent.slice(0,30)]);}); return o}"""
    a=pg.evaluate(C); assert not a,(z,a[:5]); go('sofia-cellar-e1s1'); a=pg.evaluate(C); assert not a,(z,a[:5])
    assert not errs,errs; b.close(); return z
if __name__=='__main__':
  with ProcessPoolExecutor(3) as ex: print('every screen OK',list(ex.map(run,[(360,740),(393,852),(852,393),(780,860),(1440,900)])))

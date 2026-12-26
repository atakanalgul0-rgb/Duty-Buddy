# Run with the repo's index.html served on :8768.
# RULE: one green, one red, one amber, one light tint of each. A sale is not a problem, so sold bottles are never red. Yellow text must be readable.
import re,os
from playwright.sync_api import sync_playwright
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','index.html')).read()
OLD='1f7a4d c0392b a32818 8f1d14 b4372c 9b2c1f d9473d 7a4f06 7a5200 7a5a00 b7791f c98a12 55657f dcefe5 ddf1e6 eaf7ef fde9e7 fbe3e1 f8ddd7 fde4e1 fde8e4 f6e6bd fff7dc fff8e6 fde7c8 fbe9d6'.split()
bad=[c for c in OLD if re.search('#'+c+r'\b',s,re.I)]; assert not bad,('old colours are back, use the set in CLAUDE.md',bad)
lum=lambda h:sum(w*((v/12.92) if v<=.03928 else ((v+.055)/1.055)**2.4) for w,v in zip((.2126,.7152,.0722),(int(h[i:i+2],16)/255 for i in (1,3,5))))
cr=lambda a,b:(max(lum(a),lum(b))+.05)/(min(lum(a),lum(b))+.05)
for ink,bg in (('#0B6B5C','#FFFFFF'),('#B3261E','#FFFFFF'),('#8A5A00','#FFFFFF'),('#5B6B67','#FFFFFF'),('#0B6B5C','#E0F2EA'),('#B3261E','#FBE6E3'),('#8A5A00','#FFF3D6'),('#5B6B67','#EEF1F0'),('#FF9C8E','#0F1716'),('#F2B23E','#0F1716'),('#6FD3BA','#0F1716')): assert cr(ink,bg)>=4.5,(ink,bg,cr(ink,bg))
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    for sch in ('light','dark'):
        c=b.new_context(viewport={'width':393,'height':852},color_scheme=sch); c.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}"); c.route("**/fonts.*/**",lambda r:r.abort()); g=c.new_page(); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(2500)
        g.evaluate("()=>{const c=__T.getS().chats.sofia,i=c.inv.filter(x=>x.code&&x.qty>3)[0];c.log=c.log||[];c.log.push({id:'q',date:new Date().toISOString().slice(0,10),ts:Date.now(),kind:'out',lines:[{code:i.code,name:i.name,qty:3}]});__T.save();location.hash='sofia-reports'}"); g.wait_for_timeout(1200)
        col=g.evaluate("getComputedStyle([...document.querySelectorAll('.mr .mt div')].find(d=>/Bottles/.test(d.innerText)).querySelector('b')).color"); assert col=='rgb(20, 32, 31)',(sch,col)
        g.wait_for_timeout(4500); g.evaluate("location.hash='sofia-margin'"); g.wait_for_timeout(900); cs=set(g.evaluate("[...document.querySelectorAll('#modPg b')].filter(x=>/^\\d+%$/.test(x.innerText)).map(x=>getComputedStyle(x).color)")); assert cs and 'rgb(232, 163, 23)' not in cs and ('rgb(11, 107, 92)' in cs)==(sch=='light'),(sch,cs)
        # a coloured count row: the wine name can be read in light and dark
        u=g.evaluate("()=>{const c=__T.getS().chats.sofia,r=__T.celStore(c),i=c.inv.filter(x=>x.code&&x.qty>3)[0],u=r.units.filter(u=>u.b==='e')[0];r.units.forEach(x=>x.sh.forEach(h=>{h.w=[]}));u.sh[0].w=[{id:'t',wid:i.id,n:i.name,q:4}];r.mc=null;location.hash='sofia-counting-c'+u.id;return u.id}"); g.wait_for_timeout(700)
        g.locator('#modPg input').first.fill('99'); g.wait_for_timeout(500); x=g.evaluate("(()=>{const r=document.querySelector('#modPg input').closest('.card');return [getComputedStyle(r).backgroundColor,getComputedStyle(r.querySelector('b')).color]})()"); assert x==['rgb(255, 243, 214)','rgb(20, 32, 31)'],(sch,x)
        c.close()
    assert not errs,errs; print('one-colour-set OK'); b.close()

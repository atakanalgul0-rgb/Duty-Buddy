# Run: python3 -m http.server 8768 in repo root, then python3 tests/backup-back.py
# Rule 54: the steps of the 22 Dec phone video: Backup page on the Huawei app, and coming back to the same place.
import sys, zipfile, io, json
from playwright.sync_api import sync_playwright
OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/'
UA="Mozilla/5.0 (Phone; OpenHarmony 5.0; ArkWeb/4.1.6.1) AppleWebKit/537.36 Chrome/114.0 Mobile Safari/537.36 HarmonyOS"
PICK="""window.__no=true; (function(){var P=window.FileSystemDirectoryHandle&&FileSystemDirectoryHandle.prototype; if(!P)return; var g=P.getFileHandle;
P.queryPermission=async()=>'prompt'; P.requestPermission=async()=>'prompt'; P.getFileHandle=async function(){if(window.__no){var e=new Error('no');e.name='NotAllowedError';throw e;} return g.apply(this,arguments);};
window.showDirectoryPicker=function(){return navigator.storage.getDirectory();};})();"""
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]; ctx=b.new_context(viewport={'width':412,'height':640},user_agent=UA)
    ctx.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){};"+PICK)
    pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.route("**/fonts.*/**",lambda r:r.abort()); pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(7500)
    top=lambda q: pg.evaluate("(q)=>Math.round(document.querySelector(q).scrollTop)",q)
    def scr(q,y): pg.evaluate("([q,y])=>{document.querySelector(q).scrollTop=y}",[q,y]); pg.wait_for_timeout(250); return top(q)
    vis=lambda: pg.evaluate("()=>{const o=document.getElementById('printOv'),s=document.getElementById('setPg');return [!o.hidden?o.querySelector('.pbar div').innerText:'',!!(s&&!s.hidden),location.hash]}")
    back=lambda: (pg.evaluate("()=>document.querySelector('#printOv > [data-gb]').click()"),pg.wait_for_timeout(500))
    # 1 Sofia's page: leave to the chat list, open it again = same place
    pg.evaluate("location.hash='sofia'"); pg.wait_for_timeout(500); pg.evaluate("location.hash='sofia-info'"); pg.wait_for_timeout(600); assert top('#info')<5
    pg.click('.moreb'); pg.wait_for_timeout(300)  # the long version of the page
    y=scr('#info',600); assert y>300,y
    for h in ('sofia','','sofia','sofia-info'): pg.evaluate("(h)=>{location.hash=h}",h); pg.wait_for_timeout(500)
    assert abs(top('#info')-y)<8,('info page went to the top',y,top('#info'))
    # a page inside: open, scroll, go to the chat list, open again
    pg.evaluate("location.hash='sofia-counting'"); pg.wait_for_timeout(600); ym=scr('#modPg',500); assert ym>200
    for h in ('sofia-info','','sofia-info','sofia-counting'): pg.evaluate("(h)=>{location.hash=h}",h); pg.wait_for_timeout(500)
    assert abs(top('#modPg')-ym)<8,('module page went to the top',ym,top('#modPg'))
    # 2 Settings keeps its place
    pg.evaluate("location.hash=''"); pg.wait_for_timeout(500); pg.evaluate("()=>document.querySelector('[data-t=set]').click()"); pg.wait_for_timeout(500)
    ys=scr('#setPg .sbody',9999); assert ys>100
    row=lambda t: (pg.evaluate("(t)=>[...document.querySelectorAll('#setPg .srow')].filter(b=>b.innerText.indexOf(t)===0)[0].click()",t),pg.wait_for_timeout(500))
    row('Last problems'); pg.evaluate("()=>document.querySelector('#setPg .sbar button').click()"); pg.wait_for_timeout(300); assert abs(top('#setPg .sbody')-ys)<8,('settings',ys,top('#setPg .sbody'))
    # 3 Settings > Backup > Copy backup as text > back > back
    row('Backup'); assert vis()[0]=='Backup',vis(); yb=scr('#printOv .info',330)
    pg.evaluate("()=>[...document.querySelectorAll('#printOv .info button')].filter(b=>b.innerText.trim()==='Copy backup as text')[0].click()"); pg.wait_for_timeout(700); assert vis()[0]=='Copy or paste as text',vis()
    back(); assert vis()[0]=='Backup',('back from the text page must show Backup',vis()); assert abs(top('#printOv .info')-yb)<8,(yb,top('#printOv .info'))
    back(); v=vis(); assert v[0]=='' and v[1],('back from Backup must show Settings',v); assert abs(top('#setPg .sbody')-ys)<8
    row('Backup')
    # 4 a folder the app may not open is not a failed backup
    n0=pg.evaluate("window.__T.getS().chats.sofia.msgs.length")
    for t in ('Choose folder','Check now'):
        pg.evaluate("(t)=>[...document.querySelectorAll('#printOv .info button')].filter(b=>b.innerText.trim()===t)[0].click()",t); pg.wait_for_timeout(1200)
        ts=pg.inner_text('#toast'); assert 'problem' not in ts.lower() and 'good' in ts,ts
    assert pg.evaluate("window.__T.getS().chats.sofia.msgs.length")==n0,'Sofia posted a backup alarm'
    t=pg.inner_text('#printOv .info'); assert 'Not possible in this phone app' in t and 'needs permission' not in t and 'BACKUP FOLDER' not in t.upper(),t[:500]
    scr('#printOv .info',0); pg.screenshot(path=OUT+'bb1.png')
    # a folder that works although the phone always answers 'prompt' is used
    pg.evaluate("window.__no=false; [...document.querySelectorAll('#printOv .info button')].filter(b=>b.innerText.trim()==='Check now')[0].click()"); pg.wait_for_timeout(1500); assert 'Duty Buddy backup latest.json, checked' in pg.inner_text('#printOv .info')
    # 5 Save backup file: page address + code, then the browser makes the ZIP and it restores
    pg.evaluate("()=>[...document.querySelectorAll('#printOv .info button')].filter(b=>b.innerText.trim()==='Save backup file')[0].click()"); pg.wait_for_selector('#fileSheet',timeout=8000); pg.wait_for_timeout(300); pg.screenshot(path=OUT+'bb2.png')
    assert not pg.evaluate("localStorage.getItem('dutybuddy.lastfile')"),'marked as saved before anything was copied'
    L=pg.evaluate("()=>[...document.querySelectorAll('#fileSheet button')].filter(b=>b._link).map(b=>b._link)"); assert len(L)==2 and '#' not in L[0],[x[:60] for x in L]
    pg.click('#fileSheet button:has-text("Copy file code")'); pg.wait_for_timeout(300); assert pg.evaluate("localStorage.getItem('dutybuddy.lastfile')"); print('code KB',len(L[1])//1024)
    c2=b.new_context(accept_downloads=True,viewport={'width':412,'height':640}); g=c2.new_page(); g.goto(L[0]); g.wait_for_timeout(300); assert 'Paste the file code' in g.inner_text('#h'); g.fill('#t',L[1]); g.click('#b'); g.wait_for_selector('#b:has-text("Download")',timeout=8000)
    with g.expect_download() as d: g.click('#b')
    d.value.save_as(OUT+'bb.zip'); z=zipfile.ZipFile(OUT+'bb.zip'); assert z.testzip() is None; o=json.loads(z.read('backup.json')); assert len(o['chats']['sofia']['inv'])==pg.evaluate("window.__T.getS().chats.sofia.inv.length"); print(d.value.suggested_filename)
    assert not errs,errs; print('OK backup-back'); b.close()

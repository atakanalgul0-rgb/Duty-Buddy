# Run: python3 -m http.server 8768 in repo root, then python3 tests/backup-auto.py
# Rule 17: the hourly backup is written, read back and compared; a mismatch shows a warning and keeps the last good copy.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    ctx=b.new_context(viewport={'width':390,'height':780}); ctx.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(2500)
    q0=pg.evaluate("window.__T.getS().chats.sofia.inv[0].qty")
    r=pg.evaluate("window.__T.bkAuto(true)"); assert r['ok'] and r['phone'],r
    s=pg.evaluate("window.__T.bkSt()"); assert s['phone']['ok'] and s['phone']['good']==s['phone']['t'] and s['hash'],s
    n=pg.evaluate("new Promise(function(res){var q=indexedDB.open('dutybuddy.snaps',1); q.onsuccess=function(){var g=q.result.transaction('s').objectStore('s').getAll(); g.onsuccess=function(){res(g.result.filter(function(x){return x.label==='Hourly backup';}).length);};};})"); assert n==1,n
    assert pg.evaluate("window.__T.getS().chats.sofia.inv[0].qty")==q0,'backup changed stock'
    # a mismatch is reported and the last good copy is kept
    pg.evaluate("window.__BKFAIL=1"); good=s['phone']['good']; pg.wait_for_timeout(50)
    r=pg.evaluate("window.__T.bkAuto(false)"); assert not r['ok'] and not r['phone'],r
    s2=pg.evaluate("window.__T.bkSt()"); assert s2['phone']['ok'] is False and s2['phone']['good']==good,s2
    assert 'Backup failed' in pg.evaluate("JSON.stringify(window.__T.getS().chats.sofia.msgs.slice(-2))")
    pg.evaluate("window.__BKFAIL=0")
    # health card draws three rows
    pg.evaluate("window.__T.openBackup()"); pg.wait_for_timeout(500)
    t=pg.evaluate("document.getElementById('printOv').innerText").lower(); assert 'backup health' in t and 'on this phone' in t and 'cloud copy' in t and 'check now' in t,t[:300]
    assert not errs,errs[:3]
    print('backup auto OK')

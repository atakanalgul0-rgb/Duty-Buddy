# Run with the repo's index.html served on :8768.
# RULE: a backup must be able to leave the phone without any file download: "Copy backup as text" (packData),
# and "Paste data" (unpackData + applyPacked) must bring stock and the change log back on a clean install.
from playwright.sync_api import sync_playwright
def boot(b):
    pg=b.new_context(viewport={'width':420,'height':860}).new_page(); pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.errs=[]; pg.on('pageerror',lambda e:pg.errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    return pg
with sync_playwright() as p:
    b=p.chromium.launch()
    a=boot(b)
    # change some stock through a real stock command so the change log has entries
    a.evaluate("""()=>{const T=window.__T;const c=T.getS().chats.sofia;const it=c.inv.filter(i=>i.qty>=3)[0]; it.qty=it.qty-1; T.save(); window.__mark=[it.id,it.qty]; const L=T.chgLoad(); L.e.push([Date.now(),'sofia','test entry']); T.chgStore();}""")
    sig=a.evaluate("()=>{const c=window.__T.getS().chats.sofia;return [c.inv.length,c.inv.reduce((s,i)=>s+(+i.qty||0),0),window.__T.chgLoad().e.length]}")
    code=a.evaluate("()=>window.__T.packData()")
    assert code.startswith('DB1:') or code.startswith('DB0:'), code[:10]
    # a brand-new install: nothing stored
    c=boot(b)
    before=c.evaluate("()=>{const c=window.__T.getS().chats.sofia;return [c.inv.length,c.inv.reduce((s,i)=>s+(+i.qty||0),0)]}")
    n=c.evaluate("async (code)=>{const o=await window.__T.unpackData(code); return window.__T.applyPacked(o)}",code)
    after=c.evaluate("()=>{const c=window.__T.getS().chats.sofia;return [c.inv.length,c.inv.reduce((s,i)=>s+(+i.qty||0),0),window.__T.chgLoad().e.length]}")
    assert n>0, 'nothing restored'
    assert after[:2]==sig[:2], ('STOCK NOT RESTORED',sig,after)
    assert after[2]==sig[2], ('CHANGE LOG NOT RESTORED',sig,after)
    # a damaged text must be refused, not loaded
    bad=c.evaluate("async (code)=>{try{await window.__T.unpackData(code.slice(0,40));return 'loaded'}catch(e){return 'refused'}}",code)
    assert bad=='refused', bad
    # backup screen offers the text copy
    c.evaluate("()=>window.__T.openBackup()"); c.wait_for_timeout(300)
    txt=c.evaluate("()=>document.getElementById('printOv').innerText")
    assert 'Copy backup as text' in txt, txt[:200]
    assert not a.errs and not c.errs, (a.errs,c.errs)
    print('backup text rule OK',sig,after)

# Checklist ideas, lines 1 and 2: two lines come once into lists that are already saved; own lines, ticks and removed lines stay.
from playwright.sync_api import sync_playwright
INIT="window.__DB_TEST__=function(t){window.__T=t;}"
N1='Date written on every wine opened today'; N2='Dates on the open bottles checked, old ones tasted or taken out'
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':393,'height':852}); ctx.add_init_script(INIT); pg=ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    U='http://localhost:8768/index.html#chloe-checklist'; pg.goto(U); pg.wait_for_timeout(4000)
    cf=lambda: pg.evaluate("window.__T.getS().chats.chloe.chkCfg")
    c=cf(); assert c['close'].count(N1)==1 and c['open'].count(N2)==1 and N2 in pg.locator('#modView').inner_text()
    # a phone with its own saved lists and ticks from before
    pg.evaluate("""()=>{const c=window.__T.getS().chats.chloe; c.chkCfg={openAt:'18:00',closeAt:'',open:['My own line','Glassware polished'],close:['Doors and storage locked'],next:['Napkins folded for tomorrow']}; const d=Object.keys(c.chkDay).pop(); c.chkDay[d]={open:{'Glassware polished':true},close:{},next:{},note:'hello'}; window.__T.save();}""")
    pg.wait_for_timeout(400); pg.reload(); pg.wait_for_timeout(4000); c=cf()
    assert c['open']==['My own line','Glassware polished',N2] and c['close']==['Doors and storage locked',N1] and c['next']==['Napkins folded for tomorrow'] and c['openAt']=='18:00',c
    d=pg.evaluate("Object.values(window.__T.getS().chats.chloe.chkDay).pop()"); assert d['open'].get('Glassware polished') is True and d['note']=='hello'
    # taken out by hand: it does not come back
    pg.evaluate("()=>{const c=window.__T.getS().chats.chloe; c.chkCfg.open.pop(); window.__T.save();}"); pg.wait_for_timeout(400); pg.reload(); pg.wait_for_timeout(4000); assert cf()['open']==['My own line','Glassware polished']
    assert not errs,errs; b.close()
print('PASS checklist-lines')

# App improvements E: one message a day after the sales: what was sold and what should be left. It never changes stock.
from playwright.sync_api import sync_playwright
INIT="window.__DB_TEST__=function(t){window.__T=t;}"
SET="""()=>{const c=window.__T.getS().chats.sofia; const P=(n,t,q,g)=>{const i=c.inv.filter(x=>x.type===t&&x.menu&&x.code&&!x.__u)[0]; i.__u=1; i.name=n; i.type=t; i.size=750; i.qty=q; i.open=0; i.glass=!!g; delete i.gml; return [i.id,i.code];};
 c.ml={}; const r={moet:P('Test Moet Brut','Sparkling',10,1),red:P('Test Red Five','Red',6,1),white:P('Test White Bottle','White',2,0),no:P('Test Not Sold','White',9,1)}; c.inv.forEach(i=>delete i.__u); c.log=[]; window.__T.save(); return r;}"""
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':393,'height':852},timezone_id='Asia/Dubai'); ctx.add_init_script(INIT); pg=ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8768/index.html#sofia'); pg.wait_for_timeout(4500); I=pg.evaluate(SET)
    def say(t):
        pg.fill('#text',t); pg.click('.send')
        ok=pg.locator('#msgs .btn',has_text='Confirm sold').last; ok.wait_for(timeout=15000); ok.click(); pg.wait_for_timeout(700)
    cs=lambda: pg.evaluate("window.__T.getS().chats.sofia.msgs.filter(m=>m.cs).length")
    row=lambda k: pg.locator('.csr[data-cs="%s"]'%I[k][0])
    qty=lambda k: pg.evaluate("i=>{const x=window.__T.getS().chats.sofia.inv.find(y=>y.id===i); return [x.qty,x.open||0];}",I[k][0])
    assert cs()==0,'no sales, no message'
    u0=pg.evaluate("window.__T.getS().chats.sofia.unread")
    # Moet: 10 in stock, sold 1 bottle and 3 glasses, 6 glasses in a bottle
    say('Sold\n1 %s\n3 %s glasses'%(I['moet'][1],I['moet'][1])); assert cs()==1
    t=row('moet').inner_text(); assert '8 closed bottles and 1 open bottle with 3 glasses' in t and 'sold 1 bottle and 3 glasses' in t,t
    # a red has 5 glasses in a bottle
    say('Sold\n6 %s glasses'%I['red'][1]); t=row('red').inner_text(); assert '4 closed bottles and 1 open bottle with 4 glasses' in t,t
    # sold again the same day: the same line, the same message; not sold: not there
    say('Sold\n1 %s'%I['moet'][1]); assert cs()==1 and row('moet').count()==1; t=row('moet').inner_text(); assert 'sold 2 bottles and 3 glasses' in t and '7 closed bottles' in t,t
    assert row('no').count()==0
    # only by the bottle stands under the glass wines; it is at 85 now, so it is said at the bottom with the two buttons
    say('Sold\n1 %s'%I['white'][1]); ids=pg.eval_on_selector_all('.csr','e=>e.map(x=>x.dataset.cs)'); assert ids==[I['moet'][0],I['red'][0],I['white'][0]],ids
    assert 'Test White Bottle' in pg.locator('.cslow').inner_text() and pg.get_by_role('button',name='86 list',exact=True).count() and pg.get_by_role('button',name='Order list',exact=True).count()
    assert pg.evaluate("window.__T.getS().chats.sofia.unread")==u0,'no badge'
    # Correct
    row('red').get_by_role('button',name='Correct').click(); assert '\u2713 Correct' in row('red').inner_text()
    # Different: 6 closed instead of 7, the stock stays
    q0=qty('moet'); row('moet').get_by_role('button',name='Different').click(); bx=pg.locator('.mmbox'); bx.get_by_label('Closed bottles').fill('6'); bx.get_by_label('Glasses in the open bottle').fill('3'); bx.get_by_role('button',name='Save').click(); pg.wait_for_timeout(300)
    bx=pg.locator('.mmbox'); assert '1 bottle less' in bx.inner_text(),bx.inner_text(); assert qty('moet')==q0
    bx.get_by_role('button',name='Count it later').click(); assert 'Different: 6 closed bottles' in row('moet').inner_text() and qty('moet')==q0
    assert '1 bottle less' in str(pg.evaluate("i=>window.__T.csOpen(window.__T.getS().chats.sofia,i)",I['moet'][0]))
    # kept after closing
    pg.wait_for_timeout(500); pg.reload(); pg.wait_for_timeout(4500); assert cs()==1 and '\u2713 Correct' in row('red').inner_text() and 'Different: 6' in row('moet').inner_text()
    pg.screenshot(path='/tmp/s.png')
    # shown in the recount
    pg.evaluate("""i=>{const T=window.__T,c=T.getS().chats.sofia,r=T.cntStore(c); T.mcUnits(r); T.cnFinish(c,r); location.hash='sofia-counting-rec';}""",I['moet'][0]); pg.wait_for_timeout(1200)
    k=pg.locator('[data-rc="%s"]'%I['moet'][0])
    if k.count(): assert 'Marked different after the sales of' in k.inner_text()
    else: raise SystemExit('recount row missing: '+pg.evaluate("location.hash")+pg.locator('#modView').inner_text()[:300])
    pg.evaluate("location.hash='sofia'"); pg.wait_for_timeout(900)
    # a sale that was not written: the normal card, stock only after Confirm, then the line is solved
    row('moet').get_by_role('button',name='What happened?').click(); pg.locator('.mmbox').get_by_role('button',name='A sale was not written').click(); pg.locator('#msgs .btn',has_text='Confirm sold').last.wait_for(timeout=15000); assert qty('moet')==q0
    pg.locator('#msgs .btn',has_text='Confirm sold').last.click(); pg.wait_for_timeout(700); assert qty('moet')==[q0[0]-1,q0[1]]; t=row('moet').inner_text(); assert 'Solved' in t and 'sold 3 bottles' in t,t
    # Undo of that sale corrects the message
    pg.fill('#text','undo'); pg.click('.send'); pg.locator('#msgs .msg',has_text='Undone.').last.wait_for(timeout=15000); t=row('moet').inner_text(); assert qty('moet')==q0 and 'sold 2 bottles and 3 glasses' in t and '7 closed bottles' in t,t
    # wastage opens the wastage card with the number, and changes nothing by itself
    row('moet').get_by_role('button',name='What happened?').click(); pg.locator('.mmbox').get_by_role('button',name='Wastage').click(); pg.locator('#msgs .msg',has_text='Please check this wastage').last.wait_for(timeout=15000); assert 'Please check this wastage' in pg.locator('#msgs').inner_text() and 'Test Moet Brut \u00b7 1 bottle' in pg.locator('#msgs').inner_text(); assert qty('moet')==q0
    # words
    W=lambda x,q,o: pg.evaluate("a=>window.__T.csWords(a[0],a[1],a[2])",[x,q,o]); assert W(51,6,1)=='8 closed bottles and 1 open bottle with 3 glasses' and W(6,6,1)=='1 closed bottle' and W(0,5,1)=='0 bottles' and W(10,5,0)=='2 bottles' and W(1,5,1)=='1 open bottle with 1 glass'
    # every sale undone: no message
    pg.evaluate("()=>{const c=window.__T.getS().chats.sofia; c.log=[]; window.__T.save();}"); assert cs()==0
    assert pg.evaluate("document.documentElement.scrollWidth<=innerWidth"); assert not errs,errs; b.close()
print('PASS after-sales')

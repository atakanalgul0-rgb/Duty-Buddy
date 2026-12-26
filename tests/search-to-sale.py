# T1: a wine found on the main page opens its own page; Sold, Add and Transfer there only make the normal card. Stock changes only after the card is confirmed.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    for size in ((393,852),(360,640),(1000,800)):
        c=b.new_context(viewport={'width':size[0],'height':size[1]}); c.add_init_script("localStorage.setItem('dutybuddy.tour','1'); window.__DB_TEST__=function(t){window.__T=t;}"); g=c.new_page(); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(3500)
        g.evaluate("()=>{var c=__T.getS().chats.sofia;window.w=c.inv.filter(i=>i.qty>3&&i.code&&i.menu&&!i.glass)[0];}"); n,q=g.evaluate("[w.name,w.qty]")
        for act,word in (('sold','sold'),('add','add to stock'),('transfer','transfer')):
            g.evaluate("location.hash=''"); g.wait_for_timeout(500)
            if g.locator('#listSearch').count() and not g.locator('#listSearch').is_visible() or not g.locator('#listView input').first.is_visible(): g.locator('#listView [aria-label*="earch"]').last.click(); g.wait_for_timeout(400)
            i=g.locator('#listView input').first; i.fill(n); g.wait_for_timeout(700); g.locator('#listView .gsr',has_text=n).first.click(); g.wait_for_timeout(600)
            assert g.locator('#winePg').is_visible(),'the page of the wine opens'; x=g.locator('#winePg [data-act="%s"]'%act); assert x.is_visible()
            r=x.bounding_box(); assert r['y']+r['height']<=size[1] and r['x']+r['width']<=size[0]; x.click(); g.wait_for_timeout(3000)
            assert g.locator('#winePg').count()==0; m=g.evaluate("__T.getS().chats.sofia.msgs.slice(-2).map(m=>m.text||'')"); assert g.evaluate("w.code") in m[0] and word in m[0],m
            assert g.evaluate("__T.getS().chats.sofia.inv.find(i=>i.code===w.code).qty")==q,('nothing changes before the card is confirmed',act); k='Confirm sold' if act=='sold' else ('Confirm' if act=='add' else 'Save'); assert g.locator('#msgs button',has_text=k).count(),(act,m)
        # a wine sold by the glass asks first: a glass is never booked as a bottle (rule 1)
        for gl in (1,0):
            g.evaluate("()=>{var c=__T.getS().chats.sofia; __T.wineOpen(c,c.inv.filter(i=>i.qty>3&&i.code&&i.menu&&i.glass)[0],()=>{})}"); g.wait_for_timeout(300); g.locator('#winePg [data-act="sold"]').click(); g.locator('[data-gl="%d"]'%gl).click(); g.wait_for_timeout(2500)
            t=g.locator('#msgs').inner_text().split('Check, then I take it out of stock.')[-1]; assert ('Glass' in t)==bool(gl) and ('Bottle' in t)==(not gl),(gl,t)
        c.close()
    # a view-only link has no buttons
    assert "if(!VIEWONLY){var go=function(kd,gl)" in open('index.html',encoding='utf-8').read()
    assert not errs,errs; b.close()
print('PASS search-to-sale')

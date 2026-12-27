# T3: Large makes everything 20% bigger, on every phone at least 320 px wide, nothing runs out of the screen, and it stays after closing.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    for w,h,want in ((393,852,1.2),(360,780,1.12),(412,915,1.2),(884,1000,1.2)):
        c=b.new_context(viewport={'width':w,'height':h},screen={'width':w,'height':h},is_mobile=True,has_touch=True); c.add_init_script("localStorage.setItem('dutybuddy.tour','1'); window.__DB_TEST__=function(t){window.__T=t;}"); g=c.new_page(); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(3500)
        assert g.evaluate("[TZN,innerWidth]")==[1,w]; g.evaluate("__T.openSettings()"); g.wait_for_timeout(500); r=g.locator('#setPg button',has_text='Text size'); r.scroll_into_view_if_needed(); r.click(position={'x':20,'y':20}); g.wait_for_timeout(1300)
        z,iw=g.evaluate("[TZN,innerWidth]"); assert abs(z-want)<.02 and abs(iw-w/z)<=1.5 and iw>=319,(w,z,iw); assert 'Large' in r.inner_text()
        g.reload(); g.wait_for_timeout(3500); assert g.evaluate("innerWidth")==iw
        for u in ('','sofia','sofia-info','sofia-stock','sofia-counting','sofia-cellar','sofia-margin','hana-bookings','hana-seating','elena-rota','marco-chefmenu','admin-reports','leo-guests','omar-transfers'):
            g.evaluate("u=>{location.hash=u}",u); g.wait_for_timeout(500); assert g.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(w,u)
        g.evaluate("location.hash=''"); g.wait_for_timeout(400); bt=g.locator('#tabBar button').last.bounding_box(); assert bt['x']+bt['width']<=iw+1
        g.evaluate("__T.openSettings()"); g.wait_for_timeout(400); r=g.locator('#setPg button',has_text='Text size'); r.scroll_into_view_if_needed(); r.click(position={'x':20,'y':20}); g.wait_for_timeout(1200); assert g.evaluate("innerWidth")==w
        c.close()
    # a computer has its own zoom: no row there
    c=b.new_context(viewport={'width':1200,'height':800}); c.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}"); g=c.new_page(); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(3000); g.evaluate("__T.openSettings()"); g.wait_for_timeout(400); assert g.locator('#setPg button',has_text='Text size').count()==0
    assert not errs,errs; b.close()
print('PASS text-size')

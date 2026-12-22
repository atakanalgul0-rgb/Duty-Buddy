# Run: python3 -m http.server 8768 in repo root, then python3 tests/wide-list.py
# Rule 56: on a wide (unfolded) screen the tab bar shows and the list scrolls before a chat is chosen.
from playwright.sync_api import sync_playwright
J="""()=>{const s=document.getElementById('listScroll'),t=document.getElementById('tabBar').getBoundingClientRect(),l=document.getElementById('listView').getBoundingClientRect();
s.scrollTop=99999;const m=s.scrollTop,c=document.getElementById('chatList').getBoundingClientRect().bottom,o=s.scrollHeight>s.clientHeight+1;s.scrollTop=0;
const e=document.elementFromPoint(t.left+t.width/2,t.top+t.height/2);
return {ok:t.top>0&&t.bottom<=innerHeight+.5&&Math.abs(l.height-innerHeight)<1.5&&!!(e&&e.closest('#tabBar'))&&(!o||m>0)&&c<=t.top+.5&&t.right<=l.right+.5,t:[t.top,t.bottom],l:l.height,m,c,o,ih:innerHeight}}"""
bad=[]
def chk(pg,n):
    r=pg.evaluate(J)
    if not r['ok']: bad.append((n,r))
with sync_playwright() as p:
    b=p.chromium.launch()
    for W,H in ((700,560),(820,540),(1000,720),(1280,800)):
        pg=b.new_page(viewport={'width':W,'height':H}); pg.route("**/fonts.*/**",lambda r:r.abort())
        pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6500)
        if pg.get_by_text('Skip',exact=True).count(): pg.get_by_text('Skip',exact=True).first.click(); pg.wait_for_timeout(500)
        chk(pg,(W,'open'))
        if W==820:
            pg.mouse.move(100,300); pg.mouse.wheel(0,250); pg.wait_for_timeout(500)
            if pg.evaluate("document.getElementById('listScroll').scrollTop")<50: bad.append('the list does not scroll')
            pg.screenshot(path='/tmp/w1.png')
        pg.locator('#chatList .row').nth(1).click(); pg.wait_for_timeout(700); chk(pg,(W,'chat'))
        pg.go_back(); pg.wait_for_timeout(700); chk(pg,(W,'back to list'))
        pg.set_viewport_size({'width':400,'height':800}); pg.wait_for_timeout(600)
        if W in (700,1000): pg.locator('#backBtn').click()
        else: pg.go_back()
        pg.wait_for_timeout(700)
        if pg.evaluate("document.getElementById('app').dataset.v")!='list': bad.append((W,'folded: back does not lead to the list'))
        chk(pg,(W,'folded'))
        pg.set_viewport_size({'width':W,'height':H}); pg.wait_for_timeout(600); chk(pg,(W,'unfolded'))
        pg.close()
assert not bad,bad
print('wide list OK')

# Run: python3 -m http.server 8768 in repo root, then python3 tests/tabbar-fit.py
# The glass tab bar (full and shrunk) must hold all 5 buttons, Settings included, on every phone width.
from playwright.sync_api import sync_playwright
bad=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for W in (320,360,390,412,430):
        pg=b.new_page(viewport={'width':W,'height':880}); pg.route("**/fonts.*/**",lambda r:r.abort())
        pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1200)
        for cls in ('','mini'):
            pg.evaluate("(c)=>document.getElementById('tabBar').classList.toggle('mini',c==='mini')",cls); pg.wait_for_timeout(500)
            r=pg.evaluate("(()=>{const t=document.getElementById('tabBar'),r=t.getBoundingClientRect(),k=[...t.children].map(x=>x.getBoundingClientRect());return [r.left,r.right,k[0].left,k[k.length-1].right]})()")
            if r[2]<r[0]-0.5 or r[3]>r[1]+0.5: bad.append((W,cls,r))
        r=pg.evaluate("(()=>{const s=document.getElementById('listScroll'); s.scrollTop=99999; const t=document.getElementById('tabBar').getBoundingClientRect(), l=document.getElementById('chatList').getBoundingClientRect(); return [l.bottom,t.top]})()")
        if r[0]>r[1]+0.5: bad.append((W,'last manager hidden under the tab bar',r))
        pg.close()
assert not bad,bad
print('tab bar fits OK')

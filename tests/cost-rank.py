# Typed wine questions are answered by the app itself: count + name filter + cheapest / most expensive / stock / price limits
from playwright.sync_api import sync_playwright
def skip(pg):
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':400,'height':800}).new_page(); pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6500); skip(pg)
    pg.evaluate("()=>{location.hash='#sofia'}"); pg.wait_for_timeout(600)
    pg.evaluate("()=>{const c=window.__T.getS().chats.sofia; c.inv.forEach(i=>{i.cost=0}); [['QRA',11],['QRB',22],['QRC',33]].forEach((x,k)=>{const it=c.inv[k]; it.cost=x[1]; it.price='100'; it.name='Qrank '+x[0]+' Zinfandel'; it.type='Red'; it.qty=5+k;}); c.inv.filter(i=>/chardonnay/i.test(i.name)).slice(0,3).forEach((i,k)=>{i.cost=50+k; i.price='200';});}")
    def ask(q):
        n0=pg.evaluate("()=>window.__T.getS().chats.sofia.msgs.length")
        pg.fill('#text',q); pg.click('button.send'); pg.wait_for_timeout(3000)
        return pg.evaluate("(n)=>window.__T.getS().chats.sofia.msgs.slice(n).filter(m=>m.from==='bot').map(m=>(m.text||'')+' '+JSON.stringify(m.rows||[])).join(' | ')",n0)
    t=ask('Can you give me the ten wine name that cost price is cheapest'); print(t[:300])
    assert 'cheapest' in t and 'cost price' in t and t.index('Qrank QRA')<t.index('Qrank QRB')<t.index('Qrank QRC') and '11 AED' in t
    t=ask('2 most expensive zinfandel cost price'); assert t.startswith('2 most expensive Zinfandel') and 'QRC' in t and 'QRB' in t and 'QRA' not in t, t[:200]
    t=ask('give me 5 chardonnay'); assert t.startswith('5 Chardonnay') and t.count('Chardonnay')>=6, t[:200]
    t=ask('cheapest 3 chardonnay cost price'); assert 'cheapest Chardonnay by cost price' in t
    t=ask('zinfandel with stock over 5'); assert 'QRB' in t and 'QRC' in t and 'QRA' not in t, t[:300]
    t=ask('wines with a cost over 30%'); assert 'cost percentage' in t and 'over 30' in t, t[:200]
    t=ask('Opus One x 1 sold'); assert 'Opus One' in t and ' by ' not in t.split('.')[0], t[:200]
    print(errs); assert not errs; print('cost-rank OK')

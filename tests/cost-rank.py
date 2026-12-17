# Cheapest / most expensive by cost price (AED) is answered with names and costs, not a percentage list
from playwright.sync_api import sync_playwright
def skip(pg):
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':400,'height':800}).new_page(); pg.route("**/fonts.*/**",lambda r:r.abort())
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6500); skip(pg)
    def ask(q):
        pg.evaluate("()=>{location.hash='#sofia'}"); pg.wait_for_timeout(500)
        pg.fill('#text',q); pg.click('button.send'); pg.wait_for_timeout(2500)
        return pg.inner_text('body')
    pg.evaluate("()=>{const c=window.__T.getS().chats.sofia; c.inv.forEach((i,k)=>{i.cost=0}); [['QRA',11],['QRB',22],['QRC',33]].forEach((x,k)=>{const it=c.inv[k]; it.cost=x[1]; it.price='100'; it.name='Qrank '+x[0];});}")
    t=ask('Can you give me the ten wine name that cost price is cheapest'); print(t[-400:])
    assert 'cheapest wines by cost price' in t and 'Qrank QRA' in t and '11.00 AED' in t.replace(',','') or '11 AED' in t or '11.00 AED' in t
    t=ask('3 most expensive wines cost price'); assert 'most expensive wines by cost price' in t and 'Qrank QRC' in t
    t=ask('wines with a cost over 30%'); assert 'wines with a cost over 30%' in t
    print(errs); assert not errs; print('cost-rank OK')

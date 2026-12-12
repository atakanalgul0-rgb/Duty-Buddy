# Run with the repo's index.html served on :8768.
# RULE 9: event menus export as Food menu / Food menu with price / Beverage menu / Beverage menu with price.
# Without price there is no price in the file; with price there is. The PDF is a real PDF. Cost stays in the data, not in the screens.
from playwright.sync_api import sync_playwright
import re
with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_context(viewport={'width':420,'height':860}).new_page(); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    r=pg.evaluate("""async ()=>{
      const T=window.__T, m=T.cmGet(); T.emPull();
      const z=T.getS().chats.zara, items=T.emMenu(z).items;
      const f=items.filter(i=>i.t==='f'&&i.cat==='Cold'&&/Tataki/.test(i.n))[0];
      const bv=items.filter(i=>i.t==='b'&&i.cat==='Vodka'&&i.n==='Ketel One')[0];
      const e={id:'x',res:'Test dinner',date:'2026-12-12',time:'20:00',pax:12,f:{Cold:[T.emPick(f)]},b:{Vodka:[T.emPick(bv)]}};
      const out={n:m.items.length,v26:!!m.v26,tataki:[f.n,f.price,f.a],ketel:[bv.price,bv.pb,T.cmPrice(bv)],
        plain:T.emDoc(e,{t:'f'}), priced:T.emDoc(e,{t:'f',price:true}), bev:T.emDoc(e,{t:'b',price:true}), bevplain:T.emDoc(e,{t:'b'})};
      const bl=await T.emPdf(e,{t:'b',price:true}); const buf=new Uint8Array(await bl.arrayBuffer());
      out.pdfHead=String.fromCharCode(...buf.slice(0,5)); out.pdfEnd=String.fromCharCode(...buf.slice(-6)); out.pdfSize=buf.length;
      out.pdfText=new TextDecoder('latin1').decode(buf);
      out.hasF=T.emHas(e,'f'); out.hasB=T.emHas(e,'b'); return out;}""")
    assert r['v26'] and r['n']>250, r['n']
    assert r['tataki'][1]==165 and 'SE' in r['tataki'][2], r['tataki']
    assert r['ketel'][2]=='60 / 1,150', r['ketel']
    assert '165' not in re.sub(r'<style>.*?</style>','',r['plain'],flags=re.S) and 'Wagyu Beef Tataki' in r['plain'], 'plain food menu shows a price'
    assert 'Food menu' in r['plain'] and 'Beverage' not in r['plain'].split('</style>')[1].split('Ketel')[0], 'food menu leaks drinks'
    assert '165' in r['priced'] and 'Ketel One' not in r['priced'], 'priced food menu wrong'
    assert '60 / 1,150' in r['bev'] and '30 ml / bottle' in r['bev'], 'beverage with price wrong'
    assert '1,150' not in r['bevplain'] and 'Ketel One' in r['bevplain'], 'plain beverage menu wrong'
    assert r['pdfHead']=='%PDF-' and r['pdfEnd'].strip().endswith('%%EOF') and r['pdfSize']>3000, (r['pdfHead'],r['pdfEnd'],r['pdfSize'])
    assert 'Ketel One' in r['pdfText'] and '1,150' in r['pdfText'], 'pdf text missing'
    assert r['hasF'] and r['hasB']
    # the Export sheet offers exactly the four choices and no cost choice
    pg.evaluate("()=>{const T=window.__T; T.emExport({f:{Cold:[{id:'a',n:'A'}]},b:{Vodka:[{id:'b',n:'B'}]}});}")
    txt=pg.evaluate("()=>document.querySelector('.mmbox').innerText")
    for w in ['Food menu','Food menu with price','Beverage menu','Beverage menu with price']: assert w in txt, w
    assert 'cost' not in txt.lower(), 'cost option must stay hidden'
    # tap an option: preview opens with the round download button; tapping it saves a dated PDF
    pg.evaluate("()=>{[...document.querySelectorAll('.mmbox button')].filter(b=>b.innerText.trim()==='Beverage menu with price')[0].click()}")
    pg.wait_for_timeout(800)
    assert pg.evaluate("()=>!document.getElementById('printOv').hidden && !!document.querySelector('.emfab')"), 'no preview or no download button'
    with pg.expect_download(timeout=15000) as dl: pg.evaluate("()=>document.querySelector('.emfab').click()")
    fn=dl.value.suggested_filename
    assert re.match(r'Beverage menu with price \d{4}-\d\d-\d\d \d\d-\d\d\.pdf$',fn), fn
    assert not errs, errs
print('event menu export rule OK')

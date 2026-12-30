# Rules 102, 103: a checklist for every department, the name of who did it, a free list of fridges, dishes sold, the event sheet with pictures.
import re,subprocess,zipfile,io
from PIL import Image
from playwright.sync_api import sync_playwright
Image.new('RGB',(900,600),(200,180,160)).save('/tmp/ev.png')
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':393,'height':852},accept_downloads=True); c.add_init_script("window.__DB_TEST__=o=>{window.__T=Object.assign(window.__T||{},o)};localStorage.setItem('dutybuddy.tour','1')"); c.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort())
    pg=c.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e))); pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6000)
    go=lambda h:(pg.evaluate("h=>{location.hash=h}",h),pg.wait_for_timeout(450)); D=lambda x:pg.evaluate(x); day=D("()=>new Date().toLocaleDateString('en-CA')"); inv=D("()=>JSON.stringify(Object.values(__T.getS().chats).map(c=>c.inv))")
    D("()=>{__T.getS().chats.karim.staff=[{id:'a',name:'Ahmet Demir',pos:'Waiter',notes:[],leave:[]},{id:'b',name:'Ayşe Yıldız Çağ',pos:'Waiter',notes:[],leave:[]}]}")
    # the first tap asks who you are, the next ones do not
    go('elena-checklist'); pg.locator('.whor button').nth(0).click(); pg.wait_for_selector('#meIn'); pg.click('text=Ahmet Demir'); pg.wait_for_timeout(300); pg.locator('.whor button').nth(1).click(); pg.wait_for_timeout(300)
    pg.click('#meRow'); pg.fill('#meIn','Ayşe Yıldız Çağ'); pg.click('#meOk'); pg.wait_for_timeout(300); pg.locator('.whor button').nth(5).click(); pg.wait_for_timeout(300)
    t=pg.locator('.whor button').all_inner_texts(); assert 'Ahmet Demir' in t[0] and 'Ahmet Demir' in t[1] and t[2]=='Checked by' and 'Ayşe Yıldız Çağ' in t[5] and re.search(r'\d\d:\d\d',t[5]),t
    # one list: the same ticks at Chloe; the bar has its own
    go('chloe-checklist'); assert pg.locator('.whor button.on').count()==3; go('james-checklist'); assert pg.locator('.whor button.on').count()==0 and 'Ice filled' in pg.inner_text('#modPg'); go('marco-checklist'); assert 'Food covered' in str(D("()=>__T.getS().chats.marco.chkCfg.close")); go('sofia-checklist'); assert pg.locator('.whor').count()==6
    # take it back
    go('chloe-checklist'); pg.locator('.whor button').nth(1).click(); pg.click('text=Take it back'); pg.wait_for_timeout(300); assert pg.locator('.whor button.on').count()==2
    # a day of the past keeps its own list and names
    D("d=>{const c=__T.getS().chats.chloe; c.chkDay['2026-03-05']={open:{'Old line':{by:'Ana',at:1772690400000},'Second':false},close:{},next:{},note:'',L:{open:['Old line','Second'],close:[],next:[]}}; c.chkCfg.open.push('New line')}")
    assert D("()=>__T.chkList(__T.getS().chats.chloe,'2026-03-05','open')")==['Old line','Second']
    def pdf(k,d,i=''):
        r=pg.evaluate("([k,d,i])=>{const r=__T.papOpen(k,d,i);return r&&r.no||''}",[k,d,i]); assert not r,(k,r); pg.wait_for_timeout(300)
        with pg.expect_download() as dl: pg.click('#printOv .pbar button:has-text("Save PDF")')
        dl.value.save_as('/tmp/cb.pdf')
        with pg.expect_download() as dl: pg.click('#printOv .pbar button:has-text("Word")')
        z=zipfile.ZipFile(io.BytesIO(open(dl.value.path(),'rb').read())); w=z.read('word/document.xml').decode(); assert z.testzip() is None and '<w:tbl>' in w; __import__('xml.dom.minidom').dom.minidom.parseString(w)
        D("()=>[...document.querySelectorAll('#printOv .pbar button')].filter(b=>b.textContent==='Close')[0].click()"); return subprocess.run(['pdftotext','-layout','/tmp/cb.pdf','-'],capture_output=True,text=True).stdout,re.sub('<[^>]+>',' ',w),z
    t,w,_=pdf('check','2026-03-05','chloe:open'); assert 'Old line' in t and 'Ana' in t and 'New line' not in t and 'Restaurant Manager' in t and '1 of 2' in t and 'Ana' in w,t
    t,w,_=pdf('check',day,'chloe:open'); assert re.search(r'Tables set and aligned\s+Ahmet Demir\s+\d\d:\d\d',t) and re.search(r'Glassware polished\s+Ayşe Yıldız Çağ',t),t
    # temperatures: empty at the start, own names and codes, red outside the limit
    go('marco-temps'); assert 'The list is empty' in pg.inner_text('#modPg'); pg.fill('#tpN','Fish fridge'); pg.fill('#tpCd','F-02'); pg.click('#tpAdd'); pg.wait_for_timeout(300); pg.fill('#tpCd','Z-01'); pg.locator('#modPg select').select_option('Freezer'); pg.click('#tpAdd'); pg.wait_for_timeout(300)
    D("()=>{location.hash='marco-info'}"); pg.wait_for_timeout(400); go('marco-temps'); D("()=>document.getElementById('pfab').click()"); pg.wait_for_timeout(400); D("()=>[...document.querySelectorAll('.pfi')].filter(b=>b.innerText.trim()==='Done editing')[0].click()"); pg.wait_for_timeout(300)
    f=pg.locator('[data-tp] .tpg input'); f.nth(0).fill('7,5'); f.nth(0).blur(); pg.wait_for_timeout(300); pg.locator('[data-tp] .tpg input').nth(3).fill('-19'); pg.locator('[data-tp] .tpg input').nth(3).blur(); pg.wait_for_timeout(300)
    assert pg.locator('.tpg .bad').count()==1 and 'What did you do' in pg.inner_text('#modPg'); pg.locator('[data-tp] input').nth(3).fill('Food moved'); pg.locator('[data-tp] input').nth(3).blur(); pg.wait_for_timeout(300)
    t,w,_=pdf('temps',day); assert re.search(r'Fish fridge\s+F-02\s+5 or colder\s+7\.5 Ayşe Yıldız Çağ',t) and 'Food moved' in t and 'Z-01' in t and 'Head Chef' in t,t
    t,_,_=pdf('tempm',day); assert '7.5' in t and 'Ayşe Yıldız Çağ' in t; t,_,_=pdf('tempb',day); assert '7.5' not in t and 'Fish fridge' in t
    # dishes: a pasted list, then the three depths of the sales paper
    N=D("()=>__T.cmGet().items.filter(x=>x.t==='f'&&+x.price>0).slice(0,2).map(x=>[x.n,+x.price,x.cat])"); go('victor-dishsold'); D("()=>document.getElementById('pfab').click()"); pg.wait_for_timeout(400); D("()=>[...document.querySelectorAll('.pfi')].filter(b=>b.innerText.trim()==='Paste a list')[0].click()"); pg.wait_for_selector('#dsTx'); pg.fill('#dsTx',f"{N[0][0]} 3\n2 x {N[1][0]}\nNothing like this 9"); pg.click('#dsRead'); pg.wait_for_timeout(500)
    D("()=>[...document.querySelectorAll('.mmov,#textSheet')].forEach(x=>x.remove())"); v=3*N[0][1]+2*N[1][1]; t,_,_=pdf('dishm',day); assert N[0][0].split(' ')[0] in t and f'{v:,.0f}' in t,(v,t); t,_,_=pdf('sect',day); assert N[0][2] in t and 'Food' in t and 'Best day' in t,t
    # the event sheet: two pages, pictures inside
    D("d=>{__T.getS().chats.zara.events=[{id:'e1',title:'Party',date:'"+day+"',time:'20:00',host:'',pax:200,status:'confirmed',food:[{n:'Set menu',q:200,p:1}],drinks:[],deposit:0,paid:0,notes:[],check:{}}]}"); go('zara-events-e1')
    for k,n in(('people','Ms Hill'),('things','White roses')):
        pg.click(f'[data-evadd={k}]'); pg.wait_for_timeout(200)
        with pg.expect_file_chooser() as fc: pg.click('#evPic')
        fc.value.set_files('/tmp/ev.png'); pg.wait_for_timeout(500); pg.locator('.fpbot input').first.fill(n); pg.click('#evSave'); pg.wait_for_timeout(400)
    pg.locator('.whor button').first.click(); pg.wait_for_timeout(300); assert D("()=>__T.getS().chats.zara.events[0].things[0].got.by")=='Ayşe Yıldız Çağ'
    t,w,z=pdf('event',day,'e1'); assert 'Event control' in t and 'Page 2 of 2' in t and 'Ms Hill' in t and re.search(r'White roses.*Ayşe Yıldız Çağ',t),t; assert subprocess.run(['pdfimages','-list','/tmp/cb.pdf'],capture_output=True,text=True).stdout.count('jpeg')>=1 and any('media' in x for x in z.namelist())
    assert D("()=>JSON.stringify(Object.values(__T.getS().chats).map(c=>c.inv))")==inv,'stock changed'
    assert not er,er; print('checked by OK')

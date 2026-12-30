# Rule 101: company details and logo are typed once and stand on every paper; they survive closing; view only cannot change them.
import subprocess,re,base64,io
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
im=Image.new('RGBA',(900,300),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((10,10,290,290),60,fill=(20,90,70,255)); d.rectangle((330,120,880,180),fill=(20,90,70,255)); im.save('/tmp/co_logo.png')
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':393,'height':852},accept_downloads=True); c.add_init_script("window.__DB_TEST__=o=>{window.__T=Object.assign(window.__T||{},o)};localStorage.setItem('dutybuddy.tour','1')"); c.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort()); pg=c.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e)))
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(7000)
    pg.evaluate("location.hash='sofia-papers'"); pg.wait_for_selector('#coRow'); pg.click('#coRow'); pg.wait_for_selector('#coSave')
    for k,v in dict(n='Hill Foods LLC',a='Office 12, Green Tower',b='Dubai, UAE',p='+971 4 000 0000',m='office@example.com',lic='123456',trn='100200300').items(): pg.fill(f'[data-co={k}]',v)
    pg.set_input_files('#coLogo','/tmp/co_logo.png'); pg.wait_for_timeout(600); pg.screenshot(path='/tmp/co_form.png'); pg.click('#coSave'); pg.wait_for_timeout(900)
    assert 'Hill Foods' in pg.inner_text('#coRow')
    pg.reload(); pg.wait_for_timeout(7000)
    co=pg.evaluate("__T.coInfo()"); assert co['n']=='Hill Foods LLC' and co['lg']['d'].startswith('data:image/jpeg') and len(co['lg']['d'])<90000,co
    pg.evaluate("()=>{const d=new Date(); return __T.papOpen('stock',d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2),'sofia')}")
    pg.wait_for_selector('#printOv iframe'); f=pg.frame_locator('#printOv iframe'); assert f.locator('image.lg').count()>=1 and any('TRN 100200300' in x for x in f.locator('text').all_text_contents())
    with pg.expect_download() as dl: pg.click('#printOv .pbar button:has-text("Save PDF")')
    dl.value.save_as('/tmp/co.pdf'); t=subprocess.run(['pdftotext','-l','1','/tmp/co.pdf','-'],capture_output=True,text=True).stdout
    assert 'Hill Foods LLC' in t and 'Trade licence 123456' in t,t[:300]; assert 'jpeg' in subprocess.run(['pdfimages','-list','/tmp/co.pdf'],capture_output=True,text=True).stdout
    assert not er,er; print('company details ok')

# B3: the Excel and PDF readers are part of the app: no other website is asked, and after the first visit a file opens without internet.
from playwright.sync_api import sync_playwright
import re,os
s=open('index.html',encoding='utf-8').read(); assert 'cdnjs' not in s
for f in ('xlsx.full.min.js','pdf.min.js','pdf.worker.min.js','jszip.min.js'): assert os.path.getsize('lib/'+f)>50000,f
assert 'lib/*' in open('.github/site.sh').read() and 'site.sh' in open('.github/workflows/release.yml').read() and 'www/lib' in open('.github/workflows/android.yml').read()
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':393,'height':852}); ctx.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}"); out=[]
    pg=ctx.new_page(); pg.on('request',lambda r: out.append(r.url) if '/lib/' in r.url or 'cdnjs' in r.url else None); pg.goto('http://localhost:8768/index.html'); 
    for i in range(60):
        pg.wait_for_timeout(500)
        if pg.evaluate("caches.open('dutybuddy-lib1').then(c=>c.keys()).then(k=>k.length)")==4: break
    else: raise AssertionError('the readers were not kept on the phone')
    pg.wait_for_function('!!navigator.serviceWorker.controller'); pg.wait_for_timeout(1500)
    ctx.set_offline(True); pg.reload(); pg.wait_for_timeout(2500)
    r=pg.evaluate("""async()=>{await window.__T.loadLib('lib/xlsx.full.min.js'); var X=window.XLSX, wb=X.utils.book_new(); X.utils.book_append_sheet(wb,X.utils.aoa_to_sheet([['a',1]]),'S'); var u=X.write(wb,{type:'array',bookType:'xlsx'}); var g=X.utils.sheet_to_json(X.read(u,{type:'array'}).Sheets.S,{header:1});
      await window.__T.loadLib('lib/pdf.min.js'); var L=window.pdfjsLib; L.GlobalWorkerOptions.workerSrc='lib/pdf.worker.min.js'; var t='%PDF-1.4\\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj 2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj 3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 100 100]>>endobj trailer<</Root 1 0 R>>'; var d=await L.getDocument({data:new TextEncoder().encode(t)}).promise; return [g[0],d.numPages];}""")
    assert r==[['a',1],1],r; assert not [u for u in out if 'cdnjs' in u]; b.close()
print('PASS readers-offline')

# Rule 44: Google, Claude and OpenAI keys are recognised, tested against their own service, and a small badge shows which one is active
from playwright.sync_api import sync_playwright
import json
def skip(pg):
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
calls=[]
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':400,'height':800}); pg=ctx.new_page(); pg.route("**/fonts.*/**",lambda r:r.abort())
    def oa(r): calls.append(('openai',r.request.headers.get('authorization'))); r.fulfill(status=200,content_type='application/json',body=json.dumps({'choices':[{'message':{'content':'ready'},'finish_reason':'stop'}]}))
    def cl(r): calls.append(('claude',r.request.headers.get('x-api-key'))); r.fulfill(status=200,content_type='application/json',body=json.dumps({'content':[{'type':'text','text':'ready'}],'stop_reason':'end_turn'}))
    pg.route("https://api.openai.com/**",oa); pg.route("https://api.anthropic.com/**",cl)
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6500); skip(pg)
    def open_sheet():
        pg.click('#menuBtn'); pg.wait_for_timeout(600); pg.locator('#setPg >> text=Online').first.click(); pg.wait_for_timeout(400); pg.click('#setPg >> text=Paste key'); pg.wait_for_timeout(300)
    open_sheet()
    chip=lambda: pg.inner_text('#aiKeyChip').strip().split('\n')[-1].strip()
    assert chip()=='No key', chip()
    for val,want in [('AIzaSyA1234567890abcdefghij','Google Gemini'),('sk-ant-api03-abcdefghijklmnop','Claude'),('sk-proj-abcdefghijklmnopqrstuv','OpenAI'),('hello-world-key','Not known')]:
        pg.fill('#aiKeyInput',val); assert chip()==want,(val,chip())
    pg.click('text=Save and test'); pg.wait_for_timeout(400); assert 'does not look like' in pg.inner_text('#aiKeyHint')+pg.inner_text('body')
    pg.fill('#aiKeyInput','sk-proj-abcdefghijklmnopqrstuv'); pg.click('text=Save and test'); pg.wait_for_timeout(2500)
    assert any(c[0]=='openai' and c[1]=='Bearer sk-proj-abcdefghijklmnopqrstuv' for c in calls), calls
    assert 'It works (OpenAI)' in pg.inner_text('body')
    pg.wait_for_timeout(3000); assert pg.evaluate("()=>document.getElementById('dotProv')&&document.getElementById('dotProv').firstChild.lastChild.textContent.trim()")=='OpenAI'
    pg.fill('#aiKeyInput','sk-ant-api03-abcdefghijklmnop'); pg.click('text=Save and test'); pg.wait_for_timeout(2500)
    assert any(c[0]=='claude' and c[1]=='sk-ant-api03-abcdefghijklmnop' for c in calls), calls
    assert 'It works (Claude)' in pg.inner_text('body'); pg.wait_for_timeout(3000)
    assert pg.evaluate("()=>document.getElementById('dotProv').firstChild.lastChild.textContent.trim()")=='Claude'
    pg.evaluate("()=>localStorage.removeItem('dutybuddy.apikey')"); pg.wait_for_timeout(3000); assert pg.evaluate("()=>!document.getElementById('dotProv')")
    print(errs); assert not errs; print('ai-key-kinds OK')

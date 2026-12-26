# Run with the repo's index.html served on :8768 (pretend cloud from cloud-sync.py).
# RULE: the main screen is chips + one state line, then the chats; the small glass search button sits above Settings, opens into the place of the tab bar, and closes again. The state line always tells the truth,
# a question that needs the internet is kept and answered later, and the icon shows how many messages and approvals wait.
import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cloud-sync.py')).read(); exec(src[:src.index('with sync_playwright()')])
with sync_playwright() as p:
    b=p.chromium.launch(); NET={'off':False}; errs=[]
    c=b.new_context(viewport={'width':393,'height':852}); c.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}; window.__bd=[]; navigator.setAppBadge=n=>{window.__bd.push(n);return Promise.resolve()}; navigator.clearAppBadge=()=>{window.__bd.push(0);return Promise.resolve()};")
    c.route("**/fonts.*/**",lambda r:r.abort()); c.route('**/*.supabase.co/**',lambda r:(r.abort() if NET['off'] else handler(r)))
    g=c.new_page(); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(3000)
    g.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}"); g.wait_for_timeout(300)
    L=lambda:g.locator('#syncBar').inner_text(); W=lambda:g.evaluate("document.getElementById('lsBox').getBoundingClientRect().width")
    # search: small, opens to the left, closes again
    P=lambda:g.evaluate("(()=>{const r=i=>i.getBoundingClientRect(),a=r(document.getElementById('lsBox')),t=r(document.querySelector('[data-t=set]')),n=r(document.getElementById('tabBar'));return {w:a.width,l:a.left,r:a.right,dx:a.left+a.width/2-t.left-t.width/2,gap:n.top-a.bottom,tab:getComputedStyle(document.getElementById('tabBar')).visibility}})()")
    SM=lambda:(lambda x:44<=x['w']<=50 and abs(x['dx'])<2 and 4<=x['gap']<=16 and x['tab']=='visible')(P())
    def big(): g.click('#lSearch'); g.wait_for_timeout(700); x=P(); assert x['w']>350 and x['tab']=='hidden' and not g.locator('#chatList').is_visible(),x
    assert SM(),P(); big(); g.click('#lsX'); g.wait_for_timeout(700); assert SM() and 'Team meeting' in g.locator('#chatList a.row').first.inner_text()
    big(); g.mouse.click(200,500); g.wait_for_timeout(700); assert SM(),'a tap elsewhere with nothing typed must close it'
    big(); g.evaluate("document.activeElement.blur()"); g.wait_for_timeout(1000); assert SM(),'closing the keyboard with nothing typed must close it'
    big(); g.keyboard.type('par'); g.wait_for_timeout(300); g.locator('#gsRes .gsg').first.click(); g.evaluate("document.activeElement.blur()"); g.wait_for_timeout(900); assert P()['w']>350 and g.input_value('#lSearch')=='par','typed text must stay'
    g.fill('#lSearch','dom'); g.wait_for_timeout(500); assert g.evaluate("[...document.querySelectorAll('#gsRes .gsr')].every(b=>b.scrollWidth<=b.clientWidth+1&&b.firstChild.getBoundingClientRect().width>60||b.firstChild.textContent.length<12)"),'a result is cut or squeezed'
    g.click('#lChips [data-f=unread]'); g.wait_for_timeout(700); assert SM() and g.input_value('#lSearch')==''; g.click('#lChips [data-f=all]'); g.wait_for_timeout(300)
    # the keyboard is open: the bar sits right above it; the last chat can be scrolled free of the button
    big(); g.wait_for_timeout(1000); g.evaluate("()=>{document.documentElement.classList.add('kb');document.documentElement.style.setProperty('--appH','500px')}"); g.wait_for_timeout(600); y=g.evaluate("document.getElementById('lsBox').getBoundingClientRect().bottom"); assert 485<=y<=496,y
    g.evaluate("()=>{document.documentElement.classList.remove('kb');document.documentElement.style.removeProperty('--appH')}"); g.click('#lsX'); g.wait_for_timeout(600)
    assert g.evaluate("(()=>{const s=document.getElementById('listScroll');s.scrollTop=99999;const a=document.getElementById('chatList').getBoundingClientRect().bottom,b=document.getElementById('lsBox').getBoundingClientRect().top;s.scrollTop=0;return a<=b+1})()"),'the last chat is under the button'
    # state line
    assert 'this device only' in L(); g.evaluate("__T.cloudSignIn('a@b.c','password1')"); g.wait_for_timeout(3500); assert 'Saved on the cloud' in L(),L()
    NET['off']=True; g.evaluate("()=>{__T.getS().chats.sofia.inv[0].qty-=1;__T.save()}"); g.wait_for_timeout(3600); assert 'No internet' in L() and '1 change waits' in L(),L()
    NET['off']=False; g.evaluate("__T.cloudSync(true)"); g.wait_for_timeout(2500); assert 'Saved on the cloud' in L(),L()
    # badge = unread messages (+ approvals), and it goes down when a chat is read
    n=g.evaluate("__bd[__bd.length-1]"); assert n>0,n; g.evaluate("location.hash='sofia'"); g.wait_for_timeout(500); g.evaluate("location.hash=''"); g.wait_for_timeout(500); assert g.evaluate("__bd[__bd.length-1]")<n
    # a question without internet: said honestly, kept over a restart, answered once when the internet is back (all three services)
    KEYS={'gemini':'AIza'+'F'*35,'claude':'sk-ant-'+'f'*40,'openai':'sk-'+'f'*44}
    def ai(r):
        if NET['off']: return r.abort()
        u=r.request.url; T='A crisp Chablis suits sea bass.'
        if 'generativelanguage' in u:
            if 'pageSize' in u: return r.fulfill(json={'models':[{'name':'models/gemini-2.5-flash','supportedGenerationMethods':['generateContent']}]},headers={'access-control-allow-origin':'*'})
            j={'candidates':[{'content':{'parts':[{'text':T}]},'finishReason':'STOP'}]}
        elif 'anthropic' in u: j={'content':[{'type':'text','text':T}],'stop_reason':'end_turn'}
        else: j={'choices':[{'message':{'content':T},'finish_reason':'stop'}]}
        r.fulfill(json=j,headers={'access-control-allow-origin':'*','access-control-allow-headers':'*'})
    for name,key in KEYS.items():
        NET['off']=False; c=b.new_context(viewport={'width':393,'height':852}); c.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}; localStorage.setItem('dutybuddy.apikey','%s'); localStorage.setItem('dutybuddy.smart','1');"%key)
        c.route("**/fonts.*/**",lambda r:r.abort()); c.route('**/*.supabase.co/**',lambda r:r.abort())
        for h in ('generativelanguage.googleapis.com','api.anthropic.com','api.openai.com'): c.route('https://'+h+'/**',ai)
        g=c.new_page(); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8768/index.html#sofia'); g.wait_for_timeout(3000); g.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click()); location.hash='sofia'}"); g.wait_for_timeout(400)
        NET['off']=True; Q='Explain why tannins feel dry with a steamed sea bass dish?'
        box=g.locator('#text'); box.fill(Q); g.click('.send')
        M=lambda:g.evaluate("__T.getS().chats.sofia.msgs.slice(-3).map(m=>(m.text||''))"); K=lambda:g.evaluate("(__T.getS().chats.sofia.offq||[]).map(x=>x.t)")
        for _ in range(60):
            g.wait_for_timeout(500)
            if K(): break
        g.wait_for_timeout(2500)
        assert K()==[Q],(name,M()); assert 'No internet, so I cannot look this up now' in M()[-1],(name,M())
        g.wait_for_timeout(800); g.reload(); g.wait_for_timeout(2500); assert K()==[Q],name
        NET['off']=False; g.evaluate("window.dispatchEvent(new Event('online'))")
        for _ in range(40):
            g.wait_for_timeout(500)
            if not K(): break
        g.wait_for_timeout(2500); m=M(); assert not K() and 'You asked:' in m[-1] and 'Chablis' in m[-1],(name,m); assert g.evaluate("__T.getS().chats.sofia.msgs.filter(m=>/You asked:/.test(m.text||'')).length")==1
        c.close()
    assert not errs,errs
    print('main-screen OK'); b.close()

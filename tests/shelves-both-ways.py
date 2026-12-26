# Run with the repo's index.html served on :8768.
# RULE 61 (step 3 of "Stock codes and counting", Sidekick 202): Wine cellar and Counting are the same shelves, both ways.
#  - "+ Add wine" on a shelf in Counting puts the wine on that shelf in Wine cellar (test 4 of BUILD.md: 4 wines, add a 5th, add it again: still 5);
#  - already on the shelf: no second line, the line lights up, "Already on this shelf. Type the number here." (Counting and Wine cellar);
#  - two lines of one code on one shelf are joined once; with two numbers the app asks "5 and 5 ... Is it 5 or 10?";
#  - swipe remove asks "Remove it from the shelf too?": Yes removes it in both places, No keeps it;
#  - old hand-typed lines (man) go onto their shelf; stock never changes.
from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':390,'height':844}); pg.route("**/fonts.*/**",lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(6000)
    pg.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Skip').forEach(b=>b.click())}")
    setup=pg.evaluate("""()=>{const T=__T,c=T.getS().chats.sofia,r=T.celStore(c); window.__before=JSON.stringify(c.inv.map(i=>[i.id,i.qty]));
      const its=c.inv.filter(i=>i.code).slice(0,8); window.__its=its.map(i=>i.id);
      r.units.forEach(x=>x.sh.forEach(h=>{h.w=[]})); r.mc=null;
      const u=r.units.filter(u=>u.b==='s')[0]||r.units.filter(u=>!(u.b==='w'))[0]; window.__u=u.id;
      u.sh[0].w=its.slice(0,4).map((i,k)=>({id:'w'+k,wid:i.id,n:i.name,q:null}));
      T.mcStore(r); T.save&&T.save(); return {u:u.id,name:u.name||u.b,its:its.map(i=>i.name).slice(0,6)}}""")
    print(setup)
    pg.evaluate("location.hash='sofia-counting-c'+window.__u"); pg.wait_for_timeout(1200)
    def shelf1(): return pg.evaluate("()=>{const r=__T.celStore(__T.getS().chats.sofia),u=r.units.filter(u=>u.id===window.__u)[0]; return u.sh[0].w.map(w=>w.wid)}")
    def lines(): return pg.evaluate("()=>{const r=__T.celStore(__T.getS().chats.sofia); return r.mc.lists[window.__u].filter(x=>x.s===1).map(x=>[x.wid,x.q])}")
    assert len(shelf1())==4 and len(lines())==4, (shelf1(),lines())
    def add_in_counting(name):
        pg.locator('button:visible',has_text='+ Add wine').first.click(); pg.wait_for_timeout(500)
        pg.locator('input[type=search]:visible').last.fill(name); pg.wait_for_timeout(400)
        pg.locator('#celPickOut button[data-wid]').first.click(); pg.wait_for_timeout(700)
    fifth=pg.evaluate("()=>__T.getS().chats.sofia.inv.filter(i=>i.id===window.__its[4])[0].code")
    add_in_counting(fifth)
    s1=shelf1(); print('after add',len(s1),len(lines()))
    assert len(s1)==5 and len(lines())==5, 'the 5th wine is on the shelf in Wine cellar too'
    add_in_counting(fifth)
    assert len(shelf1())==5 and len(lines())==5, 'adding it again: still 5 lines'
    assert pg.locator('.shhl').count()>=1, 'the line lights up'
    assert 'Already on this shelf' in pg.evaluate("()=>document.body.innerText"), 'says it is already there'
    pg.screenshot(path='/tmp/already-on-shelf.png')

    # Wine cellar: adding a wine that is on the shelf gives no second line either
    shid=pg.evaluate("()=>{const r=__T.celStore(__T.getS().chats.sofia); return r.units.filter(u=>u.id===window.__u)[0].sh[0].id}")
    pg.evaluate("location.hash='sofia-cellar-'+arguments[0]".replace('arguments[0]',json.dumps(shid))); pg.wait_for_timeout(1000)
    pg.wait_for_timeout(1500)
    pg.locator('button:visible',has_text='+ Add wine to this shelf').first.click(); pg.wait_for_timeout(500)
    pg.locator('input[type=search]:visible').last.fill(fifth); pg.wait_for_timeout(400)
    pg.locator('#celPickOut button[data-wid]').first.click(); pg.wait_for_timeout(700)
    assert len(shelf1())==5, 'cellar add of the same wine: still 5'
    assert pg.locator('[data-wrow].shhl').count()==1, 'cellar line lights up'

    # join: two lines of one code on one shelf; one number = joined silently; two numbers = ask
    r=pg.evaluate("""()=>{const T=__T,c=T.getS().chats.sofia,r=T.celStore(c),u=r.units.filter(u=>u.id===window.__u)[0],l=r.mc.lists[window.__u];
      const id6=window.__its[5]; u.sh[0].w.push({id:'d1',wid:id6,n:'six',q:null},{id:'d2',wid:id6,n:'six',q:null});
      T.mcStore(r); const a=l.filter(x=>x.wid===id6).length, b=u.sh[0].w.filter(w=>w.wid===id6).length;
      const id7=window.__its[6]; u.sh[0].w.push({id:'e1',wid:id7,n:'seven',q:null},{id:'e2',wid:id7,n:'seven',q:null}); l.push({id:'f1',wid:id7,n:'seven',q:5,s:1},{id:'f2',wid:id7,n:'seven',q:5,s:1}); T.mcStore(r); T.save(); return [a,b,l.filter(x=>x.wid===id7).length]}""")
    assert r==[1,1,2], ('one number joins, two numbers wait', r)
    pg.evaluate("location.hash='sofia-counting'"); pg.wait_for_timeout(500); pg.evaluate("location.hash='sofia-counting-c'+window.__u"); pg.wait_for_timeout(1200)
    jt=pg.locator('.cnjoin').first.inner_text(); print(jt)
    assert '5 and 5 were typed for this wine. Is it 5 or 10?' in jt, jt
    pg.locator('.cnjoin').first.scroll_into_view_if_needed(); pg.screenshot(path='/tmp/join-ask.png')
    pg.locator('.cnjoin button[data-jv=sum]').first.click(); pg.wait_for_timeout(500)
    r=pg.evaluate("()=>{const r=__T.celStore(__T.getS().chats.sofia),u=r.units.filter(u=>u.id===window.__u)[0],id7=window.__its[6]; return [r.mc.lists[window.__u].filter(x=>x.wid===id7).map(x=>x.q),u.sh[0].w.filter(w=>w.wid===id7).length]}")
    assert r==[[10],1], r

    # swipe remove: No keeps it in both places, Yes removes it in both
    n0=len(shelf1())
    def swipe_remove(answer):
        pg.evaluate("()=>{const b=[...document.querySelectorAll('button')].filter(b=>b.innerText==='Remove')[0]; b.click();}"); pg.wait_for_timeout(400)
        t=pg.locator('.mmbox').inner_text(); assert 'Remove' in t and 'from the shelf too?' in t, t
        pg.locator('.mmbox button',has_text=answer).click(); pg.wait_for_timeout(500)
    swipe_remove('No, keep')
    assert len(shelf1())==n0 and len(lines())==n0, 'No keeps it'
    swipe_remove('Yes, remove')
    assert len(shelf1())==n0-1 and len(lines())==n0-1, ('Yes removes it in both', len(shelf1()), len(lines()))
    pg.wait_for_timeout(600); pg.evaluate("location.hash='sofia-counting'"); pg.wait_for_timeout(400)
    assert len(shelf1())==n0-1 and len(lines())==n0-1, 'it does not come back'

    # old hand-typed line with a shelf goes onto that shelf
    r=pg.evaluate("""()=>{const T=__T,c=T.getS().chats.sofia,r=T.celStore(c),u=r.units.filter(u=>u.id===window.__u)[0],l=r.mc.lists[window.__u],id8=window.__its[7];
      l.push({id:'m8',wid:id8,n:'eight',q:4,man:true,s:1}); T.mcStore(r); return [u.sh[0].w.some(w=>w.wid===id8), l.filter(x=>x.wid===id8).map(x=>[x.q,!!x.man])]}""")
    assert r==[True,[[4,False]]], r
    assert pg.evaluate("()=>JSON.stringify(__T.getS().chats.sofia.inv.map(i=>[i.id,i.qty]))===window.__before"), 'stock never changes'
    # survives a reload
    pg.evaluate("__T.save()"); pg.wait_for_timeout(1500); pg.reload(); pg.wait_for_timeout(6000)
    pg.evaluate("window.__u="+json.dumps(setup['u']))
    assert len(shelf1())==n0, ('after reload', len(shelf1()))
    assert not errs, errs
    print('shelves-both-ways OK')
    b.close()

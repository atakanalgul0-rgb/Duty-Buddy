# K1 to K4: one list of kitchen products (no second price list), the cost of a dish from its ingredients, allergens by tapping, own recipes and cleaning loss.
# Without prices everything works and nothing pretends to know a cost. The amount never changes from these pages (rule 6). An allergen is never removed by itself.
from playwright.sync_api import sync_playwright
import re
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]; c=b.new_context(viewport={'width':360,'height':740}); c.add_init_script("localStorage.setItem('dutybuddy.tour','1'); window.__DB_TEST__=function(t){window.__T=t;}"); c.route('**/fonts.*/**',lambda r:r.abort()); g=c.new_page(); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(4500)
    I="__T.getS().chats.marco.inv"; go=lambda h:(g.evaluate("h=>{location.hash=h}",h),g.wait_for_timeout(500)); fit=lambda: g.evaluate("document.documentElement.scrollWidth<=innerWidth")
    # empty: no invented products, no prices
    go('marco-stock'); assert g.evaluate(I+".length")==0 and 'No products yet' in g.locator('#stockPg').inner_text() or 'NO PRODUCTS YET' in g.locator('#stockPg').inner_text()
    def add(n,code='',stn='',q='',u='kg',price='',yl='',al=(),ok=True):
        go('marco-stock'); go('marco-kitprod-new'); g.fill('#kpName',n); g.fill('#kpCode',code); g.fill('#kpStock',stn); g.fill('#kpQty',q); g.locator('[aria-label=Unit] button').get_by_text(u,exact=True).click(); g.fill('#kpPrice',price); g.fill('#kpYl',yl)
        for a in al: g.locator('[data-al="%s"]'%a).click()
        assert fit(); g.click('#kpSave'); g.wait_for_timeout(450)
        if ok: assert g.evaluate(I+".some(i=>i.name==="+repr(n)+")"),n
    add('Wagyu tenderloin','200440210','BEEF WAGYU KG','4.2'); add('Tamari','200455310','SAUCE TAMARI L','9','l',al=['SO']); add('Sea bass','200430001','FISH SEA BASS KG','6','kg','','60',['F']); add('Truffle ponzu',q='1.8',u='l')
    n=g.evaluate(I+".length"); add('Copy','200440210',ok=False); assert g.evaluate(I+".length")==n,'a stock code is used once'; add('sea bass',ok=False); assert g.evaluate(I+".length")==n,'a name is used once'
    go('marco-stock'); t=g.locator('#stockPg').inner_text(); assert '4.2 kg' in t and '200440210 · BEEF WAGYU KG' in t and 'AED' not in t and 'Move' not in t; assert fit()
    g.locator('#stockPg input').first.fill('200455'); g.wait_for_timeout(300); assert g.locator('#stockPg .ktr').count()==1
    q0=g.evaluate("JSON.stringify("+I+".map(i=>[i.name,i.qty]))")
    # a dish without prices
    def ing(n,q,u=None):
        g.locator('.ktadd',has_text='+ Ingredient').click(); g.wait_for_timeout(250); g.locator('#pbPick input').fill(n); g.wait_for_timeout(200); g.locator('#pbPick button',has_text=n).first.click(); g.wait_for_timeout(250); g.fill('#kiQ',q)
        if u: g.locator('.mmbox [aria-label=Unit] button').get_by_text(u,exact=True).click()
        g.locator('.mmbox').get_by_role('button',name='Save',exact=True).click(); g.wait_for_timeout(350)
    did=g.evaluate("__T.cmGet().items.find(i=>i.n==='Wagyu Beef Tataki').id"); go('marco-chefmenu-'+did); ing('200440210','120'); ing('Truffle ponzu','30')
    t=g.locator('#modPg').inner_text(); assert 'Cost is' not in t and '0 of 2 ready' in t and g.evaluate("(d=>d.cost===''||d.cost==null)(__T.cmGet().items.find(i=>i.id==='"+did+"'))"),'no cost is invented'
    # prices come later: 320 / kg, own recipe 500 ml tamari at 30 / l makes 1 l
    def price(n,v): go('marco-kitprod-'+g.evaluate(I+".find(i=>i.name==="+repr(n)+").id")); g.fill('#kpPrice',v); g.click('#kpSave'); g.wait_for_timeout(400)
    price('Wagyu tenderloin','320'); price('Tamari','30'); price('Sea bass','48')
    pz=g.evaluate(I+".find(i=>i.name==='Truffle ponzu').id"); go('marco-kitprod-'+pz); g.get_by_role('button',name='We make it ourselves').click(); g.wait_for_timeout(400); ing('Tamari','500','ml'); assert '15.00 AED' in g.locator('#modPg').inner_text(); assert 'Soy comes with the recipe' in g.locator('.ktw').inner_text()
    go('marco-chefmenu-'+did); t=g.locator('#modPg').inner_text(); assert '38.40' in t and '0.45' in t and '38.85 AED' in t and '24% of the price' in t,t; assert fit()
    # cleaning loss: 48 / kg with 60 % left = 80 / kg ready
    assert abs(g.evaluate("__T.pbCost(__T.pbItems('Kitchen').find(i=>i.name==='Sea bass'),1,'kg','')")-80)<.01; assert g.evaluate("__T.pbCost(__T.pbItems('Kitchen').find(i=>i.name==='Sea bass'),2,'pc','')") is None,'a piece is not a kilo'
    # a recipe never goes round in a circle
    go('marco-kitprod-'+pz); g.locator('.ktadd',has_text='+ Ingredient').click(); g.wait_for_timeout(250); g.locator('#pbPick button',has_text='Truffle ponzu').first.click(); g.wait_for_timeout(300); assert g.locator('#kiQ').count()==0; g.locator('#pbPick').evaluate_all("l=>l.forEach(e=>e.remove())")
    g.evaluate("i=>{var x="+I+".find(z=>z.id===i); x.rc.ing.push({id:i,n:x.name,q:1,u:'l'});}",pz); assert g.evaluate("__T.pbItems('Kitchen').find(i=>i.name==='Truffle ponzu').cost")==''; g.evaluate("i=>{"+I+".find(z=>z.id===i).rc.ing.pop()}",pz)
    # one place for a price: Omar's Kitchen list shows the same products
    go('omar-pricelists-kitchen'); t=g.locator('#modPg').inner_text(); assert 'Wagyu tenderloin' in t and 'AED 320' in t; g.locator('#modPg button',has_text='Wagyu tenderloin').click(); g.wait_for_timeout(400); assert g.evaluate("location.hash").startswith('#marco-kitprod-')
    # allergens: tapped; what comes along is shown, never ticked or removed by itself; a check belongs to exactly this list
    go('marco-chefmenu-'+did); A="__T.cmGet().items.find(i=>i.id==='"+did+"')"; a0=g.evaluate(A+".a"); assert g.locator('[data-al="E"]').get_attribute('aria-pressed')=='false' and 'w' in g.locator('[data-al="E"]').get_attribute('class').split() and 'Egg, Mustard' in g.locator('.ktw').inner_text()
    g.locator('.ktadd',has_text='The chef checked').click(); g.locator('.c3').get_by_role('button',name='Yes, checked').click(); g.wait_for_timeout(300); assert g.locator('.ktw').count()==0 and 'checked, not in this dish' in g.locator('#modPg').inner_text() and g.evaluate(A+".a")==a0
    go('marco-chefmenu'); r=g.locator('#modPg [data-jump] button',has_text='Wagyu Beef Tataki').inner_text(); assert 'Not in the menu letters' not in r
    go('marco-kitprod-'+g.evaluate(I+".find(i=>i.name==='Wagyu tenderloin').id")); g.locator('[data-al="D"]').click(); g.click('#kpSave'); g.wait_for_timeout(400); go('marco-chefmenu-'+did); assert 'Dairy' in g.locator('.ktw').inner_text(),'something changed: the check is asked again'
    g.locator('[data-al="E"]').click(); assert 'E' in g.evaluate(A+".a").split(', ') and g.evaluate(A+".a").count(',')==a0.count(',')+1
    assert g.evaluate("JSON.stringify("+I+".map(i=>[i.name,i.qty]))")==q0,'no amount changed'
    # an ingredient that still points to an old line of Omar's Kitchen list is the same product: its allergens and its price count (food safety)
    g.evaluate("()=>{var L=__T.getS().chats.omar.costList; L.items.push({id:'oldcr',l:'Kitchen',name:'Cream',code:'200499001',unit:'kg',cost:10}); __T.save();}"); add('Cream','200499001','CREAM KG','2','kg','20','',['D'])
    d2=g.evaluate("()=>{var d=__T.cmGet().items.filter(i=>i.t==='f'&&!(i.ing||[]).length&&i.a&&!/D/.test(i.a)&&!(i.al||[]).some(x=>/dairy/i.test(x)))[0]; d.ing=[{id:'oldcr',n:'Cream',code:'200499001',q:100,u:'g',y:''}]; __T.save(); return [d.id,d.n,d.a];}")
    go('marco-chefmenu-'+d2[0]); t=g.locator('#modPg').inner_text(); assert 'Dairy' in g.locator('.ktw').inner_text() and '2.00 AED' in t,t
    # the list of dishes says it too, and the search for the allergen finds the dish; nothing is ticked
    assert g.evaluate("([id,q])=>__T.cmHit(__T.cmGet().items.find(i=>i.id===id),q)",[d2[0],'dairy']); go('marco-chefmenu'); g.locator('#modPg input').first.fill(d2[1]); g.wait_for_timeout(500); t=g.locator('#modPg').inner_text(); assert 'Comes with the ingredients, but not ticked: Dairy' in t,t[:900]; assert g.evaluate("i=>__T.cmGet().items.find(x=>x.id===i).a",d2[0])==d2[2]
    # a price file for Omar's Kitchen list changes the price of the product itself; another unit is worked out or left alone, never written over the unit of the stock
    csv='List,Code,Item,Unit,Price\nKitchen,200499001,Cream,g,0.03\nKitchen,200430001,Sea bass,pc,9\n'; go('omar-pricelists-kitchen')
    with g.expect_file_chooser() as fc: g.evaluate("__T.pbImport('Kitchen')")
    fc.value.set_files({'name':'p.csv','mimeType':'text/csv','buffer':csv.encode()}); g.wait_for_timeout(1500); assert '1 with another unit' in g.locator('.mmbox').last.inner_text(),g.locator('.mmbox').last.inner_text(); g.locator('.mmbox').last.get_by_role('button',name='Import',exact=True).click(); g.wait_for_timeout(500)
    assert g.evaluate(I+".filter(i=>/Cream|Sea bass/.test(i.name)).map(i=>[i.name,i.cost,i.cunit])")==[['Sea bass',48,'kg'],['Cream',30,'kg']]
    # a recipe has no cleaning loss: an old "Usable %" of the product does not count in secret
    k1=g.evaluate("i=>{var x="+I+".find(z=>z.id===i); x.yl=50; var r=__T.pbCost(__T.pbItems('Kitchen').find(z=>z.id===i),1,'l',''); x.yl=''; return r;}",pz); assert abs(k1-15)<.01,k1
    q0=g.evaluate("JSON.stringify("+I+".map(i=>[i.name,i.qty]))")
    # it stays after closing; other managers are untouched
    g.wait_for_timeout(600); g.reload(); g.wait_for_timeout(4500); go('marco-chefmenu-'+did); t=g.locator('#modPg').inner_text(); assert '38.85 AED' in t,(t[:700],g.evaluate("JSON.stringify("+I+")"))
    # the four examples of the first version are only removed when asked
    g.evaluate("()=>{var c=__T.getS().chats.marco; [['Lamb shank',14],['Risotto base',8]].forEach((x,i)=>c.inv.push({id:'ex'+i,name:x[0],qty:x[1],open:0,type:'Other',menu:true,size:750,code:''})); __T.save();}"); go('marco-stock'); assert '2 example items' in g.locator('#stockPg').inner_text(); g.get_by_role('button',name='Remove',exact=True).click(); g.locator('.c3').get_by_role('button',name='Remove',exact=True).click(); g.wait_for_timeout(400); assert g.evaluate("JSON.stringify("+I+".map(i=>[i.name,i.qty]))")==q0
    assert not errs,errs; b.close()
print('PASS kitchen')

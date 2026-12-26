# Rule 2: a whole name of the list, with its commas, "&", "and" and its year, is ONE wine in every way of typing it.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(service_workers='block'); c.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}"); g=c.new_page(); errs=[]; g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(5000)
    r=g.evaluate("""()=>{const T=__T,c=T.getS().chats.sofia,L=c.inv.filter(i=>i.name&&i.qty!=null),bad=[];L.forEach(i=>{if(i.qty<9)i.qty=9});
     const F=[[n=>n+' x 1 sold',1,0],[n=>'Sold 2 '+n,2,0],[n=>n+' sold',1,0],[n=>n+' x 3 glasses sold',3,1],[n=>n.toLowerCase()+' x 2 sold',2,0],[n=>n+' x 6 received',6,0],[n=>'add 5 '+n,5,0]];
     F.forEach((f,k)=>L.forEach(i=>{const o=T.respond('sofia',f[0](i.name)),h=(o||[]).find(x=>x&&x.chg),l=h&&h.chg.lines,s=l&&l.length===1&&c.inv.find(x=>x.id===l[0].id);if(!(s&&s.name.toLowerCase()===i.name.toLowerCase()&&l[0].qty===f[1]&&!!l[0].gl===!!f[2]))bad.push([k,i.name])}));
     for(let k=0;k+1<L.length;k+=2){const o=T.respond('sofia',L[k].name+' x 2, '+L[k+1].name+' x 3 sold'),h=(o||[]).find(x=>x&&x.chg),l=h?h.chg.lines.map(x=>x.name+x.qty).sort().join('|'):'';if(l!==[L[k].name+'2',L[k+1].name+'3'].sort().join('|'))bad.push(['two',L[k].name,L[k+1].name])}
     return [L.length,bad]}""")
    assert r[0]>300 and not r[1],(r[0],len(r[1]),r[1][:6])
    # a short name inside a longer sentence is not taken for the whole wine, and nothing of the inner mark is ever seen
    r=g.evaluate("""()=>{const T=__T,o=t=>JSON.stringify(T.respond('sofia',t));return [o('Dom Perignon 2015 x 1 sold'),o('Blaufoo Unknown Wine, Red x 2 sold'),o('sales last week')].map(x=>/zq[a-j]+zq/.test(x))}"""); assert r==[False]*3,r
    assert not errs,errs; b.close(); print('whole-names OK')

# Run: python3 -m http.server 8768 in repo root, then python3 tests/report-list.py
# RULE 18: "X 86 for report" only writes the report list (after Yes). It never changes stock. Favourite wines (star) and the Daily Report.
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(); pg.route("**/fonts.*/**",lambda r:r.abort()); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__DB_TEST__=function(t){window.__T=t;}")
    pg.goto('http://localhost:8768/index.html'); pg.wait_for_timeout(1500)
    r=pg.evaluate("""async()=>{const T=window.__T,S=T.getS(),out={};
      const P=T.repParse;
      out.p1=P('Watermelon juice 86 for report'); out.p2=P('Watermelon juice\\nPineapple juice\\nClase Azul Reposado\\n86 for report');
      out.p3=P('Skewer Platter do not push for report slow kitchen'); out.p4=P('Wagyu Beef Tataki limit 12 for report'); out.p5=P('Watermelon juice back for report'); out.p6=P('Watermelon juice for report');
      out.p7=P('sales report'); out.p8=P('what is for report?');
      const before=JSON.stringify(S.chats.james.inv)+JSON.stringify(S.chats.sofia.inv);
      const m=T.respond('james','Watermelon juice\\nPineapple juice\\nClase Azul Reposado\\n86 for report')[0];
      out.card=!!(m&&m.rp&&m.rp.lines.length===3&&m.rp.state==='ask'); out.cardText=m&&m.text;
      T.repApply(S.chats.james,m.rp); out.n86=S.chats.james.rep.length; out.stockSame=(JSON.stringify(S.chats.james.inv)+JSON.stringify(S.chats.sofia.inv))===before;
      const m2=T.respond('james','Pineapple juice do not push for report: too sweet')[0]; T.repApply(S.chats.james,m2.rp);
      out.dedupe=S.chats.james.rep.filter(x=>/pineapple/i.test(x.name)).map(x=>x.k);
      const m3=T.respond('james','Watermelon juice back for report')[0]; T.repApply(S.chats.james,m3.rp); out.afterBack=S.chats.james.rep.map(x=>x.name);
      out.list=!!T.respond('james','report list')[0].rl;
      const w=S.chats.sofia, it=w.inv[0]; it.qty=0; it.fav=true; const it2=w.inv[1]; it2.qty=1; it2.fav=true; const it3=w.inv[2]; it3.qty=0; it3.fav=false;
      const fv=T.repFavSet(w); out.fav=[!!fv[it.id],!!fv[it3.id]];
      T.repApply(S.chats.marco,T.respond('marco','Skewer Platter do not push for report')[0].rp);
      out.rpt=!!(T.respond('admin','daily report')[0]||{}).rpt;
      const d=new Date(), iso=d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2); S.chats.hana.rsv=Object.assign(S.chats.hana.rsv||{},{date:iso,list:[{id:'1',time:'19:00',name:'Plain Guest',pax:2,status:'booked',note:'window'},{id:'2',time:'20:00',name:'Nut Guest',pax:2,status:'booked',note:'Allergy: nuts'},{id:'3',time:'21:00',name:'Star Guest',pax:2,status:'booked',note:'VIP'}]}); const body=T.rpBody(), D=body; out.vip=body.indexOf('Nut Guest')>-1&&body.indexOf('Star Guest')>-1&&body.indexOf('Plain Guest')<0;
      const en=x=>x.replace(/&/g,'&amp;'); out.hasStar=D.indexOf(en(it.name))>-1; out.noUnfav=D.indexOf(en(it3.name))<0;
      out.kitchen=D.indexOf('Skewer Platter')>-1;
      const bl=T.docPdf('Daily report',body,{}), buf=bl; out.pdf=[bl.length, String.fromCharCode.apply(null,buf.slice(0,5))];
      out.html=body.length>1000&&body.indexOf(it.name.replace(/&/g,'&amp;'))>-1&&body.indexOf('Skewer Platter')>-1;
      const t2=T.respond('sofia','Moët & Chandon, Demi Sec, Ice Impérial x 1 sold')[0]; out.soldCard=!!(t2&&(t2.chg||t2.prep||t2.text));
      return out}""")
    print(r)
    bad=[]
    if not(r['p1'] and r['p1']['kind']['k']=='86' and r['p1']['items']==['Watermelon juice']): bad.append('p1')
    if not(r['p2'] and r['p2']['kind']['k']=='86' and len(r['p2']['items'])==3): bad.append('p2')
    if not(r['p3'] and r['p3']['kind']['k']=='dont' and r['p3']['note']=='slow kitchen' and r['p3']['items']==['Skewer Platter']): bad.append('p3')
    if not(r['p4'] and r['p4']['kind']=={'k':'limit','n':12}): bad.append('p4')
    if not(r['p5'] and r['p5']['kind']['k']=='back'): bad.append('p5')
    if not(r['p6'] and r['p6']['kind'] is None): bad.append('p6')
    if r['p7'] is not None or r['p8'] is not None: bad.append('sales report / question must not parse')
    if not r['card']: bad.append('card')
    if not r['stockSame']: bad.append('a report line changed stock')
    if r['n86']!=3: bad.append('n86')
    if r['dedupe']!=['dont']: bad.append('dedupe: one line per name, last kind wins')
    if any('Watermelon' in n for n in r['afterBack']): bad.append('back')
    if not r['list']: bad.append('list')
    if r['fav']!=[True,False]: bad.append('fav')
    if not r['rpt']: bad.append('daily report command')
    if not r['vip']: bad.append('only VIP guests and allergies, no other guest')
    if not(r['hasStar'] and r['noUnfav'] and r['kitchen']): bad.append('report content')
    if r['pdf'][1]!='%PDF-' or r['pdf'][0]<5000: bad.append('pdf')
    if not r['html']: bad.append('html')
    assert not bad and not errs, (bad,errs)
    print('report list rule OK')

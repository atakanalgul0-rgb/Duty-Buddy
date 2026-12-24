import subprocess,json,glob
from openpyxl import load_workbook
from mechanism_data import *
RC=glob.glob('/root/.claude/skills/synced/*/xlsx/scripts/recalc.py')[0]
SC={'full':list(K),'gm only':['gm'],'gm+sommelier':['gm','so'],'gm+hs+sommelier':['gm','hs','so'],'small':['gm','rm','hw','wa','so','hc','cdp','bt'],'arm no rm':['gm','arm','cap','wa','hs','so','fin'],'agm gone':['agm','rm','so','fin'],'arm only':['arm','wa','so'],'rm no gm':['rm','wa','bm','bt','com']}
for n,h in SC.items():
    f=f'/tmp/m_{n.replace(" ","_")}.xlsx';subprocess.run(['python3','mechanism_build.py',f,','.join(h)],check=True)
    j=json.loads(subprocess.run(['python3',RC,f,'120'],capture_output=True,text=True).stdout)
    wb=load_workbook(f,data_only=True);te=wb['Team setup'];ro=wb['Approval routes'];up,ap,do,route=resolve(h);bad=[]
    t=lambda k:K[k][2] if k else ''
    for i,p in enumerate(P):
        k=p[0];r=6+i
        for c,d in(('M',up),('N',ap),('O',do)):
            if (te[f'{c}{r}'].value or '')!=t(d[k]):bad.append((k,c,te[f'{c}{r}'].value,t(d[k])))
    for i,x in enumerate(T):
        e=' → '.join(t(a) for a in route(x[0],START[x[0]])) or 'Own decision'
        if ro[f'M{6+i}'].value!=e:bad.append((x[0],ro[f'M{6+i}'].value,e))
    print(n,j.get('status'),j.get('total_errors'),j.get('not_computed'),'bad',bad[:4]);print('   ',[(x,ro[f'M{6+int(x[1:])-1}'].value) for x in('A01','A02','A08','A10','A16')])

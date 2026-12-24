from mechanism_data import *
from mechanism_rules import TR,AR
from openpyxl import Workbook
from openpyxl.worksheet.properties import PageSetupProperties
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
import sys
F='Arial';DK='0E4F4B';fill=lambda c:PatternFill('solid',fgColor=c)
ln=Side(style='thin',color='D5D9D7');BD=Border(left=ln,right=ln,top=ln,bottom=ln);YEL='FFF8D6'
wb=Workbook();oc=wb.active;oc.title='Org chart';du=wb.create_sheet('Duties and approvals');ro=wb.create_sheet('Approval routes');te=wb.create_sheet('Team setup');qu=wb.create_sheet('Questions for you')
def put(ws,ref,v,size=10,bold=False,color='1D2524',bg=None,wrap=True,h=None,v_='center',bd=True,ital=False):
    c=ws[ref];c.value=v;c.font=Font(name=F,size=size,bold=bold,color=color,italic=ital);c.alignment=Alignment(wrap_text=wrap,vertical=v_,horizontal=h)
    if bg:c.fill=fill(bg)
    if bd:c.border=BD
    return c
def title(ws,t,subs):
    put(ws,'A1',t,16,True,DK,wrap=False,bd=False);ws.row_dimensions[1].height=26
    for i,s in enumerate(subs,2):put(ws,f'A{i}',s,10,color='5F6B68',wrap=False,bd=False)
    ws.sheet_view.showGridLines=False
def heads(ws,r,hs,ws_):
    for i,(h,w) in enumerate(zip(hs,ws_),1):put(ws,f'{L(i)}{r}',h,10,True,'FFFFFF',DK);ws.column_dimensions[L(i)].width=w
    ws.row_dimensions[r].height=32
# ---- Team setup
title(te,'Team setup: who is in the team',['Change only the yellow cells. Put Yes or No and the other sheets change by themselves: duties and approvals move to the right person.','If you change a position name here, it changes everywhere. A boss must stand in a row above his team. New positions: use the empty rows at the bottom.'])
heads(te,5,['Operation','Position','Reports to','In the team?','How many','Deputy (may approve), 1st','Deputy, 2nd','Deputy, 3rd','Work goes to, 1st','Work goes to, 2nd','Work goes to, 3rd','Messages to the GM','Boss today','Approves today','Does the work today'],[17,33,31,11,10,27,27,27,27,27,27,24,31,31,31])
R0=6;ROW={p[0]:R0+i for i,p in enumerate(P)};N1=R0+len(P)-1;NX=N1+8
nm=lambda k:f"='Team setup'!$B${ROW[k]}"
for p in P:
    k=p[0];r=ROW[k];loc=lambda x:f'=$B${ROW[x]}' if x else None
    put(te,f'A{r}',p[1],bold=True,color=COLOR[p[1]]);put(te,f'B{r}',p[2],bold=True,color='0000FF',bg=YEL)
    put(te,f'C{r}',loc(p[3]),bg=YEL);put(te,f'D{r}','Yes',color='0000FF',bg=YEL,h='center',bold=True);put(te,f'E{r}',1,color='0000FF',bg=YEL,h='center')
    cv=(deps(k)+['']*3)[:3]+(covers(k)+['']*3)[:3]
    for c,x in zip('FGHIJK',cv):put(te,f'{c}{r}',loc(x),bg=YEL)
    put(te,f'L{r}',p[7],bg=YEL)
for r in range(N1+1,NX+1):
    for c in 'ABCDEFGHIJKL':put(te,f'{c}{r}',None,bg=YEL,color='0000FF')
def H(x):return f'IF({x}="","No",IFERROR(INDEX($D${R0}:$D${NX},MATCH({x},$B${R0}:$B${NX},0)),"No"))'
for r in range(R0,NX+1):
    if r==R0:up='=""'
    else:
        prev=lambda c:f'INDEX(${c}${R0}:${c}{r-1},MATCH($C{r},$B${R0}:$B{r-1},0))'
        up=f'=IF($B{r}="","",IF($C{r}="","",IF({H(f"$C{r}")}="Yes",$C{r},IFERROR(IF({prev("N")}<>$B{r},{prev("N")},{prev("M")}),"Check boss"))))'
    put(te,f'M{r}',up,color='44504D')
    ch=lambda cs,end:end if not cs else f'IF({H(f"${cs[0]}{r}")}="Yes",${cs[0]}{r},{ch(cs[1:],end)})'
    put(te,f'N{r}',f'=IF($B{r}="","",IF($D{r}="Yes",$B{r},{ch("FGH",f"$M{r}")}))',color='44504D')
    put(te,f'O{r}',f'=IF($B{r}="","",IF($D{r}="Yes",$B{r},{ch("IJK",f"$M{r}")}))',color='44504D')
v1=DataValidation(type='list',formula1='"Yes,No"',allow_blank=True);v2=DataValidation(type='list',formula1=f'=$B${R0}:$B${NX}',allow_blank=True);v3=DataValidation(type='list',formula1=f'"{FREE},{REQ}"',allow_blank=True)
v2.showErrorMessage=False
for v in(v1,v2,v3):te.add_data_validation(v)
v1.add(f'D{R0+1}:D{NX}');v2.add(f'C{R0+1}:C{NX}');v2.add(f'F{R0}:K{NX}');v3.add(f'L{R0}:L{NX}')
te.conditional_formatting.add(f'A{R0}:O{NX}',FormulaRule(formula=[f'$D{R0}="No"'],font=Font(color='A0A8A5'),fill=fill('ECEEED')))
te.freeze_panes='C6'
TS="'Team setup'!";col=lambda c:f"{TS}${c}${R0}:${c}${NX}"
look=lambda c,x:f'INDEX({col(c)},MATCH({x},{col("B")},0))'
# ---- Approval routes
title(ro,'Approval routes: what needs an approval, and who says yes',['Yellow cells are yours to change. Steps go from left to right; the next person sees it only after the one before said yes.','Every topic has ONE named approver, also when two people have the same title. Write the name in the yellow column.'])
heads(ro,5,['ID','What is approved','Who starts it','Step 1','Step 2','Step 3','Step 4','What the approver can do','After the last approval','How fast','Where it comes from','Name of the one approver','Way today (with your team)','Way in a full team','Your change'],[7,40,29,26,26,24,22,46,42,17,16,24,46,46,34])
RR={}
for i,t in enumerate(T):
    r=6+i;RR[t[0]]=r;put(ro,f'A{r}',t[0],bold=True);put(ro,f'B{r}',t[1],bold=True);put(ro,f'C{r}',nm(START[t[0]]),bg=YEL)
    for j,c in enumerate('DEFG'):put(ro,f'{c}{r}',nm(t[2][j]) if j<len(t[2]) else None,bg=YEL)
    put(ro,f'H{r}',t[3]);put(ro,f'I{r}',t[4]);put(ro,f'J{r}',t[5]);put(ro,f'K{r}',t[6],color='0E6B4F' if t[6]==Y else '8A5A00',bold=True);put(ro,f'L{r}',None,bg=YEL)
    put(ro,f'Q{r}',f'=IFERROR({look("O",f"$C{r}")},"")',size=8,color='999999')
    for a,b in zip('DEFG','RSTU'):
        put(ro,f'{b}{r}',f'=IF({a}{r}="","",IFERROR(IF({look("N",f"{a}{r}")}<>$Q{r},{look("N",f"{a}{r}")},IF({look("M",f"{a}{r}")}<>$Q{r},{look("M",f"{a}{r}")},"")),"Check name"))',size=8,color='999999')
    # join, no repeats
    seq='RSTU'
    parts=[f'IF(R{r}="",""," → "&R{r})']
    for n in range(1,4):
        c=seq[n];parts.append(f'IF(OR({c}{r}="",'+','.join(f'{c}{r}={x}{r}' for x in seq[:n])+f'),""," → "&{c}{r})')
    j='&'.join(parts)
    put(ro,f'M{r}',f'=IF(R{r}&S{r}&T{r}&U{r}="","Own decision",MID({j},4,300))',bold=True,bg='EAF5F0')
    put(ro,f'N{r}','=D%d'%r+''.join(f'&IF({c}{r}="",""," → "&{c}{r})' for c in 'EFG'))
    put(ro,f'O{r}',None,bg=YEL);ro.row_dimensions[r].height=44
v4=DataValidation(type='list',formula1=f"={TS}$B${R0}:$B${NX}",allow_blank=True);v4.showErrorMessage=False;ro.add_data_validation(v4);v4.add(f'C6:G{5+len(T)}')
for c in 'QRSTU':ro.column_dimensions[c].hidden=True
ro.freeze_panes='C6'
s=7+len(T)+1
put(ro,f'B{s}','What the sender sees',12,True,DK,bd=False)
for i,(a,b,c) in enumerate([('Waiting','Nobody opened it yet. Stays yellow; the chat goes on as normal.','FFE69A'),('Being looked at','The approver has it open now.','FFF3C9'),('Approved','Everyone in the way said yes.','BFE6D0'),('Changed and approved','The approver changed a line first. The sender sees old and new.','D3E9F7'),('Sent back','Question or correction, with a note. The sender can repair it and send it again.','F9DDBF'),('Rejected','No, with the reason.','F4C7C7')],s+1):
    put(ro,f'B{i}',a,bold=True,bg=c);put(ro,f'C{i}',b,bd=False,wrap=False)
# ---- Duties
title(du,'Duties and approvals of every position',['Under each position: what the person does, and whose approval is needed. Write your wishes in the yellow column "Your change" and send the file back.','Grey position = not in your team now. "Who does it today" shows where the work goes. Change the team on the sheet Team setup, change approvers on the sheet Approval routes.'])
heads(du,5,['No.','Duty','How often','Kind of work','Who does it today','Approval needed from (full team)','Approval today (with your team)','What is approved','Your change'],[7,58,16,13,31,48,48,40,40])
r=6;DR={}
for p in P:
    k=p[0];o=ROW[k]
    put(du,f'A{r}',f"={TS}$B${o}&IF({TS}$D${o}=\"Yes\",\"\",\"   (not in the team)\")",14,True,'FFFFFF',COLOR[p[1]],wrap=False,bd=False)
    for c in 'BCDEFGHI':du[f'{c}{r}'].fill=fill(COLOR[p[1]])
    du.row_dimensions[r].height=27;hr_=r
    put(du,f'G{r}',f"=IF({TS}$C${o}=\"\",\"Top of the tree\",\"Reports to: \"&{TS}$C${o})",10,False,'FFFFFF',COLOR[p[1]],wrap=False,bd=False)
    put(du,f'I{r}',f"=\"Messages to GM: \"&{TS}$L${o}" if k not in('gm','own') else None,9,False,'FFFFFF',COLOR[p[1]],wrap=False,bd=False)
    du.conditional_formatting.add(f'A{r}:I{r}',FormulaRule(formula=[f"{TS}$D${o}=\"No\""],fill=fill('8C9693')));r+=1
    for n,(d,w,ty,t) in enumerate(D[k],1):
        put(du,f'A{r}',n,h='center');put(du,f'B{r}',d);put(du,f'C{r}',w);put(du,f'D{r}',ty,bold=ty=='Approve',color={'Do':'1D2524','Check':'2F5597','Approve':'0E6B4F'}[ty])
        put(du,f'E{r}',f"={TS}${'O' if ty=='Do' else 'N'}${o}",bg='EAF5F0')
        if t:
            q=RR[t];put(du,f'F{r}',f"='Approval routes'!$N${q}");put(du,f'G{r}',f"='Approval routes'!$M${q}",bold=True,bg='EAF5F0');put(du,f'H{r}',f"='Approval routes'!$A${q}&\"  \"&'Approval routes'!$B${q}",color='5F6B68')
        else:
            x='This person gives the approval' if ty=='Approve' else 'No approval needed'
            put(du,f'F{r}',x,color='8A9491');put(du,f'G{r}',x,color='8A9491',bg='EAF5F0');put(du,f'H{r}',None)
        put(du,f'I{r}',None,bg=YEL);du.row_dimensions[r].height=30;DR[(k,n)]=r;r+=1
    for _ in range(1):
        for c in 'ABCDEFGHI':put(du,f'{c}{r}','+' if c=='A' else None,bg=YEL if c!='A' else None,h='center' if c=='A' else None,color='0000FF')
        r+=1
    r+=1
du.freeze_panes='C6'
# ---- Org chart
title(oc,'Organization: who reports to whom',['Read from top to bottom. The arrow goes from the boss to the person below. Grey box = not in your team; the line under it shows who does the work.','Names and Yes / No come from the sheet Team setup. Change them there and this picture changes.'])
W=26;G=4;BC=[2+2*i for i in range(len(COLS))]
oc.column_dimensions['A'].width=3
for c in BC:oc.column_dimensions[L(c)].width=W;oc.column_dimensions[L(c+1)].width=G
lev=lambda l:6+l*4  # name row; +1 status; +2 line ; +3 arrow
for x in range(6,lev(10)):oc.row_dimensions[x].height=15
thick=Side(style='medium',color='5F7470')
def box(c,l,k):
    rr=lev(l);o=ROW[k];C=COLOR[K[k][1]];a=f'{L(c)}{rr}';b=f'{L(c)}{rr+1}'
    put(oc,a,nm(k),11,True,'FFFFFF',C,h='center');put(oc,b,f"=IF({TS}$D${o}=\"Yes\",IF({TS}$E${o}>1,{TS}$E${o}&\" people\",\"1 person\"),\"Work goes to: \"&{TS}$O${o})",9,color='44504D',bg='F3F6F5',h='center')
    oc.row_dimensions[rr].height=34;oc.row_dimensions[rr+1].height=26
    m=Side(style='medium',color=C);oc[a].border=Border(left=m,right=m,top=m);oc[b].border=Border(left=m,right=m,bottom=m)
    oc.conditional_formatting.add(f'{a}',FormulaRule(formula=[f"{TS}$D${o}=\"No\""],fill=fill('B9C0BE'),font=Font(color='FFFFFF')))
    oc.conditional_formatting.add(f'{b}',FormulaRule(formula=[f"{TS}$D${o}=\"No\""],fill=fill('ECEEED'),font=Font(color='8A5A00',italic=True)))
def arrow(c,l):put(oc,f'{L(c)}{lev(l)-1}','▼',11,True,'5F7470',h='center',bd=False,wrap=False)
def bus(l,cols):
    rr=lev(l)-1
    for c in range(min(cols),max(cols)+1):
        cell=oc.cell(rr,c);cell.border=Border(top=thick)
    for c in cols:arrow(c,l);oc.cell(rr,c).border=Border(top=thick)
ci={ch[0]:BC[i] for i,(ch,_) in enumerate(COLS)}
mid=BC[5];box(mid,0,'own');box(mid,1,'gm');arrow(mid,1)
bus(2,[ci[k] for k in('agm','hc','hs','bm','ev','fin','pur','hr')])
bus(3,[ci['hc'],ci['pas'],ci['cst']]);bus(4,[ci['agm'],ci['rec'],ci['gr']])
for i,(ch,l0) in enumerate(COLS):
    for j,k in enumerate(ch):
        box(BC[i],l0+j,k)
        if j and not(k in('sc','arm')):
            if ch[0]=='fin':
                g=L(BC[i]-1)
                put(oc,f'{g}{lev(l0+j)}','└►' if j==3 else '├►',11,True,'5F7470',h='right',bd=False,wrap=False)
                if j==1:put(oc,f'{g}{lev(l0)+2}',None,bd=False)
                for q in range(lev(l0+j-1)+(1 if j==1 else 1),lev(l0+j)):oc[f'{g}{q}'].border=Border(right=None,left=None);put(oc,f'{g}{q}','│',11,True,'5F7470',h='center',bd=False,wrap=False)
            else:arrow(BC[i],l0+j)
for i,(ch,l0) in enumerate(COLS):
    if l0==2:
        put(oc,f'{L(BC[i])}{4}',K[ch[0]][1].upper(),10,True,COLOR[K[ch[0]][1]],h='center',bd=False)
for k,l in(('gm',1),('hc',2),('rm',3)):
    c=mid if k=='gm' else ci['agm'] if k=='rm' else ci['hc'];put(oc,f'{L(c)}{lev(l)+2}','│',11,True,'5F7470',h='center',bd=False,wrap=False)
oc.freeze_panes='A5'
# ---- Questions
title(qu,'Questions for you',['If you do not answer, I build it the way it says in "What I do if you say nothing".'])
heads(qu,5,['No.','Question','Why it matters','What I do if you say nothing','Your answer'],[6,62,56,56,40])
Q=[('Orders: Head Sommelier, then GM, then Finance. Is this order right?','You said first "to Finance" and then "first to the GM".','Head Sommelier → GM → Finance'),
('Do Head Sommelier, Bar Manager and Head Chef report to the GM, or to the Restaurant Manager?','You said GM. In our older hotel file they were under the Restaurant Manager.','They report to the GM'),
('When a manager corrects a clock-in, does the staff member SEE the change?','You did not want the person to approve it. But if hours change without the person knowing, it can become a pay complaint. Seeing it protects both sides.','The person sees the change and the reason, can write a note, but does not approve'),
('Is there an amount under which the GM does not need to approve an order?','Small orders would go faster.','No limit: every order goes to the GM'),
('The GM makes an order himself. Who approves it?','Nobody should approve his own money. Only the Owner is above the GM.','It goes to the Owner, then to Finance'),
('The one approver is on leave. What happens?','You said he can still approve from the phone.','He still approves. After 24 hours the deputy also gets it'),
('Captain and Supervisor: one position with two names?','You said places use one of the two names.','One position; the restaurant chooses the name'),
('Are Reception and Guest Relations under the Restaurant Manager?','You did not name them in this message.','Yes, under the Restaurant Manager'),
('Shift plans of wine, bar and kitchen: does the head of the department decide alone, or also the GM?','You said the Restaurant Manager approves shift plans; that fits the floor.','Head of department, then GM'),
('No Head Waiter, Captain or Assistant Manager in a small place: is it right that daily work goes down to the team and approvals go up to the manager?','This is the main rule of the mechanism.','Yes')]
for i,q in enumerate(Q,1):
    r=5+i;put(qu,f'A{r}',i,h='center')
    for c,x in zip('BCD',q):put(qu,f'{c}{r}',x,bold=c=='B')
    put(qu,f'E{r}',None,bg=YEL);qu.row_dimensions[r].height=58
ru=wb.create_sheet('Rules',2);title(ru,'Rules of the team app',['Short list of every rule for people, approvals, messages, checklists and hours. Not built in the app yet. Write your wish in the yellow column.','Green = your words. Brown = my suggestion, you can say no.'])
heads(ru,5,['No.','Subject','Rule','Example','Where it comes from','OK or change?'],[6,24,84,56,20,40])
for i,(s_,t_,e_,o_) in enumerate(TR,1):
    q=5+i;put(ru,f'A{q}',i,h='center');put(ru,f'B{q}',s_,bold=True);put(ru,f'C{q}',t_,11);put(ru,f'D{q}',e_ or None,color='5F6B68');put(ru,f'E{q}',o_,bold=True,color='8A5A00' if o_=='My suggestion' else '0E6B4F');put(ru,f'F{q}',None,bg=YEL);ru.row_dimensions[q].height=32
for q in range(6+len(TR),12+len(TR)):
    for c in 'ABCDEF':put(ru,f'{c}{q}','+' if c=='A' else None,bg=None if c=='A' else YEL,h='center' if c=='A' else None)
ar=wb.create_sheet('App rules today');title(ar,'Rules that already work in the app',['The most important rules of Duty Buddy today (Sidekick 196), in short words. The number is the place in the full rule list of the app.'])
heads(ar,5,['No.','Subject','Rule','Number','Your comment'],[6,26,104,14,44])
for i,(s_,t_,n_) in enumerate(AR,1):
    q=5+i;put(ar,f'A{q}',i,h='center');put(ar,f'B{q}',s_,bold=True);put(ar,f'C{q}',t_,11);put(ar,f'D{q}',n_,h='center',color='5F6B68');put(ar,f'E{q}',None,bg=YEL);ar.row_dimensions[q].height=32
ru.freeze_panes='C6';ar.freeze_panes='C6'
for ws,land in((ru,1),(ar,1),(oc,1),(du,1),(ro,1),(te,1),(qu,1)):
    ws.page_setup.orientation='landscape';ws.page_setup.paperSize=8;ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0 if ws is not oc else 1;ws.sheet_properties.pageSetUpPr=PageSetupProperties(fitToPage=True)
    if ws is not oc:ws.print_title_rows='5:5'
oc.sheet_view.zoomScale=80
out=sys.argv[1]
if len(sys.argv)>2:
    h=set(sys.argv[2].split(','))|{'own'}
    for k in K:te[f'D{ROW[k]}']='Yes' if k in h else 'No'
wb.save(out)

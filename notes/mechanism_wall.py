from mechanism_data import *
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor as X
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import glob
mm=72/25.4
g=lambda n:glob.glob(f'/usr/share/fonts/**/{n}.ttf',recursive=True)[0]
pdfmetrics.registerFont(TTFont('R',g('LiberationSans-Regular')));pdfmetrics.registerFont(TTFont('B',g('LiberationSans-Bold')))
W,H=841*mm,594*mm;c=canvas.Canvas('Duty_Buddy_Org_Chart_A1.pdf',pagesize=(W,H));c.setTitle('Duty Buddy: positions, duties and approvals')
SW=pdfmetrics.stringWidth
def wrap(t,f,s,w):
    o=[];l=''
    for x in t.split():
        if SW((l+' '+x).strip(),f,s)>w and l:o.append(l);l=x
        else:l=(l+' '+x).strip()
    return o+[l]
short=lambda k:{'gm':'GM','agm':'AGM','fin':'Finance','rm':'Restaurant Manager','cap':'Captain'}.get(k,K[k][2])
M=16*mm;N=len(COLS);GAP=5.5*mm;CW=(W-2*M-GAP*(N-1))/N
FS=8.8;LH=10.3;TS=11.6;PAD=5
def lines(k,w):
    o=[]
    for d,_,ty,t in D[k]:
        for i,x in enumerate(wrap(d,'R',FS,w-2*PAD-7)):o.append(('•' if i==0 else '',x,'R','2A3331'))
        if t:
            for x in wrap('Approval: '+' → '.join(short(s) for s in TI[t][2]),'B',FS-.6,w-2*PAD-7):o.append(('',x,'B','0E6B4F'))
    return o
def hh(k,w):return 8+len(wrap(K[k][2],'B',TS,w-2*PAD))*13+11+len(lines(k,w))*LH+7
top=W/2
wide=150*mm
pos={}
for i,(ch,l0) in enumerate(COLS):
    for j,k in enumerate(ch):pos[k]=(M+i*(CW+GAP),l0+j,CW)
pos['own']=(top-wide/2,0,wide);pos['gm']=(top-wide/2,1,wide)
LV=max(l for _,l,_ in pos.values())+1
RH=[max(hh(k,w) for k,(x,l,w) in pos.items() if l==n) for n in range(LV)]
VG=(H-34*mm-20*mm-sum(RH))/(LV-1);print('gap mm',VG/mm);assert VG>4*mm
Yy=[H-34*mm-sum(RH[:n])-VG*n for n in range(LV)]
def draw(k):
    x,l,w=pos[k];y=Yy[l];h=hh(k,w);C=X('#'+COLOR[K[k][1]]);tl=wrap(K[k][2],'B',TS,w-2*PAD);th=8+len(tl)*13+9
    c.setFillColor(X('#FFFFFF'));c.setStrokeColor(C);c.setLineWidth(1.2);c.roundRect(x,y-h,w,h,5,1,1)
    c.saveState();p=c.beginPath();p.roundRect(x,y-h,w,h,5);c.clipPath(p,0,0);c.setFillColor(C);c.rect(x,y-th,w,th,0,1);c.restoreState()
    c.setFillColor(X('#FFFFFF'));yy=y-14
    for t in tl:c.setFont('B',TS);c.drawString(x+PAD,yy,t);yy-=13
    c.setFont('R',6.6);c.drawString(x+PAD,yy+3,'Reports to '+short(K[k][3]) if K[k][3] else 'Top of the tree')
    yy=y-th-10
    for b,t,f,col in lines(k,w):
        c.setFillColor(X('#'+col));c.setFont('R',FS);c.drawString(x+PAD,yy,b);c.setFont(f,FS if f=='R' else FS-.6);c.drawString(x+PAD+7,yy,t);yy-=LH
    return y-h
def line(*p):
    c.setStrokeColor(X('#5F7470'));c.setLineWidth(1.6)
    for a,b in zip(p,p[1:]):c.line(*a,*b)
def head(x,y):c.setFillColor(X('#5F7470'));p=c.beginPath();p.moveTo(x-4,y+7);p.lineTo(x+4,y+7);p.lineTo(x,y);p.close();c.drawPath(p,0,1)
kids={}
for p in P:kids.setdefault(p[3],[]).append(p[0])
for b,ks in kids.items():
    if not b:continue
    x,l,w=pos[b];cx=x+w/2;yb=Yy[l]-hh(b,w)
    if b=='fin':
        sx=x-GAP/2;line((x,Yy[l]-12),(sx,Yy[l]-12),(sx,Yy[pos[ks[-1]][1]]-12))
        for k in ks:yk=Yy[pos[k][1]]-12;line((sx,yk),(x,yk))
        continue
    bus=Yy[l+1]+VG*.5
    line((cx,yb),(cx,bus));xs=[pos[k][0]+pos[k][2]/2 for k in ks]
    line((min(xs+[cx]),bus),(max(xs+[cx]),bus))
    for k,q in zip(ks,xs):line((q,bus),(q,Yy[l+1]+5));head(q,Yy[l+1])
for k in pos:draw(k)
c.setFillColor(X('#0E4F4B'));c.setFont('B',30);c.drawString(M,H-22*mm,'Who reports to whom, who does what, who approves')
c.setFont('R',12);c.setFillColor(X('#5F6B68'));c.drawString(M,H-29*mm,'The arrow goes from the boss to the person below.  Green text = whose approval is needed, in this order.  Draft of 23 December 2026.')
c.setFont('B',12);c.setFillColor(X('#0E4F4B'));x=pos['gm'][0]+wide+20*mm;y=H-36*mm;c.drawString(x+120*mm,y,'If a position is empty')
c.setFont('R',10);c.setFillColor(X('#2A3331'))
for i,t in enumerate(['Daily work goes to the next person in the same department.','Checks and approvals go to the deputy, then up to the next boss.','Nobody approves his own request: it goes one step higher.','One topic has one named approver, also with two people in the same title.']):c.drawString(x+120*mm,y-15*(i+1),'•  '+t)
c.save()

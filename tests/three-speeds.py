# RULE: three speeds: .15s for a tap, .25s for a card, .4s for a page. Other times only for the opening film, the search at the bottom,
# things that repeat (loading), a number or bar that grows (.6s and more), and the ring of holding a button (.52s linear).
import re,os
L=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','index.html')).read().split('\n'); bad=[]
for i,l in enumerate(L[40:],41):
    if len(l)>60000: continue
    for p in re.findall(r"(?:transition|animation):([^;}'\"]*)",l):
        if re.search(r'infinite|linear|var\(--e\)|none|transform \.38s|cubic-bezier\(\.4,0,\.7,\.2\)',p): continue
        for c in re.split(r',(?![^(]*\))',p):
            q=re.search(r'(?<![\w.])(\d*\.?\d+)(ms|s)\b',c)
            if q:
                v=float(q.group(1))/(1000 if q.group(2)=='ms' else 1)
                if 0<v<.6 and v not in (.15,.25,.4): bad.append((i,c.strip()))
assert not bad,('use .15s, .25s or .4s',bad); print('three-speeds OK')

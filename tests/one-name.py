# RULE: a function name is used once. In one file the last one wins, and everything that meant the first one breaks without a word
# (Undo in Last changes and saving a file in the Huawei app were dead this way). Also: the Huawei app gets plain base64.
# Run with the repo's index.html served on :8768.
import re,os,collections,base64
from playwright.sync_api import sync_playwright
c=collections.Counter(re.findall(r'^(?:async )?function (\w+)\(',open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','index.html')).read(),re.M))
assert not [k for k,v in c.items() if v>1],('two functions with one name',[k for k,v in c.items() if v>1])
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(); g.route('**/fonts.*/**',lambda r:r.abort())
    g.add_init_script("window.__DB_TEST__=function(t){window.__T=t;};window.DutyShell={saveFile:function(n,d){window.__F=[n,d];}}"); g.goto('http://localhost:8768/index.html'); g.wait_for_timeout(3000)
    raw=bytes(range(256))*41+b'x'; g.evaluate("a=>__T.saveFile('t.pdf',new Uint8Array(a))",list(raw)); g.wait_for_timeout(500); n,d=g.evaluate('window.__F')
    assert n=='t.pdf' and '+' in d and '/' in d and len(d)%4==0 and base64.b64decode(d,validate=True)==raw
    b.close(); print('one-name OK')

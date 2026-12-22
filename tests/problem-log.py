# Run: python3 -m http.server 8768 in repo root, then python3 tests/problem-log.py
# Rule 55: an unexpected close is logged with its page; a normal close and a failed update check are not logged.
from playwright.sync_api import sync_playwright
U='http://localhost:8768/index.html'
L="()=>JSON.parse(localStorage.getItem('dutybuddy.errlog')||'[]')"
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(); ctx.add_init_script("try{localStorage.setItem('dutybuddy.tour','1')}catch(e){}; if(window.ServiceWorkerRegistration)ServiceWorkerRegistration.prototype.update=function(){window.__up=1; return Promise.reject(new Error('Failed to update a ServiceWorker'));}")
    pg=ctx.new_page(); pg.route("**/fonts.*/**",lambda r:r.abort()); pg.goto(U); pg.wait_for_timeout(3000); assert pg.evaluate("window.__up")==1
    pg.goto('about:blank'); pg.goto(U); pg.wait_for_timeout(2500); assert pg.evaluate(L)==[],pg.evaluate(L)      # normal close
    pg.evaluate("location.hash='sofia-counting'"); pg.wait_for_timeout(500); last=pg.evaluate("localStorage.getItem('dutybuddy.alive.last')"); assert 'sofia-counting' in last,last
    pg.goto('about:blank'); q=ctx.new_page(); q.add_init_script("if(!sessionStorage.x){sessionStorage.x=1; localStorage.setItem('dutybuddy.alive','1');}"); q.goto(U); q.wait_for_timeout(1500)   # crash = the mark stayed on
    l=q.evaluate(L); assert len(l)==1 and 'unexpectedly' in l[0]['msg'] and 'page: sofia-counting' in l[0]['at'] and 'last sign' in l[0]['at'],l
    print(l[0]['at']); print('OK problem-log'); b.close()

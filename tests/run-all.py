# Runs every guard test. Used by GitHub before a release (.github/workflows/release.yml) and by hand:
#   python3 tests/run-all.py            all tests, two at a time
#   python3 tests/run-all.py --part 2/3 only the second third (GitHub runs three parts side by side)
# It starts its own server on :8768. A test that fails is tried once more; if it fails twice, the release stops.
import os,sys,glob,subprocess,time,threading,http.server,functools,socketserver
os.environ['TZ']='Asia/Dubai' # the clock of the restaurant: GitHub runs on UTC, where the night before 4:00 is another day (find-everything.py failed at 00:30 UTC)
from concurrent.futures import ThreadPoolExecutor
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class S(socketserver.ThreadingMixIn,http.server.HTTPServer): daemon_threads=True
try: threading.Thread(target=S(('127.0.0.1',8768),functools.partial(H,directory=ROOT)).serve_forever,daemon=True).start()
except OSError: print('port 8768 is in use: using the server that is running there')
T=sorted(f for f in glob.glob('tests/*.py') if not f.endswith('run-all.py'))
if '--part' in sys.argv: a,b=map(int,sys.argv[sys.argv.index('--part')+1].split('/')); T=T[a-1::b]
def one(f):
    for go in (1,2):
        t=time.time()
        try: r=subprocess.run([sys.executable,f],capture_output=True,text=True,timeout=420); ok=r.returncode==0; out=(r.stdout+r.stderr)
        except subprocess.TimeoutExpired: ok=False; out='no answer after 7 minutes'
        if ok: print(('OK    ' if go==1 else 'OK 2nd')+' %s (%d s)'%(f,time.time()-t),flush=True); return None
    print('FAIL   '+f,flush=True); return (f,out)
with ThreadPoolExecutor(2) as ex: bad=[x for x in ex.map(one,T) if x]
for f,o in bad: print('\n=====',f,'\n'+o[-3000:])
if os.environ.get('GITHUB_ACTIONS'):
    for f,o in bad: print('::error title=%s::%s'%(f,' | '.join(o.strip().split('\n')[-4:])[-900:].replace('%','%25')))
print('\n%d tests, %d failed'%(len(T),len(bad))); sys.exit(1 if bad else 0)

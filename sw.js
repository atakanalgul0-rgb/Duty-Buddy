const PR=/\/test\/$/.test(new URL(self.registration.scope).pathname); /* the test version keeps its own cache and never touches the one of the released app */
const V=(PR?'practice-':'')+'dutybuddy-sidekick219';
const CORE=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./icon-180.png','./get.html','./opening.mp4','./opening-logo.png'];
// the Excel and PDF readers (2.4 MB): fetched once, kept over updates, so a file opens without internet. They never block an update.
const LIB=['./lib/xlsx.full.min.js','./lib/pdf.min.js','./lib/pdf.worker.min.js','./lib/jszip.min.js'], L='dutybuddy-lib1';
self.addEventListener('message',e=>{if(e.data==='lib')e.waitUntil(caches.open(L).then(c=>Promise.all(LIB.map(u=>c.match(u).then(h=>h||c.add(u).catch(()=>{}))))));});
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()));});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>/^practice-/.test(k)===PR&&k!==V&&k!==L&&k!=='dutybuddy-ext'&&!/^(webllm|wllama)/i.test(k)).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});
self.addEventListener('fetch',e=>{
  const r=e.request; if(r.method!=='GET')return; const u=new URL(r.url); if(!PR&&u.origin===location.origin&&/\/test\//.test(u.pathname))return;
  if(u.hostname==='api.anthropic.com'||/supabase\.co$/.test(u.hostname)||/huggingface\.co$|\.hf\.co$|githubusercontent\.com$/.test(u.hostname))return;
  if(u.origin===location.origin&&/\/lib\/[^/]+\.js$/.test(u.pathname)){e.respondWith(caches.open(L).then(c=>c.match(r,{ignoreSearch:true}).then(h=>h||fetch(r).then(res=>{if(res.ok)c.put(r,res.clone()); return res;}))));return;}
  if(u.origin===location.origin&&/\.mp4$/i.test(u.pathname)){e.respondWith(film(r,u));return;}
  if(u.origin===location.origin){
    // app files: open instantly from the phone, refresh quietly when online
    e.respondWith(caches.open(V).then(c=>c.match(r,{ignoreSearch:true}).then(hit=>{
      const net=fetch(r).then(res=>{if(res.ok)c.put(r,res.clone()); return res;}).catch(()=>hit);
      return hit||net;
    })));
    return;
  }
  // fonts and the Excel/PDF readers: keep a copy after first use so they also work offline
  e.respondWith(caches.open('dutybuddy-ext').then(c=>c.match(r).then(hit=>hit||fetch(r).then(res=>{if(res.ok||res.type==='opaque')c.put(r,res.clone()); return res;}).catch(()=>hit))));
});
// the opening film: kept whole in the cache; a video asks for parts (Range), so answer with 206 from the cached copy (Safari and the Huawei view need this, also offline)
function film(r,u){
  const key=u.origin+u.pathname;
  return caches.open(V).then(c=>c.match(key).then(hit=>hit||fetch(key).then(res=>{if(res.status===200)c.put(key,res.clone()); return res;})).then(res=>{
    const rg=r.headers.get('range'); if(!rg||res.status!==200)return res;
    return res.blob().then(b=>{
      const n=b.size, m=/bytes=(\d*)-(\d*)/.exec(rg); let s=0,en=n-1;
      if(m&&m[1]!==''){s=+m[1]; if(m[2]!=='')en=Math.min(+m[2],n-1);} else if(m&&m[2]!==''){s=Math.max(0,n-(+m[2]));}
      if(s>en||s>=n)return new Response(null,{status:416,headers:{'Content-Range':'bytes */'+n}});
      return new Response(b.slice(s,en+1),{status:206,statusText:'Partial Content',headers:{'Content-Type':'video/mp4','Content-Range':'bytes '+s+'-'+en+'/'+n,'Content-Length':String(en-s+1),'Accept-Ranges':'bytes'}});
    });
  }));
}

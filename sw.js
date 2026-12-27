const CACHE_VERSION='rhythm-archive-v63-official-scores-20261228';
const APP_SHELL=['./','./score-tools.js','./sdvx-data.js','./index.html','./osu-taiko.html','./taiko-replay-engine.js','./taiko-replay-ui.js','./taiko-curriculum.js','./taiko-library.js','./taiko-practice-export.js','./taiko-error-lab.js','./taiko-speed-lab.js','./taiko-growth.js','./taiko-rating.js','./taiko-diagnosis.js','./taiko-backup.js','./taiko-boss.js','./taiko-input-dna.js','./taiko-comparison.js','./taiko-smart.js','./taiko-storage.js','./taiko-ghost.js','./taiko-live-ghost.js','./taiko-progress.js','./taiko-weekly.js','./taiko-core.js','./taiko-visual.js','./taiko-record-center.js','./taiko-workspace.js','./taiko-arcade.css','./vendor/lzma-d.js','./manifest.webmanifest','./icons/icon-192.png','./icons/icon-512.png'];
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE_VERSION).then(cache=>cache.addAll(APP_SHELL))));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('rhythm-archive-')&&k!==CACHE_VERSION).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('message',event=>{if(event.data?.type==='SKIP_WAITING')self.skipWaiting()});
self.addEventListener('fetch',event=>{
 const req=event.request,url=new URL(req.url);if(req.method!=='GET'||url.origin!==self.location.origin)return;
 if(req.mode==='navigate'){
  event.respondWith(fetch(req,{cache:'no-cache'}).then(async res=>{if(res.ok){const cache=await caches.open(CACHE_VERSION);await cache.put(req,res.clone()).catch(()=>{});}return res;}).catch(async()=>{const cache=await caches.open(CACHE_VERSION);return await cache.match(req,{ignoreSearch:true})||await cache.match(url.pathname.endsWith('/osu-taiko.html')?'./osu-taiko.html':'./index.html')||new Response('Offline',{status:503});}));return;
 }
 event.respondWith((async()=>{const cache=await caches.open(CACHE_VERSION);try{const res=await fetch(req);if(res.ok)await cache.put(req,res.clone()).catch(()=>{});return res}catch{return await cache.match(req)||new Response('Offline',{status:503})}})());
});
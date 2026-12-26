const C="sky-v15";
self.addEventListener("install",e=>e.waitUntil(caches.open(C).then(c=>c.addAll(["./","manifest.json","icon-180.png"])).then(()=>self.skipWaiting())));
self.addEventListener("activate",e=>e.waitUntil(self.clients.claim()));
self.addEventListener("message",e=>e.waitUntil((async()=>{const c=await caches.open(C);for(const i of e.data){const u="a/"+i+".mp3";if(!await c.match(u))try{await c.add(u)}catch(x){}}})()));
self.addEventListener("fetch",e=>{if(e.request.method!=="GET"||/\/asr\//.test(e.request.url)||new URL(e.request.url).origin!==location.origin)return;e.respondWith((async()=>{const c=await caches.open(C),h=await c.match(e.request);if(h&&/\.(mp3|png|webp)$/.test(e.request.url))return h;try{const r=await fetch(e.request.url,{cache:'no-cache'});if(r.ok&&new URL(e.request.url).origin===location.origin)c.put(e.request,r.clone());return r}catch(x){return h||c.match("./")}})())});

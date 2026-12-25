import json,os,re,hashlib
from PIL import Image,ImageDraw
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s=open('page.html').read()
def r(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
J=json.load(open('jobs.json'));M={}
for t,v,_ in J:
    h=hashlib.sha1((v+t).encode()).hexdigest()[:10]
    if os.path.exists(f'../site/a/{h}.mp3'): M[t]=h
for f in os.listdir('../site/a'):
    if f[:-4] not in M.values(): os.remove('../site/a/'+f)
print('clips',len(M),'missing',len(J)-len(M))
s=re.sub(r'<meta name="claude:search"[^>]*>\n','',s);s=re.sub(r'<link rel="stylesheet" href="https://fonts[^>]*>\n','',s)
r('content="width=device-width,initial-scale=1"','content="width=device-width,initial-scale=1,viewport-fit=cover"')
r('</title>','''</title>
<meta name="robots" content="noindex"><meta name="theme-color" content="#ffcf1a" media="(prefers-color-scheme:light)"><meta name="theme-color" content="#3a2f08" media="(prefers-color-scheme:dark)">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="SKY终身学习">
<link rel="manifest" href="manifest.json"><link rel="apple-touch-icon" href="icon-180.png"><link rel="icon" href="icon-180.png">''')
r('<button id="good">','<button id="rec" hidden>录音对比</button><button id="good">')
r('<script>\n/* 场景数据',open('shim.html').read().replace('__MAP__',json.dumps(M,ensure_ascii=False).replace('<','\\u003c'))+'<script>\n/* 场景数据')
open('../site/index.html','w').write(s)
json.dump({"name":"SKY终身学习","short_name":"SKY终身学习","start_url":"./","display":"standalone","background_color":"#ffcf1a","theme_color":"#ffcf1a","icons":[{"src":f"icon-{n}.png","sizes":f"{n}x{n}","type":"image/png"} for n in(180,512)]},open('../site/manifest.json','w'),ensure_ascii=False)
open('../site/sw.js','w').write('''const C="en-v1";
self.addEventListener("install",e=>e.waitUntil(caches.open(C).then(c=>c.addAll(["./","manifest.json","icon-180.png"])).then(()=>self.skipWaiting())));
self.addEventListener("activate",e=>e.waitUntil(self.clients.claim()));
self.addEventListener("message",e=>e.waitUntil((async()=>{const c=await caches.open(C);for(const i of e.data){const u="a/"+i+".mp3";if(!await c.match(u))try{await c.add(u)}catch(x){}}})()));
self.addEventListener("fetch",e=>{if(e.request.method!=="GET")return;e.respondWith((async()=>{const c=await caches.open(C),h=await c.match(e.request);if(h&&/\\.(mp3|png)$/.test(e.request.url))return h;try{const r=await fetch(e.request);if(r.ok&&new URL(e.request.url).origin===location.origin)c.put(e.request,r.clone());return r}catch(x){return h||c.match("./")}})())});
''')
im=Image.new('RGB',(1024,1024),'#ffcf1a');d=ImageDraw.Draw(im)
d.rounded_rectangle((170,210,854,700),120,fill='#c81e14');d.polygon([(300,660),(300,850),(500,660)],fill='#c81e14')
for x,h in((320,90),(416,190),(512,290),(608,190),(704,90)):d.rounded_rectangle((x-26,455-h/2,x+26,455+h/2),26,fill='#fff')
for n in(180,512):im.resize((n,n),Image.LANCZOS).save(f'../site/icon-{n}.png')

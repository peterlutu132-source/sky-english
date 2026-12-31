import json,os,re,hashlib
from PIL import Image,ImageDraw
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s=open('page.html').read()
def r(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
import subprocess;subprocess.run(['node','jobs.js'],check=True)  # 清单必须按当前内容重算，否则会误删新语音
J=json.load(open('jobs.json'));M={}
for t,v,_ in J:
    h=hashlib.sha1((v+t).encode()).hexdigest()[:10]
    if os.path.exists(f'../site/a/{h}.mp3'): M[t]=h
KEEP=set(M.values())|{hashlib.sha1((v+t).encode()).hexdigest()[:10] for t,v,_ in json.load(open('jobs-friend.json'))}
for f in os.listdir('../site/a'):
    if f[:-4] not in KEEP: os.remove('../site/a/'+f)
print('clips',len(M),'missing',len(J)-len(M))
s=re.sub(r'<meta name="claude:search"[^>]*>\n','',s);s=re.sub(r'<link rel="stylesheet" href="https://fonts[^>]*>\n','',s)
r('content="width=device-width,initial-scale=1"','content="width=device-width,initial-scale=1,viewport-fit=cover"')
r('</title>','''</title>
<meta name="robots" content="noindex"><meta name="theme-color" content="#ffc91a">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="SKY Power">
<link rel="manifest" href="manifest.json"><link rel="apple-touch-icon" href="icon-180.png"><link rel="icon" href="icon-180.png">''')
r('<!--rec-->','<button id="rec" hidden>录音对比</button>')
r('<script>\n/* 场景数据',open('shim.html').read().replace('__MAP__',json.dumps(M,ensure_ascii=False).replace('<','\\u003c'))+'<script>\n/* 场景数据')
s=s.replace('src="voice.js"','src="voice.js?v='+hashlib.sha1(open('voice.js','rb').read()).hexdigest()[:8]+'"');s=s.replace('src="night.js"','src="night.js?v='+hashlib.sha1(open('night.js','rb').read()).hexdigest()[:8]+'"');ver=hashlib.sha1(s.encode()).hexdigest()[:10];s=s.replace('__VER__',ver);json.dump({'v':ver},open('../site/version.json','w'))
open('../site/index.html','w').write(s)
import shutil;
for n in ('news','books','cases','masters','explore','stories','deep','history','places','borders','rivers'):json.load(open(n+'.json'));shutil.copy(n+'.json',f'../site/{n}.json')
json.dump({"name":"SKY Power","short_name":"SKY Power","start_url":"./","display":"standalone","background_color":"#ffc91a","theme_color":"#ffc91a","icons":[{"src":f"icon-{n}.png","sizes":f"{n}x{n}","type":"image/png"} for n in(180,512)]},open('../site/manifest.json','w'),ensure_ascii=False)
open('../site/sw.js','w').write('''const C="sky-v15";
self.addEventListener("install",e=>e.waitUntil(caches.open(C).then(c=>c.addAll(["./","manifest.json","icon-180.png"])).then(()=>self.skipWaiting())));
self.addEventListener("activate",e=>e.waitUntil(self.clients.claim()));
self.addEventListener("message",e=>e.waitUntil((async()=>{const c=await caches.open(C);for(const i of e.data){const u="a/"+i+".mp3";if(!await c.match(u))try{await c.add(u)}catch(x){}}})()));
self.addEventListener("fetch",e=>{if(e.request.method!=="GET"||/\\/asr\\//.test(e.request.url)||new URL(e.request.url).origin!==location.origin)return;e.respondWith((async()=>{const c=await caches.open(C),h=await c.match(e.request);if(h&&/\\.(mp3|png|webp)$/.test(e.request.url))return h;try{const r=await fetch(e.request.url,{cache:'no-cache'});if(r.ok&&new URL(e.request.url).origin===location.origin)c.put(e.request,r.clone());return r}catch(x){return h||c.match("./")}})())});
''')
for n in(180,512):im=Image.open('icon.png').convert('RGB').resize((n,n),Image.LANCZOS);im.save(f'../site/icon-{n}.png')
shutil.copy('voice.js','../site/voice.js');shutil.copy('night.js','../site/night.js');shutil.copytree('asr','../site/asr',dirs_exist_ok=True)
for n in('maplibre-gl.js','maplibre-gl-worker.js','maplibre-gl.css'):shutil.copy(n,'../site/'+n)
import subprocess,sys;subprocess.run([sys.executable,'build_friend.py'],check=True)

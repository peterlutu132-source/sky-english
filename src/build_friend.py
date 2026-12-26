# 朋友版：生成 site/sunny/（内容 friend.json，页面 friend.html，语音共用 site/a/）
import json,os,hashlib
os.chdir(os.path.dirname(os.path.abspath(__file__)));O='../site/sunny';os.makedirs(O,exist_ok=True)
D=json.load(open('friend.json'));M={}
for t,v,_ in json.load(open('jobs-friend.json')):
    h=hashlib.sha1((v+t).encode()).hexdigest()[:10]
    if os.path.exists(f'../site/a/{h}.mp3'):M[t]=h
    else:print('缺语音',t)
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
s=open('friend.html').read().replace('__LOGO__',open('friend-icon.svg').read().split('>',1)[1].replace('</svg>','')).replace('__DATA__',J(D)).replace('__MAP__',J(M)).replace('../voice.js','../voice.js?v='+hashlib.sha1(open('voice.js','rb').read()).hexdigest()[:8],1);v=hashlib.sha1(s.encode()).hexdigest()[:10]
open(O+'/index.html','w').write(s.replace('__VER__',v));json.dump({'v':v},open(O+'/version.json','w'))
json.dump({"name":"Sunny Power","short_name":"Sunny Power","start_url":"./","scope":"./","display":"standalone","background_color":"#ffc91a","theme_color":"#ffc91a","icons":[{"src":f"icon-{n}.png","sizes":f"{n}x{n}","type":"image/png"} for n in(180,512)]},open(O+'/manifest.json','w'),ensure_ascii=False)
if not os.path.exists(O+'/icon-512.png'):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch()
        for n in(180,512):
            g=b.new_page(viewport={'width':n,'height':n});g.set_content('<style>*{margin:0}svg{display:block;width:100vw}</style>'+open('friend-icon.svg').read());g.screenshot(path=f'{O}/icon-{n}.png')
print('sunny',len(M))

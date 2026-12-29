"""英语词句库：lang.json -> 写进 page.html，生成语音，重新构建。每日任务改完 lang.json 后运行：python3 src/lang.py
lang.json 是批次数组：{"d":"YYYY-MM-DD","c":分类,"w":[[英文,音标,中文,例句],…],"s":[[英文,中文],…]}"""
import json,re,os,subprocess,sys,urllib.request,importlib.util
os.chdir(os.path.dirname(os.path.abspath(__file__)))
C=['行业','工作','餐厅','机场','打车','酒店','购物','日常','办事']
B=json.load(open('lang.json',encoding='utf8'));W={};S={}
h=open('page.html',encoding='utf8').read()
js='const h=require("fs").readFileSync("page.html","utf8");const [S,L,H]=eval("(()=>{"+h.match(/const SCENES=[\\s\\S]*?(?=<\\/script>)/)[0]+";return [SCENES,LESSONS,HF]})()");const E=S.filter(s=>s.lang!=="es");console.log(JSON.stringify([E.flatMap(s=>s.words.map(w=>w[0])).concat(H.en.top.map(w=>w[0]),H.en.extra.map(w=>w[0])),H.en.lines.map(l=>l[0]).concat(E.flatMap(s=>s.lines.map(l=>l[1])))]))'
a,b=json.loads(subprocess.check_output(['node','-e',js]));W=set(x.lower() for x in a);S=set(x.lower() for x in b)
err=[]
for x in B:
    if x['c'] not in C or not re.fullmatch(r'\d{4}-\d\d-\d\d',x['d']):err.append(f"分类或日期不对 {x['c']} {x['d']}")
    for w in x['w']:
        if len(w)!=4 or not all(w):err.append(f'词条要 4 项 {w}');continue
        if w[0].lower() in W:err.append(f'词重复 {w[0]}')
        W.add(w[0].lower())
    for s in x['s']:
        if len(s)!=2 or not all(s):err.append(f'句子要 2 项 {s}');continue
        if s[0].lower() in S:err.append(f'句子重复 {s[0]}')
        S.add(s[0].lower())
if err:sys.exit('\n'.join(err))
t='const LX='+json.dumps(B,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+';/*LX*/'
h,n=re.subn(r'const LX=.*?;/\*LX\*/',lambda m:t,h,flags=re.S);assert n==1
open('page.html','w',encoding='utf8').write(h)
if '--no-audio' not in sys.argv:
    if not importlib.util.find_spec('kokoro_onnx'):subprocess.run([sys.executable,'-m','pip','install','-q','--break-system-packages','kokoro-onnx','pillow'],check=True)
    for f in('kokoro-v1.0.int8.onnx','voices-v1.0.bin'):
        if not os.path.exists(f):
            if os.path.islink(f):os.remove(f)
            print('下载',f);urllib.request.urlretrieve('https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'+f,f)
    subprocess.run(['node','jobs.js'],check=True)
    k=max(1,min(4,os.cpu_count() or 1));P=[subprocess.Popen([sys.executable,'gen.py',str(i),str(k)]) for i in range(k)]
    if any([p.wait() for p in P]):sys.exit('语音生成失败')
subprocess.run([sys.executable,'build.py'],check=True)
print('词',sum(len(x['w']) for x in B),'句',sum(len(x['s']) for x in B))

# 今日要闻播报：把 news.json 最新一期的 top 合成中文音频 site/b/<id>-<哈希>.mp3，并写回 audio、t（每条开始秒数）、min
# 用法：python3 brief.py [模型目录]。需要 pip install sherpa-onnx soundfile，和 ffmpeg；
# 模型：https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-multi-lang-v1_1.tar.bz2（解压后把目录路径传进来）
import sys,os,json,re,subprocess,hashlib,glob
import numpy as np,sherpa_onnx as so
os.chdir(os.path.dirname(os.path.abspath(__file__)))
D=sys.argv[1] if len(sys.argv)>1 else '/home/claude/zh/kokoro-multi-lang-v1_1';SID=int(os.environ.get('SID','3'))
p=lambda f:os.path.join(D,f)
T=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=p('model.onnx'),voices=p('voices.bin'),tokens=p('tokens.txt'),data_dir=p('espeak-ng-data'),dict_dir=p('dict'),lexicon=p('lexicon-us-en.txt')+','+p('lexicon-zh.txt')),num_threads=2),rule_fsts=','.join(map(p,['phone-zh.fst','date-zh.fst','number-zh.fst'])),max_num_sentences=1))
N=json.load(open('news.json'));E=N['editions'][0];top=E['top'];SR=T.sample_rate;gap=lambda s:np.zeros(int(SR*s),np.float32);W=[];n=0
def put(a):
    global n;W.append(a);n+=len(a)
def say(t,pause):
    for s in re.findall(r'[^。！？；]+[。！？；]?',t):
        a=np.array(T.generate(s,sid=SID,speed=1.0).samples,np.float32);nz=np.nonzero(np.abs(a)>.01)[0]
        if len(nz):put(a[max(0,nz[0]-600):nz[-1]+1500]);put(gap(.28))
    put(gap(pause))
put(gap(.15));say(top['date'].replace(' ','')+'，今日要闻。',.3);ts=[]
for i,(h,b) in enumerate(top['items']):
    ts.append(round(n/SR,1));say('第'+'一二三四五六七八'[i]+'条。'+h+'。',.15);say(b,.55)
say('以上就是今天的要闻。',.1)
x=np.concatenate(W);os.makedirs('../site/b',exist_ok=True)
f=f"b/{E['id']}-{hashlib.sha1(json.dumps([top['title'],top['items'],SID],ensure_ascii=False).encode()).hexdigest()[:8]}.mp3"
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','loudnorm=I=-16:TP=-1.5','-ar','24000','-b:a','48k','../site/'+f],input=x.tobytes(),check=True)
top.update(audio=f,t=ts,min=max(1,round(n/SR/60)));json.dump(N,open('news.json','w'),ensure_ascii=False,indent=1)
use={e['top'].get('audio') for e in N['editions'] if e.get('top')}
for g in glob.glob('../site/b/*.mp3'):
    if 'b/'+os.path.basename(g) not in use:os.remove(g)
print(f,round(n/SR),'秒',ts,os.path.getsize('../site/'+f))

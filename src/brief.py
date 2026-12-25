# 今日要闻播报：把 news.json 最新一期的 top 合成中文音频 site/b/<id>-<哈希>.mp3，并写回 audio、t（每条开始秒数）、min
# 用法：python3 brief.py <模型根目录> [声音]。声音：baker（默认女声）、matcha（女声）、k<编号>（Kokoro，如 k95 男声）
# 依赖：pip install sherpa-onnx soundfile，ffmpeg。模型缺了会自动下载：
#   baker  → tts-models/matcha-icefall-zh-baker.tar.bz2 和 vocoder-models/vocos-22khz-univ.onnx
#   matcha → tts-models/matcha-icefall-zh-en.tar.bz2 和 vocoder-models/vocos-16khz-univ.onnx
#   k<编号> → tts-models/kokoro-multi-lang-v1_1.tar.bz2
# 只念 open、每条的播报稿和 close，不念标题。baker 不会读英文，播报稿里不要写英文字母。
import sys,os,json,re,subprocess,hashlib,glob
import numpy as np,sherpa_onnx as so
DEF='baker' # 默认声音，要换就改这里
B=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else '/home/claude/zh');B=(os.path.dirname(B) if os.path.basename(B.rstrip('/')).startswith(('kokoro','matcha')) else B)+'/';V=sys.argv[2] if len(sys.argv)>2 else DEF
U='https://github.com/k2-fsa/sherpa-onnx/releases/download/'
def need(name,url):
    if not os.path.exists(B+name):
        print('下载',name,flush=True);os.makedirs(B,exist_ok=True)
        subprocess.run(f"set -o pipefail; cd '{B}' && curl -sfL {U}{url} "+('| tar xj' if url.endswith('bz2') else f'-o {name}'),shell=True,check=True,executable='/bin/bash')
if V[0]=='k':need('kokoro-multi-lang-v1_1','tts-models/kokoro-multi-lang-v1_1.tar.bz2')
elif V=='matcha':need('matcha-icefall-zh-en','tts-models/matcha-icefall-zh-en.tar.bz2');need('vocos-16khz-univ.onnx','vocoder-models/vocos-16khz-univ.onnx')
else:need('matcha-icefall-zh-baker','tts-models/matcha-icefall-zh-baker.tar.bz2');need('vocos-22khz-univ.onnx','vocoder-models/vocos-22khz-univ.onnx')
os.chdir(os.path.dirname(os.path.abspath(__file__)));OUT=os.environ.get('OUT')
M=so.OfflineTtsModelConfig;sid=0;speed=1.0;amp=1.0
if V[0]=='k':
    d=B+'kokoro-multi-lang-v1_1/';sid=int(V[1:]);speed=1.15;m=M(kokoro=so.OfflineTtsKokoroModelConfig(model=d+'model.onnx',voices=d+'voices.bin',tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data',dict_dir=d+'dict',lexicon=d+'lexicon-us-en.txt,'+d+'lexicon-zh.txt'),num_threads=2);F=['phone-zh.fst','date-zh.fst','number-zh.fst']
elif V=='matcha':
    d=B+'matcha-icefall-zh-en/';m=M(matcha=so.OfflineTtsMatchaModelConfig(acoustic_model=d+'model-steps-3.onnx',vocoder=B+'vocos-16khz-univ.onnx',lexicon=d+'lexicon.txt',tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data'),num_threads=2);F=['phone-zh.fst','date-zh.fst','number-zh.fst']
else:
    d=B+'matcha-icefall-zh-baker/';m=M(matcha=so.OfflineTtsMatchaModelConfig(acoustic_model=d+'model-steps-3.onnx',vocoder=B+'vocos-22khz-univ.onnx',lexicon=d+'lexicon.txt',tokens=d+'tokens.txt',dict_dir=d+'dict'),num_threads=2);F=['phone.fst','date.fst','number.fst']
T=so.OfflineTts(so.OfflineTtsConfig(model=m,rule_fsts=','.join(d+f for f in F),max_num_sentences=1))
N=json.load(open('news.json'));E=N['editions'][0];top=E['top'];
if V=='baker':
    bad=re.findall(r'[A-Za-z]+',''.join([top.get('open',''),top.get('close','')]+[b for h,b in top['items']]))
    if bad:sys.exit('这个声音不会读英文，请把播报稿里的这些词改成中文说法再运行：'+'、'.join(sorted(set(bad))))
SR=T.sample_rate;W=[];n=0
def put(a):
    global n;W.append(a);n+=len(a)
gap=lambda s:put(np.zeros(int(SR*s),np.float32))
def say(t,end):
    S=re.findall(r'[^。！？]+[。！？]',t)
    for i,s in enumerate(S):
        # 短句略慢、长句略快；问句后和短句后多留一点气口，避免每句节奏一样
        L=len(s);a=np.array(T.generate(s,sid=sid,speed=speed*(.95 if L<10 else 1.0 if L<28 else 1.05)).samples,np.float32)
        z=np.nonzero(np.abs(a)>.008*max(.3,np.abs(a).max()))[0];a=a[max(0,z[0]-int(.02*SR)):z[-1]+int(.09*SR)].copy();k=int(.05*SR);a[-k:]*=np.linspace(1,0,k)
        put(a);gap(end if i==len(S)-1 else .5 if s[-1]=='？' else .42 if L<10 else .3)
gap(.2);say(top.get('open') or top['date'].replace(' ','')+'，今日要闻。',.7);ts=[]
for h,b in top['items']:ts.append(round(n/SR,1));say(b,.95)
say(top.get('close') or '今天就到这儿。',.3)
x=np.concatenate(W);os.makedirs('../site/b',exist_ok=True)
f=f"b/{E['id']}-{hashlib.sha1(json.dumps([top.get('open'),top['items'],V],ensure_ascii=False).encode()).hexdigest()[:8]}.mp3"
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','highpass=f=70,loudnorm=I=-16:TP=-1.5','-ar','24000','-b:a','64k',OUT or '../site/'+f],input=x.tobytes(),check=True)
print(V,f,round(n/SR),'秒',ts)
if not OUT:
    top.update(audio=f,t=ts,min=max(1,round(n/SR/60)));json.dump(N,open('news.json','w'),ensure_ascii=False,indent=1)
    use={e['top'].get('audio') for e in N['editions'] if e.get('top')}
    for g in glob.glob('../site/b/*.mp3'):
        if 'b/'+os.path.basename(g) not in use:os.remove(g)

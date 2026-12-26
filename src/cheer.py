# 撒花音效：礼炮 + 小号和弦 + 人声。用法 python3 cheer.py <模型目录>，生成 site/cheer/sky1.mp3、sunny1.mp3
import sys,os,subprocess,numpy as np,sherpa_onnx as so
os.chdir(os.path.dirname(os.path.abspath(__file__)));d=(sys.argv[1] if len(sys.argv)>1 else '/home/claude/zh')+'/kokoro-multi-lang-v1_1/';SR=24000;R=np.random.default_rng(7)
K=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=d+'model.onnx',voices=d+'voices.bin',tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data',dict_dir=d+'dict',lexicon=d+'lexicon-us-en.txt,'+d+'lexicon-zh.txt'),num_threads=2)))
def tts(t,sid,sp):
    a=np.array(K.generate(t,sid=sid,speed=sp).samples,np.float32);z=np.nonzero(np.abs(a)>.02*np.abs(a).max())[0];a=a[z[0]:z[-1]+1500];return a/np.abs(a).max()
def pop(n=.5):
    t=np.arange(int(SR*n))/SR;w=R.normal(0,1,len(t));lp=np.convolve(w,np.ones(9)/9,'same');return (np.sin(2*np.pi*(70*t+60*(1-np.exp(-t*30))/30*3))*np.exp(-t*16)*1.1+lp*np.exp(-t*24)*1.3+w*np.exp(-t*90)*.5)
def brass(f,n):
    t=np.arange(int(SR*n))/SR;e=np.minimum(1,t/.025)*np.minimum(1,(n-t)/.12)*(.75+.25*np.exp(-t*6));v=1+.004*np.sin(2*np.pi*5.5*t)*np.minimum(1,t*3);p=2*np.pi*f*np.cumsum(v)/SR
    return sum(np.sin(k*p)/k**(1.1+.5*np.exp(-t*5)) for k in range(1,9))*e
def add(o,x,at,g):
    i=int(at*SR);j=min(len(o),i+len(x));o[i:j]+=x[:j-i]*g
def make(name,sid,sp,out):
    v=np.concatenate([tts(name+'！',sid,1.0),np.zeros(int(.1*SR),np.float32),tts('你真他妈棒！',sid,sp)]);T=max(2.2,.42+len(v)/SR+.35);o=np.zeros(int(T*SR))
    add(o,pop(),0,.55);add(o,pop(),.13,.4);add(o,pop(),.42,.22)
    for f,at,n in[(523.3,.05,.13),(659.3,.18,.13),(784,.31,.13)]:add(o,brass(f,n),at,.12)
    for f in(523.3,659.3,784,1046.5):add(o,brass(f,1.0),.44,.045)
    for i in range(26):
        t=np.arange(int(SR*.25))/SR;add(o,np.sin(2*np.pi*R.choice([2093,2637,3136,3951,4186])*t)*np.exp(-t*22),.15+R.random()*1.3,.022)
    add(o,v,.42,.85);o=np.tanh(o*1.1);o/=np.abs(o).max()*1.05;os.makedirs('../site/cheer',exist_ok=True)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','64k',out],input=o.astype(np.float32).tobytes(),check=True);return T
if __name__=='__main__':
    s=int(os.environ.get('SID','72'));sp=float(os.environ.get('SP','1.0'));o=os.environ.get('OUT','../site/cheer/')
    for n,f in(('Sky','sky1'),('Sunny','sunny1')):print(f,round(make(n,s,sp,o+f+'.mp3'),2))

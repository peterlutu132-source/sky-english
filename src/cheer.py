# 撒花音效：礼炮 + 小号和弦 + 人声。用法 python3 cheer.py <模型目录>，生成 site/cheer/sky3.mp3、sunny3.mp3
import sys,os,subprocess,numpy as np,sherpa_onnx as so,pyworld as pw
os.chdir(os.path.dirname(os.path.abspath(__file__)));d=(sys.argv[1] if len(sys.argv)>1 else '/home/claude/zh')+'/kokoro-multi-lang-v1_1/';SR=24000;R=np.random.default_rng(7);CREW=(58,62,68,80,20,35,90)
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
def shout(a,up=1.4,wide=1.7,hold=1.0,tail=.38,rate=1.0,form=1.06,hit=False):
    """把平读改成喊：音高抬高并拉开起伏，句尾拖长上扬，声音压得更亮更紧"""
    x=a.astype(np.float64);f,t=pw.harvest(x,SR,f0_floor=70,f0_ceil=600,frame_period=5);sp=pw.cheaptrick(x,f,t,SR);ap=pw.d4c(x,f,t,SR);n=len(f)
    m=np.exp(np.log(f[f>0]).mean());k=int(n*(1-tail));src=np.concatenate([np.arange(0,k,rate),np.linspace(k,n-1,int((n-k)*hold))]);q=np.clip(src.round().astype(int),0,n-1);f,sp,ap=f[q],sp[q],ap[q]
    g=np.where(f>0,m*up*(np.maximum(f,1)/m)**wide,0);p=np.linspace(0,1,len(g));g*=(1+.12*np.clip(p/.75,0,1)-.22*np.clip((p-.78)/.22,0,1)) if hit else 1+.10*np.clip((p-.45)/.35,0,1)-.10*np.clip((p-.88)/.12,0,1);w=np.arange(len(g))*.005;g*=1+(0 if hit else .012)*np.sin(2*np.pi*6.2*w)*np.clip((p-.6)*4,0,1);g=np.minimum(g,620)
    b=np.arange(sp.shape[1]);sp=np.stack([np.interp(b/form,b,r) for r in sp]);h=b*SR/2/(sp.shape[1]-1);sp=sp*(1+2.6*np.exp(-((h-2700)/1300)**2)+.5*(h>800))**2
    y=pw.synthesize(np.ascontiguousarray(g),np.ascontiguousarray(sp),np.ascontiguousarray(ap*.9),SR,5);y/=np.abs(y).max();e=np.sqrt(np.convolve(y*y,np.ones(960)/960,'same'))+.05;y=y/e**.55;y=np.tanh((3.2 if hit else 2.2)*y/np.abs(y).max());return (y/np.abs(y).max()).astype(np.float32)
def noise(n,lo,hi):
    F=np.fft.rfft(R.normal(0,1,n));h=np.fft.rfftfreq(n,1/SR);y=np.fft.irfft(F*((h>lo)&(h<hi))/np.maximum(h,200)**.4,n);return y/np.abs(y).max()
def crowd(T):
    """全场欢呼加掌声"""
    n=int(T*SR);t=np.arange(n)/SR;o=noise(n,350,2600)*.5*(1+.35*np.sin(2*np.pi*3.1*t+1)*np.sin(2*np.pi*1.7*t));c=np.zeros(n)
    for _ in range(int(T*150)):
        k=np.arange(int(SR*.03))/SR;add(c,R.normal(0,1,len(k))*np.exp(-k*170),R.random()*(T-.05),R.random()*.35)
    return o+c*.55
def room(x,g=.22,T=1.0):
    n=int(T*SR);t=np.arange(n)/SR;h=R.normal(0,1,n)*np.exp(-t*5.5);h[:int(.018*SR)]=0;L=len(x)+n;w=np.fft.irfft(np.fft.rfft(x,L)*np.fft.rfft(h,L),L);w/=np.abs(w).max();x=np.concatenate([x,np.zeros(n)]);return x+w*g*np.abs(x).max()
def make(name,sid,sp,out):
    """领喊一嗓子名字，紧接着全场把“你真他妈棒”一口气砸出来：快、连、重，尾音不拖"""
    FAST=float(os.environ.get('FAST','1.35'));HOLD=.72;say=lambda q:tts('你真他妈棒！',q,FAST)
    A=shout(tts(name+'！',sid,1.05),1.45,1.5,1.1,.5);B0=say(sid);B=shout(B0,1.42,1.5,HOLD,.32,hit=True);D=shout(B0,.8,1.3,HOLD,.32,form=.94,hit=True);t1=.45;t2=t1+len(A)/SR+.03;end=t2+len(B)/SR;T=end+1.1;v=np.zeros(int(T*SR));mob=np.zeros(int(T*SR))
    add(v,A,t1,1.2);add(v,B,t2,1.15);add(v,D,t2,.45)
    for q,u in zip(CREW,(1.25,1.3,1.42,1.2,1.5,1.35,1.28)):
        c=shout(say(q),u,1.3,HOLD,.32,hit=True);c=np.interp(np.linspace(0,len(c)-1,len(B)),np.arange(len(c)),c);add(mob,c,t2+R.random()*.02,.11)
    o=np.zeros(int(T*SR));add(o,pop(),0,.6);add(o,pop(),.13,.45);add(o,pop(),end-.30,.6);add(o,pop(),end+.05,.5);add(o,pop(),end+.2,.35)
    for f,at,n in[(523.3,.03,.12),(659.3,.15,.12),(784,.27,.13)]:add(o,brass(f,n),at,.13)
    for f in(523.3,659.3,784,1046.5):add(o,brass(f,.3),t1-.12,.03)
    for f in(698.5,880,1046.5):add(o,brass(f,.3),t2,.04)
    for f in(523.3,784,1046.5,1318.5):add(o,brass(f,1.15),end-.12,.06)
    c=crowd(T);p=np.arange(len(c))/SR;c*=np.interp(p,[0,t1,t2,end-.2,end+.1,T-.6,T],[.03,.04,.06,.08,.34,.26,0]);o+=c
    for i in range(34):
        t=np.arange(int(SR*.25))/SR;add(o,np.sin(2*np.pi*R.choice([2093,2637,3136,3951,4186])*t)*np.exp(-t*22),.1+R.random()*(T-.6),.018)
    w=room(v,.13,.7)[:len(o)]*.85+room(mob,.3,.8)[:len(o)];o=np.tanh((o*.8+w)*1.35);o*=np.clip((T-np.arange(len(o))/SR)/.35,0,1);o/=np.abs(o).max()*1.03;os.makedirs('../site/cheer',exist_ok=True)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','80k',out],input=o.astype(np.float32).tobytes(),check=True);return T
if __name__=='__main__':
    s=int(os.environ.get('SID','90'));sp=float(os.environ.get('SP','1.0'));o=os.environ.get('OUT','../site/cheer/')
    for n,f in(('Sky','sky3'),('Sunny','sunny3')):print(f,round(make(n,s,sp,o+f+'.mp3'),2))

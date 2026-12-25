import json,re,sys,os,subprocess,hashlib
# 用法：在 src/ 下先跑 node jobs.js，再 python3 gen.py 0 1。需要 kokoro-onnx 及其模型文件。只生成缺少的语音。
from kokoro_onnx import Kokoro
import onnxruntime as ort, numpy as np
w,n=int(sys.argv[1]),int(sys.argv[2])
o=ort.SessionOptions();o.intra_op_num_threads=1
k=Kokoro.from_session(ort.InferenceSession('kokoro-v1.0.int8.onnx',o,providers=['CPUExecutionProvider']),'voices-v1.0.bin')
J=json.load(open('jobs.json'))+json.load(open('jobs-friend.json'))
FIX={'SUBE':'Soobay','Ejari':'Eejaree','Nol':'Knoll','Shukran':'Shookrahn','As-salamu alaykum':'Assalaamu alaikum','cheques':'checks','cheque':'check'}
os.makedirs('../site/a',exist_ok=True)
for i,(t,v,es) in enumerate(J):
    f='../site/a/'+hashlib.sha1((v+t).encode()).hexdigest()[:10]+'.mp3'
    if i%n!=w or os.path.exists(f):continue
    s=t
    if not es:
        for a,b in FIX.items():s=re.sub(r'\b'+a+r'\b',b,s)
    x,sr=k.create(s if re.search(r'[.?!]$',s) else s+'.',voice=v,speed=.95,lang='es-419' if es else 'en-us')
    x=np.concatenate([np.zeros(int(sr*.08),np.float32),x,np.zeros(int(sr*.12),np.float32)])
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af','loudnorm=I=-17:TP=-2','-ar','24000','-b:a','32k',f],input=x.astype(np.float32).tobytes(),check=True)

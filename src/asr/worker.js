/* 跟读评分：全部在手机本机运行，录音不上传。
   模型 NVIDIA NeMo Conformer-CTC small（英语，CC BY 4.0，经 sherpa-onnx 导出并裁剪），推理用 onnxruntime-web。
   做法：把目标句的所有切词方式排成网格，与录音强制对齐，再看每个词在对应时刻的把握有多大。 */
import * as ort from "./ort.js";
ort.env.wasm.numThreads=1;
let S,TK,ID,boot;const BL=1024;
async function grab(u,on){let C;try{C=await caches.open("asr-1");const h=await C.match(u);if(h)return new Uint8Array(await h.arrayBuffer())}catch(e){}const r=await fetch(u);if(!r.ok)throw Error("net");const n=+r.headers.get("content-length")||22e6;const R=r.body.getReader(),A=[];let k=0;for(;;){const{done,value}=await R.read();if(done)break;A.push(value);k+=value.length;on(Math.min(99,Math.round(k/n*100)))}const o=new Uint8Array(k);let p=0;for(const a of A){o.set(a,p);p+=a.length}try{await C?.put(u,new Response(o))}catch(e){}return o}
function init(){return boot||(boot=(async()=>{let q=-1,pa=0,pb=0;const up=()=>{const p=Math.round(pa*.6+pb*.4);if(p!==q){q=p;postMessage({p})}};const[b,wb,t]=await Promise.all([grab(new URL("./en1.onnx",import.meta.url).href,p=>{pa=p;up()}),grab(new URL("./ort1.wasm",import.meta.url).href,p=>{pb=p;up()}),fetch(new URL("./tokens.json",import.meta.url)).then(r=>r.json())]);ort.env.wasm.wasmBinary=wb.buffer;ID=t;TK=new Map(t.map((x,i)=>[x,i]));S=await ort.InferenceSession.create(b,{executionProviders:["wasm"]});await post(new Float32Array(8000))})().catch(e=>{boot=null;throw e}))}
/* 80 维对数梅尔特征，与 kaldi 的默认做法一致 */
const N=512,WL=400,HP=160,WIN=Float64Array.from({length:WL},(_,i)=>Math.pow(.5-.5*Math.cos(2*Math.PI*i/(WL-1)),.85)),mel=f=>1127*Math.log(1+f/700),BK=(()=>{const lo=mel(20),hi=mel(8000),d=(hi-lo)/81,B=[];for(let b=0;b<80;b++){const l=lo+b*d,c=l+d,r=c+d,w=[];for(let k=0;k<256;k++){const m=mel(k*16000/N);if(m>l&&m<r)w.push([k,m<=c?(m-l)/(c-l):(r-m)/(r-c)])}B.push(w)}return B})();
const REV=new Uint16Array(N);for(let i=0;i<N;i++){let r=0;for(let b=0;b<9;b++)if(i>>b&1)r|=1<<(8-b);REV[i]=r}const CO=Float64Array.from({length:N/2},(_,i)=>Math.cos(2*Math.PI*i/N)),SI=Float64Array.from({length:N/2},(_,i)=>-Math.sin(2*Math.PI*i/N));
function feat(x){const T=Math.floor((x.length+HP/2)/HP),F=new Float32Array(80*T),re=new Float64Array(N),im=new Float64Array(N),f=new Float64Array(WL),L=x.length;
  for(let t=0;t<T;t++){const s=t*HP+HP/2-WL/2;let m=0;for(let i=0;i<WL;i++){let j=s+i;while(j<0||j>=L)j=j<0?-j-1:2*L-1-j;f[i]=x[j]*32768;m+=f[i]}m/=WL;for(let i=0;i<WL;i++)f[i]-=m;for(let i=WL-1;i>0;i--)f[i]-=.97*f[i-1];f[0]-=.97*f[0];re.fill(0);im.fill(0);for(let i=0;i<WL;i++)re[REV[i]]=f[i]*WIN[i];
    for(let z=2;z<=N;z<<=1){const h=z>>1,q=N/z;for(let a=0;a<N;a+=z)for(let k=0;k<h;k++){const c=CO[k*q],e=SI[k*q],u=a+k,v=u+h,tr=re[v]*c-im[v]*e,ti=re[v]*e+im[v]*c;re[v]=re[u]-tr;im[v]=im[u]-ti;re[u]+=tr;im[u]+=ti}}
    for(let b=0;b<80;b++){let e=0;for(const[k,w]of BK[b])e+=w*(re[k]*re[k]+im[k]*im[k]);F[b*T+t]=Math.log(Math.max(e,1.1920929e-7))}}
  for(let b=0;b<80;b++){let m=0,v=0;for(let t=0;t<T;t++)m+=F[b*T+t];m/=T;for(let t=0;t<T;t++)v+=(F[b*T+t]-m)**2;v=Math.sqrt(v/T)+1e-5;for(let t=0;t<T;t++)F[b*T+t]=(F[b*T+t]-m)/v}
  return[F,T]}
async function post(x){const[F,T]=feat(x),o=await S.run({audio_signal:new ort.Tensor("float32",F,[1,80,T]),length:new ort.Tensor("int64",BigInt64Array.from([BigInt(T)]),[1])}),r=o.logprobs;return{d:r.data,T:r.dims[1],V:r.dims[2]}}
function greedy(P){let o="",l=-1;for(let t=0;t<P.T;t++){let b=0,v=-1e9;for(let k=0;k<P.V;k++){const a=P.d[t*P.V+k];if(a>v){v=a;b=k}}if(b!==BL&&b!==l)o+=ID[b];l=b}return o.replace(/▁/g," ").trim()}
function align(P,W){let s="";const own=[];W.forEach((w,i)=>{for(const c of"▁"+w){s+=c;own.push(i)}});const n=s.length,A=[],st=Array.from({length:n+1},()=>[]),en=Array.from({length:n+1},()=>[]);
  for(let i=0;i<n;i++)for(let j=i+1;j<=Math.min(n,i+9);j++){if(s.slice(i+1,j).includes("▁"))break;const t=TK.get(s.slice(i,j));if(t!=null){st[i].push(A.length);en[j].push(A.length);A.push([i,j,t])}}
  const NI=-1e9,{T,V,d}=P,m=A.length;let b=new Float64Array(n+1).fill(NI),a=new Float64Array(m).fill(NI);const bb=[],ba=[];
  for(let f=0;f<T;f++){const p=k=>d[f*V+k],nb=new Float64Array(n+1).fill(NI),na=new Float64Array(m).fill(NI),pb=new Int32Array(n+1).fill(-1),pa=new Int32Array(m).fill(-1);
    if(!f){nb[0]=p(BL);for(const k of st[0])na[k]=p(A[k][2])}
    else{for(let q=0;q<=n;q++){let v=b[q],w=-1;for(const k of en[q])if(a[k]>v){v=a[k];w=k}nb[q]=v+p(BL);pb[q]=w}
      for(let k=0;k<m;k++){const[i,,t]=A[k];let v=a[k],w=k;if(b[i]>v){v=b[i];w=-1}for(const z of en[i])if(A[z][2]!==t&&a[z]>v){v=a[z];w=z}na[k]=v+p(t);pa[k]=w}}
    b=nb;a=na;bb.push(pb);ba.push(pa)}
  let best=b[n],c=-1,q=n;for(const k of en[n])if(a[k]>best){best=a[k];c=k}
  const pk=new Map();for(let f=T-1;f>=0;f--){if(c<0){c=bb[f][q]}else{const v=d[f*V+A[c][2]],o=pk.get(c);if(!o||v>o[0])pk.set(c,[v,f]);const w=ba[f][c];if(w<0){q=A[c][0];c=-1}else c=w}}
  const R=W.map(()=>[0,0]);for(const[k,[v,f]]of pk){const[i,j,t]=A[k];let x=-1e9;for(let g=Math.max(0,f-1);g<Math.min(T,f+2);g++)for(let z=0;z<BL;z++)if(z!==t&&d[g*V+z]>x)x=d[g*V+z];const r=R[own[i]];r[0]+=conf(v-x)*(j-i);r[1]+=j-i}
  return R.map(([v,w])=>w?v/w:0)}
const XP=[-9,-6,-3,-1,0,1.5,4],FP=[0,.1,.32,.5,.62,.86,1];function conf(m){if(m<=-9)return 0;if(m>=4)return 1;let i=1;while(m>XP[i])i++;return FP[i-1]+(FP[i]-FP[i-1])*(m-XP[i-1])/(XP[i]-XP[i-1])}
onmessage=async e=>{const{id,x,W,alt}=e.data;try{await init();if(!x){postMessage({id,ok:1});return}const P=await post(x),w=W?.length?align(P,W):null,z=alt?align(P,alt):null,L=alt?alt.join("").length:1;postMessage({id,heard:greedy(P),w,a:z?z.reduce((s,v,i)=>s+v*alt[i].length,0)/L:0})}catch(er){postMessage({id,err:String(er?.message||er)})}};

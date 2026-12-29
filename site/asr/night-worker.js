/* 睡眠监测的声音识别：全部在手机本机运行，录音不上传。
   模型 CED-tiny（小米语音团队，Apache 2.0，AudioSet 527 类，经 sherpa-onnx 导出为 int8），推理用 onnxruntime-web。
   每次吃进 10 秒 16k 声音，给出打鼾、咳嗽、说话等的把握，以及每 0.1 秒的响度。 */
import * as ort from "./ort.js";
ort.env.wasm.numThreads=1;let S,boot;
async function grab(u){let C;try{C=await caches.open("asr-1");const h=await C.match(u);if(h)return new Uint8Array(await h.arrayBuffer())}catch(e){}const r=await fetch(u);if(!r.ok)throw Error("net");const b=new Uint8Array(await r.arrayBuffer());try{await C?.put(u,new Response(b))}catch(e){}return b}
const init=()=>boot||(boot=(async()=>{const[b,w]=await Promise.all([grab(new URL("./night.onnx",import.meta.url).href),grab(new URL("./ort1.wasm",import.meta.url).href)]);ort.env.wasm.wasmBinary=w;S=await ort.InferenceSession.create(b,{executionProviders:["wasm"]})})().catch(e=>{boot=null;throw e}));
/* 64 维梅尔分贝特征：32 毫秒窗、10 毫秒步长，与 kaldi 的做法一致 */
const N=512,HP=160,M=64,mel=f=>1127*Math.log(1+f/700),WIN=Float64Array.from({length:N},(_,i)=>.5-.5*Math.cos(2*Math.PI*i/(N-1))),BK=(()=>{const hi=mel(8000),d=hi/(M+1),B=[];for(let b=0;b<M;b++){const l=b*d,c=l+d,r=c+d,w=[];for(let k=0;k<256;k++){const m=mel(k*16000/N);if(m>l&&m<r)w.push([k,m<=c?(m-l)/(c-l):(r-m)/(r-c)])}B.push(w)}return B})();
const REV=new Uint16Array(N);for(let i=0;i<N;i++){let r=0;for(let b=0;b<9;b++)if(i>>b&1)r|=1<<(8-b);REV[i]=r}const CO=Float64Array.from({length:N/2},(_,i)=>Math.cos(2*Math.PI*i/N)),SI=Float64Array.from({length:N/2},(_,i)=>-Math.sin(2*Math.PI*i/N));
function feat(x){const L=x.length,T=Math.floor((L+HP/2)/HP),F=new Float32Array(M*T),re=new Float64Array(N),im=new Float64Array(N);let mx=-1e9;
  for(let t=0;t<T;t++){const s=t*HP+HP/2-N/2;im.fill(0);for(let i=0;i<N;i++){let j=s+i;while(j<0||j>=L)j=j<0?-j-1:2*L-1-j;re[REV[i]]=x[j]*WIN[i]}
    for(let z=2;z<=N;z<<=1){const h=z>>1,q=N/z;for(let a=0;a<N;a+=z)for(let k=0;k<h;k++){const c=CO[k*q],e=SI[k*q],u=a+k,v=u+h,tr=re[v]*c-im[v]*e,ti=re[v]*e+im[v]*c;re[v]=re[u]-tr;im[v]=im[u]-ti;re[u]+=tr;im[u]+=ti}}
    for(let b=0;b<M;b++){let e=0;for(const[k,w]of BK[b])e+=w*(re[k]*re[k]+im[k]*im[k]);e=10*Math.log10(Math.max(e,1e-10));if(e>mx)mx=e;F[b*T+t]=e}}
  mx-=120;for(let i=0;i<F.length;i++)if(F[i]<mx)F[i]=mx;return[F,T]}
/* 响度：先滤掉 80 赫兹以下的低频嗡嗡声，再按 0.1 秒算分贝 */
function env(x){const o=new Float32Array(Math.floor(x.length/1600));let py=0,px=0;for(let i=0;i<o.length;i++){let q=0;for(let k=i*1600;k<(i+1)*1600;k++){const y=.969*(py+x[k]-px);px=x[k];py=y;q+=y*y}o[i]=10*Math.log10(q/1600+1e-12)}return o}
onmessage=async e=>{const{id,x,quiet}=e.data;try{await init();if(!x){postMessage({id,ok:1});return}const E=env(x);let p=null,ms=0;if(!quiet){let q=0;for(const v of x)q+=v*v;const g=Math.min(60,.03/(Math.sqrt(q/x.length)+1e-7)),y=g>1?x.map(v=>v*g):x,t=performance.now(),[F,T]=feat(y),o=await S.run({feats:new ort.Tensor("float32",F,[1,M,T])}),d=o.prob.data;ms=performance.now()-t;const m=(...I)=>Math.max(...I.map(i=>d[i]));p={sn:d[43],br:m(41,42),co:m(47,48),sp:m(0,1,2,3,4,5),ga:m(44,46),mu:d[137]}}postMessage({id,E,p,ms})}catch(er){postMessage({id,err:String(er?.message||er)})}};

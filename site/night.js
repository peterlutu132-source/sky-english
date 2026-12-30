/* 睡眠监测：手机放床头，整夜用麦克风听。录音只在手机里分析，不上传。
   纯计算部分（NightCalc）可以在 node 里单独测试 */
const NightCalc={
/* 每 10 秒一格 → 每分钟一条 [平均响度, 打鼾格数0-6, 动静格数0-6, 咳嗽, 说话, 碰手机, 鼾声次数, 最响鼾声, 安静时响度] */
 step(z,E,p,mo){/* z: 运行状态 */const s=[...E].sort((a,b)=>a-b),lo=s[Math.floor(s.length*.2)],hi=s[Math.floor(s.length*.97)];z.fl=z.fl==null?lo:lo<z.fl?z.fl+(lo-z.fl)*.3:z.fl+(lo-z.fl)*.03;const up=hi-z.fl,sp=!!p&&(p.sp>=.35||p.mu>=.3),sn=!!p&&p.sn>=(sp?.12:.2)&&up>4,co=!!p&&!sn&&p.co>=.3,mv=!sn&&(mo||!sp&&(up>14||(up>9&&hi-lo>8)));
  /* 鼾声中断：前后都在打鼾，中间 10 到 60 秒没有明显呼吸声，又突然响起来 */
  let pa=0;for(let i=0;i<E.length;i++){const t=z.t+i*.1;if(E[i]>z.fl+7){if(z.lb!=null&&t-z.lb>=10&&t-z.lb<=60&&z.t-z.ls<=60&&(sn||p?.ga>.2))pa++;z.lb=t}}/* 数鼾声：响度从谷到峰算一次，两次至少隔 1.6 秒 */
  let ct=0;if(sn&&hi-lo>4){const G=E.map((_,i)=>(E[Math.max(0,i-1)]+E[i]+E[Math.min(E.length-1,i+1)])/3),a=lo+(hi-lo)*.5,b=lo+(hi-lo)*.28;let up1=z.up1||false;for(let i=0;i<G.length;i++){const t=z.t+i*.1;if(!up1&&G[i]>a){up1=true;if(z.lc==null||t-z.lc>=1.6){ct++;z.lc=t}}else if(up1&&G[i]<b)up1=false}z.up1=up1}else z.up1=false;
  if(sn)z.ls=z.t;z.t+=E.length*.1;return{sn,sp,co,mv,pa,hi,lo,ct}},
/* 由每分钟记录推算入睡、醒来、中途醒、安稳时间 */
 /* 旁边放着视频的分钟（说话声、音乐 2 格以上，前后各放宽 2 分钟）：声音不能说明醒着，只看碰没碰手机 */
 sum(m,t0){const n=m.length,v0=m.map(x=>x[4]>=2),bg=v0.map((_,i)=>v0.slice(Math.max(0,i-2),i+3).some(Boolean)),mv=i=>(bg[i]?0:m[i][2])+(m[i][5]?3:0);let on=-1,vd=0;for(let i=0;i<n;i++){let q=bg[i]?9:0,c=0;for(let k=i;k<Math.min(n,i+15);k++){q+=mv(k);c++}if(c>=10&&q<=3&&mv(i)<=1){on=i;break}if(i+3<=n&&m[i][1]>=2&&m[i+1]?.[1]>=2&&m[i+2]?.[1]>=2){on=i;break}}
  /* 视频放了整夜、又没打鼾：入睡点判断不了，按最后一次碰手机后 15 分钟估 */
  if(on<0&&bg.filter(Boolean).length>n*.4){let t=0;for(let i=0;i<Math.min(n,120);i++)if(m[i][5]||mv(i)>=3)t=i;on=Math.min(n-1,t+15);vd=2}else if(on>0&&bg.slice(0,on).filter(Boolean).length>=5)vd=1;
  if(on<0)return{on:null,n};let wk=n;for(let i=n-1;i>on;i--){let q=0;for(let k=Math.max(on,i-9);k<=i;k++)q+=mv(k);if(q<=5&&mv(i)<=1){wk=i+1;break}}
  let aw=0,am=0,la=-9;for(let i=on+1;i<wk-1;i++)if(mv(i)>=3&&(mv(i+1)>=3||mv(i-1)>=3)){am++;if(i-la>5)aw++;la=i}
  let calm=0,run=0;for(let i=on;i<=wk;i++){if(i<wk&&mv(i)<=1)run++;else{if(run>=20)calm+=run;run=0}}
  /* 分期：成年人约 90 分钟一个周期，深睡集中在前半夜。每个周期里，入睡或动过之后静下来一段时间才算进入深睡；一有动静就回到浅睡 */
  const st=m.map((_,i)=>i<on||i>=wk?"w":"l");for(let i=on;i<wk;i++)if(mv(i)>=3&&(mv(i+1<n?i+1:i)>=3||mv(i-1<0?0:i-1)>=3))st[i]="w";
  const CAP=[38,30,18,10,6,4],LEAD=[8,10,14,18,22,25];for(let c=0;on+c*90<wk;c++){const a=on+c*90,z=Math.min(wk,a+90),K=Math.min(c,5);let got=0,still=0;for(let i=a;i<z&&got<CAP[K];i++){if(mv(i)>=2||st[i]==="w"){still=0;continue}if(mv(i)===1){still=Math.max(0,Math.min(still,LEAD[K])-5);continue}if(++still>LEAD[K]&&mv(i+1<n?i+1:i)===0&&mv(i+2<n?i+2:i)===0){st[i]="d";got++}}}
  for(let i=on;i<wk;){if(st[i]!=="d"){i++;continue}let j=i;while(j<wk&&st[j]==="d")j++;if(j-i<5)for(let k=i;k<j;k++)st[k]="l";i=j}
  /* 做梦：声音分不出来，按规律推算。每个周期的末尾，越到后半夜越长 */
  const RM=[10,18,24,30,32,32];for(let c=0;on+c*90<wk;c++){const a=on+c*90,z=Math.min(wk,a+90);if(z-a<45)continue;let k=RM[Math.min(c,5)];for(let i=z-4;i>=a+30&&k>0;i--,k--){if(st[i]==="d")break;if(st[i]==="l")st[i]="r"}}
  const rm=st.filter(x=>x==="r").length,dp=st.filter(x=>x==="d").length,lt=st.filter(x=>x==="l").length;
  /* 分贝：手机麦克风没有校准，把当晚最安静的 5% 当作卧室常见的 34 分贝来换算 */
  const Q=m.map(x=>x[8]??x[0]).filter(x=>x>-89).sort((a,b)=>a-b),off=Math.max(80,Math.min(122,34-(Q[Math.floor(Q.length*.05)]??-64)));let ct=m.some(x=>x.length>6)?0:-1,mx=0,sv=0,sk=0,ep=0,le=-9;for(let i=on;i<wk;i++){const x=m[i];if(ct>=0)ct+=x[6]||0;if(x[1]>=1){const v=(x[7]||x[0])+off;mx=Math.max(mx,v);if(x[1]>=2){sv+=x[0]+off;sk++}if(i-le>4)ep++;le=i}}
  let sn=0,co=0;for(let i=on;i<wk;i++){sn+=m[i][1];co+=m[i][3]}const sl=Math.max(1,wk-on-am),snM=Math.round(sn/6),r=sn/6/sl;
  const sc=Math.round(Math.min(50,50*sl/420)+Math.max(0,25-5*aw)+25*(1-Math.min(1,r/.5)));return{st:st.join(""),dp,lt,rm,ct,mx:Math.round(mx),av:sk?Math.round(sv/sk):0,off:Math.round(off),ep,on,wk,n,vd,vm:bg.filter(Boolean).length,sl,aw,am,calm,snM,r,co,sc,tOn:t0+on*6e4,tWk:t0+wk*6e4}}};
if(typeof module!=="undefined")module.exports=NightCalc;else{
const ROOT=new URL(".",document.currentScript.src).href,KEY="en.nt";let R=null;
const db=()=>new Promise((ok,no)=>{const q=indexedDB.open("sky-night",1);q.onupgradeneeded=()=>q.result.createObjectStore("n");q.onsuccess=()=>ok(q.result);q.onerror=()=>no(q.error)}),tx=async(m,f)=>{const d=await db();return new Promise((ok,no)=>{const t=d.transaction("n",m),r=f(t.objectStore("n"));t.oncomplete=()=>{ok(r?.result);d.close()};t.onerror=()=>no(t.error)})};
const pcm=x=>{const o=new Int16Array(x.length);let p=0;for(const v of x)p=Math.max(p,Math.abs(v));const g=Math.min(30,.8/(p+1e-6));for(let i=0;i<x.length;i++)o[i]=x[i]*g*32767;return o},wav=a=>{const b=new DataView(new ArrayBuffer(44+a.length*2)),w=(o,s)=>[...s].forEach((c,i)=>b.setUint8(o+i,c.charCodeAt(0)));w(0,"RIFF");b.setUint32(4,36+a.length*2,true);w(8,"WAVEfmt ");b.setUint32(16,16,true);b.setUint16(20,1,true);b.setUint16(22,1,true);b.setUint32(24,16000,true);b.setUint32(28,32000,true);b.setUint16(32,2,true);b.setUint16(34,16,true);w(36,"data");b.setUint32(40,a.length*2,true);a.forEach((v,i)=>b.setInt16(44+i*2,v,true));return URL.createObjectURL(new Blob([b.buffer],{type:"audio/wav"}))};
/* 边录边降到 16k：滤波后按比例取样 */
const mkDown=sr=>{const L=48,h=new Float32Array(L),fc=Math.min(.5,7200/sr);let g=0;for(let i=0;i<L;i++){const t=i-(L-1)/2,w=.54-.46*Math.cos(2*Math.PI*i/(L-1));h[i]=(t===0?2*fc:Math.sin(2*Math.PI*fc*t)/(Math.PI*t))*w;g+=h[i]}for(let i=0;i<L;i++)h[i]/=g;let tail=new Float32Array(L),pos=0;const st=sr/16000;return c=>{if(sr===16000)return new Float32Array(c);const x=new Float32Array(L+c.length);x.set(tail);x.set(c,L);const o=[];while(pos<c.length){const b=Math.floor(pos);let s=0;for(let k=0;k<L;k++)s+=h[k]*x[b+1+k];o.push(s);pos+=st}pos-=c.length;tail=x.slice(x.length-L);return Float32Array.from(o)}};
self.Night={on:!!(self.isSecureContext&&navigator.mediaDevices?.getUserMedia&&self.Worker&&self.WebAssembly&&self.indexedDB&&(self.AudioContext||self.webkitAudioContext)),get run(){return R},wav,
 get:d=>tx("readonly",s=>s.get(d)).catch(()=>null),
 left(){try{return JSON.parse(localStorage.getItem(KEY))}catch(e){return null}},clear(){localStorage.removeItem(KEY)},
 async start(say,tick){if(R)return;say("正在准备，第一次要下载约 20 MB…");
  const mot=self.DeviceMotionEvent?.requestPermission?DeviceMotionEvent.requestPermission().catch(()=>""):Promise.resolve("granted"),X=new(self.AudioContext||webkitAudioContext)();X.resume?.();
  let st;try{st=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:false,noiseSuppression:false,autoGainControl:false}})}catch(e){X.close().catch(()=>{});throw Error("没有麦克风权限。到手机“设置”里允许使用麦克风，再回来试")}
  const K=new Worker(ROOT+"asr/night-worker.js",{type:"module"}),cb=new Map;let sq=0;const call=(x,quiet)=>new Promise(r=>{const id=++sq;cb.set(id,r);K.postMessage({id,x,quiet},x?[x.buffer]:[])});K.onmessage=({data:d})=>{cb.get(d.id)?.(d);cb.delete(d.id)};K.onerror=()=>{for(const f of cb.values())f({err:"worker"});cb.clear()};
  const w=await call();if(w.err){st.getTracks().forEach(t=>t.stop());X.close().catch(()=>{});K.terminate();throw Error("识别模型没下载好，检查网络后再试")}
  const r=R={t0:Date.now(),m:[],cur:[0,0,0,0,0,0,0,0,-99,0],z:{t:0,ls:-1e9},cl:[],pa:0,gap:0,X,st,K,lock:null,ok:false,mo:0,busy:0};
  const lock=async()=>{try{if(document.visibilityState==="visible"&&R===r&&(!r.lock||r.lock.released)){r.lock=await navigator.wakeLock.request("screen");r.ok=true}}catch(e){r.ok=false}};await lock();
  r.vis=()=>{lock();X.resume?.()};document.addEventListener("visibilitychange",r.vis);
  if((await mot)==="granted"){let g=null;r.onmo=e=>{const a=e.accelerationIncludingGravity;if(!a||a.x==null)return;const v=[a.x,a.y,a.z];if(g){const d=Math.hypot(v[0]-g[0],v[1]-g[1],v[2]-g[2]);if(d>.6)r.mo++}g=g?g.map((q,i)=>q*.9+v[i]*.1):v};addEventListener("devicemotion",r.onmo)}
  const dn=mkDown(X.sampleRate);let buf=new Float32Array(160000),p=0;r.last=Date.now();
  const win=async x=>{const mo=r.mo>2;r.mo=0;const keep=x.slice();if(r.busy>3)return;r.busy++;const d=await call(x);r.busy--;if(d.err||R!==r)return;const a=NightCalc.step(r.z,d.E,d.p,mo);r.sn=a.sn;r.dbg={...a,p:d.p,ms:d.ms,up:a.hi-r.z.fl};const c=r.cur;c[0]+=a.hi;c[6]++;c[1]+=a.sn;c[2]+=a.mv;c[3]+=a.co;c[4]+=a.sp;r.pa+=a.pa;c[7]+=a.ct;if(a.sn)c[8]=Math.max(c[8],a.hi);c[9]+=a.lo;
   const k=a.sn&&d.p.sn>=.4?"鼾声":a.co&&d.p.co>.5?"咳嗽":a.sp&&d.p.sp>.6&&r.m.slice(-10).every(x=>!x[4])?"说话":"";if(k){const C=r.cl.filter(q=>q.k===k),now=Date.now(),near=C.find(q=>now-q.t<6e5),lim=k==="鼾声"?6:2,sc=k==="鼾声"?a.hi+(a.pa?20:0):a.hi;const low=C.length>=lim?C.reduce((a,b)=>a.s<b.s?a:b):null,rep=near||low;if(!rep||sc>rep.s){if(rep)r.cl.splice(r.cl.indexOf(rep),1);r.cl.push({k,t:now,s:sc,a:pcm(keep),pa:a.pa})}}
   if(c[6]>=6){r.m.push([Math.round(c[0]/6),c[1],c[2],c[3],c[4],c[5],c[7],c[8]>-99?Math.round(c[8]):0,Math.round(c[9]/6)]);r.cur=[0,0,0,0,0,0,0,0,-99,0];try{localStorage.setItem(KEY,JSON.stringify({t0:r.t0,m:r.m,pa:r.pa,gap:r.gap}))}catch(e){}if(r.m.length%30===0)tx("readwrite",s=>s.put({cl:r.cl},"tmp")).catch(()=>{});tick?.(r)}};
  const src=X.createMediaStreamSource(st),N=X.createScriptProcessor(4096,1,1);r.N=N;r.src=src;N.onaudioprocess=e=>{const c=dn(e.inputBuffer.getChannelData(0));r.last=Date.now();let i=0;while(i<c.length){const k=Math.min(c.length-i,160000-p);buf.set(c.subarray(i,i+k),p);p+=k;i+=k;if(p===160000){const x=buf;buf=new Float32Array(160000);p=0;win(x)}}};src.connect(N);N.connect(X.destination);
  /* 来电、闹钟可能打断麦克风：发现断了就补空白分钟并重连 */
  r.iv=setInterval(async()=>{const s=(Date.now()-r.last)/1e3;if(s>20){X.resume?.();if(st.getTracks().some(t=>t.readyState==="ended")&&!r.re){r.re=1;try{st=r.st=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:false,noiseSuppression:false,autoGainControl:false}});r.src.disconnect();r.src=X.createMediaStreamSource(st);r.src.connect(N)}catch(e){}r.re=0}const want=Math.floor((Date.now()-r.t0)/6e4);while(r.m.length<want-1){r.m.push([-90,0,0,0,0,0]);r.gap++}}lock()},15e3);say("");return r},
 touch(){if(R)R.cur[5]=1},
 async stop(){const r=R;if(!r)return null;R=null;clearInterval(r.iv);document.removeEventListener("visibilitychange",r.vis);if(r.onmo)removeEventListener("devicemotion",r.onmo);r.N.onaudioprocess=null;try{r.src.disconnect();r.N.disconnect()}catch(e){}r.st.getTracks().forEach(t=>t.stop());r.X.close().catch(()=>{});r.K.terminate();r.lock?.release?.().catch?.(()=>{});return{t0:r.t0,m:r.m,cl:r.cl,pa:r.pa,gap:r.gap}},
 async save(d,o){await tx("readwrite",s=>s.put(o,d));const K=(await tx("readonly",s=>s.getAllKeys())).filter(k=>/^\d/.test(k)).sort();while(K.length>7){const k=K.shift();await tx("readwrite",s=>s.delete(k))}Night.clear();tx("readwrite",s=>s.delete("tmp")).catch(()=>{})}};
}

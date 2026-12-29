const h=require('fs').readFileSync(__dirname+'/page.html','utf8');
const [S,L,H]=eval('(()=>{'+h.match(/const SCENES=[\s\S]*?(?=<\/script>)/)[0]+';return [SCENES,LESSONS,HF]})()');
const m=new Map(),add=(t,v,es)=>{if(t&&!m.has(t))m.set(t,[t,v,es])};
for(const s of S){const e=s.lang==='es';s.lines.forEach(l=>add(l[1],e?(l[0]?'em_alex':'ef_dora'):(l[0]?'am_michael':'af_heart'),e));s.words.forEach(w=>{add(w[0],e?'ef_dora':'af_heart',e);add(w[3],e?'ef_dora':'af_heart',e)})}
for(const l of L){add(l.en,'af_heart',false);add(l.line,'af_heart',false)}
for(const[k,h]of Object.entries(H)){const e=k==='es',v=e?'ef_dora':'af_heart';[...(h.top||[]),...h.extra].forEach(w=>{add(w[0],v,e);add(w[3],v,e)});h.lines.forEach(l=>add(l[0],e?'em_alex':'am_michael',e))}
for(const b of JSON.parse(require('fs').readFileSync(__dirname+'/lang.json','utf8'))){b.w.forEach(w=>{add(w[0],'af_heart',false);add(w[3],'af_heart',false)});b.s.forEach(l=>add(l[0],'am_michael',false))}
{const S=JSON.parse(require('fs').readFileSync(__dirname+'/stories.json','utf8'));for(const x of[...S.battles,...S.lives,...JSON.parse(require('fs').readFileSync(__dirname+'/history.json','utf8')).items])add(x.en,'af_heart',false)}
const n1=m.size;for(const s of S)for(const l of s.lines)for(const w of l[1].split(/\s+/)){const t=w.replace(/[.,?!¿¡]/g,'');add(t,s.lang==='es'?'ef_dora':'af_heart',s.lang==='es')}
require('fs').writeFileSync(__dirname+'/jobs.json',JSON.stringify([...m.values()]));const names=l=>new Set(S.filter(s=>(s.lang||'en')===l).flatMap(s=>s.words.map(w=>w[0])));for(const l of['en','es'])for(const w of H[l].words)if(!names(l).has(w))throw Error('缺词 '+w);console.log(n1,m.size)

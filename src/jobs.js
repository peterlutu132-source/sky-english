const h=require('fs').readFileSync(__dirname+'/page.html','utf8');
const [S,L]=eval('(()=>{'+h.match(/const SCENES=[\s\S]*?(?=<\/script>)/)[0]+';return [SCENES,LESSONS]})()');
const m=new Map(),add=(t,v,es)=>{if(t&&!m.has(t))m.set(t,[t,v,es])};
for(const s of S){const e=s.lang==='es';s.lines.forEach(l=>add(l[1],e?(l[0]?'em_alex':'ef_dora'):(l[0]?'am_michael':'af_heart'),e));s.words.forEach(w=>{add(w[0],e?'ef_dora':'af_heart',e);add(w[3],e?'ef_dora':'af_heart',e)})}
for(const l of L){add(l.en,'af_heart',false);add(l.line,'af_heart',false)}
const n1=m.size;for(const s of S)for(const l of s.lines)for(const w of l[1].split(/\s+/)){const t=w.replace(/[.,?!¿¡]/g,'');add(t,s.lang==='es'?'ef_dora':'af_heart',s.lang==='es')}
require('fs').writeFileSync(__dirname+'/jobs.json',JSON.stringify([...m.values()]));console.log(n1,m.size)

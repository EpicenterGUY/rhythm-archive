const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('index.html','utf8');
const slice=(a,b)=>html.slice(html.indexOf(a),html.indexOf(b));
const d=vm.runInNewContext(slice('const terms107=','function match107(g,c)')+slice('const drills107=','function tags106(')+';({books109,books111,sd114,mai115,guide116,drills113,drills107,check128,section128})',{}, {timeout:3000});
const normal=t=>t.normalize('NFKC').toLowerCase().replace(/[\p{P}\p{S}\s]/gu,'');
const autos=new Set([...d.drills113.flatMap(a=>a.slice(1).flat()),...Object.values(d.drills107).flat()].map(normal));
const seen=new Map(),stats={focus:0,multi:0,memo:0},errors=[],near=[];
function compare(k,s){
 const v=normal(s);
 if(autos.has(v))errors.push([k,'auto']);
 if(seen.has(v))errors.push([k,'repeat',seen.get(v)]);
 seen.set(v,k)
}
for(const table of [d.books109,d.books111,d.sd114,d.mai115,d.guide116]){
 for(const [k,b] of Object.entries(table)){
  const q=d.check128(b);
  stats[q.scope]++;
  if(q.issues.length)errors.push([k,q.issues]);
  for(const s of b.brief||b.tip)compare(k,s);
  for(const section of b.sections||[])for(const p of d.section128(section))if(p)compare(k,p.text)
 }
}
const grams=t=>new Set(Array.from({length:t.length-2},(_,i)=>t.slice(i,i+3)));
const docs=[...seen,...[...autos].map(t=>[t,'auto'])].filter(([t])=>t.length>=16).map(([t,k])=>[grams(t),k]);
for(let i=0;i<docs.length;i++)for(let j=0;j<i;j++){
 const [a,k]=docs[i],[b,l]=docs[j];
 if(k===l||Math.min(a.size,b.size)<.8*Math.max(a.size,b.size))continue;
 let n=0;for(const t of a)if(b.has(t))n++;
 if(n/(a.size+b.size-n)>=.8)near.push([k,l])
}
console.log({stats,uniqueTexts:seen.size,autoTexts:autos.size,near,errors});
assert.equal(errors.length,0);
const example=Object.values(d.books109)[0];
assert.ok(d.check128({...example,refs:['invalid']}).issues.includes('refs'));
assert.ok(d.check128({...example,sections:['구간 S · 연습','区間 B · 練習']}).issues.includes('sections'));
assert.ok(d.check128({...example,axes:[0]}).issues.includes('axes'));

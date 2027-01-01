const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const catalog=require('./catalog-v136.cjs'),html=fs.readFileSync('index.html','utf8');
function part(a,b){
 const i=html.indexOf(a),j=html.indexOf(b,i);
 assert(i>=0&&j>i,a);return html.slice(i,j)
}
const ctx={level:{},mine120:false,prepare88(){},axis104:0};
vm.runInNewContext(part('function evidence127(','function match107(')+
 part(' const value104=r=>',' function cover104(')+part(' function pending139(',' function toolbar138('),ctx);
vm.runInNewContext(part('const sources142=', 'function attachStats87('),ctx);
const table=(h,rows)=>[h,h.map(()=> '---'),...rows].map(r=>'| '+r.map(x=>String(x).replaceAll('|','\\|')).join(' | ')+' |').join('\n');
const count=(rows,fn)=>rows.filter(fn).length;
async function test(){
 const {R,sources,byArea}=await catalog();
 const sd=sources.find(([g])=>g==='sdvx')[1].filter(r=>r.refs142);
 assert.equal(sd.length,134);
 const total=sd.flatMap(r=>r.refs142);
 assert.deepEqual(['개인 난도','연습 추천','개인 클리어','채보 구성'].map(k=>count(total,t=>t.category===k)),[44,21,13,65]);
 for(const r of sd){
  for(const patch of [{removed:true},{conflict97:true},{sid:''},{level:'14'},{rawLevel:17},{diff:'NOV'},{dna91:[0]},{key:'missing'}])
   assert.equal(ctx.external142({...r,...patch}),undefined);
  for(const t of r.refs142){
   assert.equal(t.rated,t.category==='개인 난도');
   assert.equal(new URL(t.url).protocol,'https:');
   if(t.category==='채보 구성')assert(t.url.endsWith('/'+r.diff))
  }
 }
 const sample=sd.find(r=>r.refs142.some(t=>t.category==='채보 구성'&&t.topic.includes('고밀도')));
 const query=R.view(R.build(sources),{game:'sdvx',query:'고밀도'});
 assert(query.some(x=>x.r.key===sample.key));
 const report=[],levels=['13','13+','14','14+'];
 const old=ctx.balance142;
 for(const area of ['','jp','intl']){
  const rows=(area?byArea(area):sources).find(([g])=>g==='maimai')[1].filter(r=>!r.removed&&!r.noDetail134);
  Object.assign(ctx,{all:rows,game:'maimai',mai:true,taiko:false,sd:false});
  for(const level of levels){
   ctx.level.value='='+level;
   const list=rows.filter(r=>r.level===level).sort((a,b)=>b.fine-a.fine);
   ctx.balance142=(_a,_b,_c,d)=>d;
   const prev=ctx.scale104();ctx.balance142=old;
   const now=ctx.scale104();
   const counts=s=>Array.from({length:7},(_,i)=>count(list,r=>s.grade(r)===i+1));
   const before=counts(prev),after=counts(now);
   assert(after.every(n=>n>0));assert.equal(now.bands.split.size,0);
   const loss=a=>a.reduce((v,n,i)=>v+(100*n-[8,14,18,20,18,14,8][i]*now.bands.n)**2,0);
   assert(loss(after)<=loss(before));
   const reversed=ctx.balance142([...list].reverse(),r=>r.fine,prev.grade,prev.bands);
   let last=0;
   for(const r of list){
    const g=now.grade(r);
    assert(g>=last);last=g;
    assert.equal(g,reversed.grade(r));
    if([0,8,9].includes(prev.grade(r)))assert.equal(g,prev.grade(r))
   }
   assert.equal(count(list,r=>now.grade(r)!==prev.grade(r)),now.bands.changed);
   report.push([area||'통합',level,now.bands.n,before.join('·'),after.join('·'),now.bands.changed])
  }
 }
 console.log(report);
 if(process.argv.includes('--write')){
  const refs=sd.map(r=>[r.level,r.title,r.diff,(r.fine/1000).toFixed(3),r.rankAxes134[0].grade,r.refs142.map(t=>'['+(t.category==='채보 구성'?'SDVX Info 구성':t.label)+']('+t.url+')').join(' / ')]);
  fs.writeFileSync('docs/V142-audit.md','# V142 판본별 분포와 사볼 외부 참고 목록\n\n최상·상·중상·중·중하·하·최하 순서다. 일반 채보 수는 졸업·입문·미평가를 제외했다. 변경은 단계가 달라진 채보 수다.\n\n'+table(['판본','레벨','일반','V141','V142','변경'],report)+'\n\n## 사볼 15·16\n\n상수와 근거 등급은 기존 종합 기준이다. 개인 클리어의 일수는 한 플레이어의 30일 기록에서 해당 곡이 등장한 날이다.\n\n'+table(['레벨','곡','채보','상수','근거','외부 참고'],refs)+'\n')
 }
}
test().catch(e=>{console.error(e);process.exitCode=1})

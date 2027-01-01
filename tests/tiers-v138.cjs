const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const catalog=require('./catalog-v136.cjs'),html=fs.readFileSync('index.html','utf8');
function part(a,b){
 const i=html.indexOf(a),j=html.indexOf(b,i);
 assert(i>=0&&j>i,a);return html.slice(i,j)
}
const ctx={level:{},mine120:false,prepare88(){},axis104:0};
vm.runInNewContext(part('function evidence127(','function match107(')+
 part(' const value104=r=>',' function cover104(')+part(' function pending139(',' function toolbar138('),ctx);
const assign=rows=>ctx.bands138(rows,r=>r.v,r=>r.n,r=>r.g);
for(let n=0;n<=150;n++){
 for(const distinct of [1,2,6,7,10,50]){
  const rows=Array.from({length:n},(_,i)=>({v:1000-Math.floor(i*distinct/n),n:i,g:4}));
  rows.push({g:0,v:5000},{g:8,v:5},{g:9});
  const test=assign(rows.slice().reverse()),result=rows.map(test.grade);
  assert.deepEqual(result.splice(n),[0,8,9]);
  if(n>=7){
   assert.equal(new Set(result).size,7);
   assert(result.every((g,i)=>!i||g>=result[i-1]));
   if(distinct>=7)assert.equal(test.split.size,0)
  }else assert(result.every(g=>g===4))
 }
}
const grid=rows=>rows.map(a=>'|'+a.join('|')+'|').join('\n');
async function run(){
 const {R,sources}=await catalog();
 const report=[],names={maimai:'마이',chuni:'츄니',sdvx:'사볼',taiko:'태고'};
 const totals=Array.from({length:3},()=>({eligible:0,empty:0,fixed:0,small:0,split:0}));
 for(const [game,raw] of sources){
  const all=raw.filter(r=>!r.removed&&!r.noDetail134);
  Object.assign(ctx,{all,game,mai:game==='maimai',taiko:game==='taiko',sd:game==='sdvx'});
  for(const level of new Set(all.map(r=>String(r.level)))){
   const rows=all.filter(r=>String(r.level)===level);
   for(const [axis104,sum] of totals.entries()){
    ctx.level.value='='+level;ctx.axis104=axis104;
    const scale=ctx.scale104(),{n,empty,changed,split}=scale.bands;
    const counts=Array(10).fill(0);
    for(const r of rows){
     const g=scale.grade(r),e=scale.exception(r);
     counts[g]++;
     if(e||g===0||g===8)assert.equal(g,e?.band);
     if(!(axis104?r.six88?.[axis104]?.v:r.fine))assert.equal(g,9)
    }
    assert.equal(counts.slice(1,8).reduce((a,b)=>a+b),n);
    if(n>=7){
     sum.eligible++;sum.empty+=empty;
     if(changed)sum.fixed++;
     if(split.size)sum.split++;
     assert(counts.slice(1,8).every(Boolean),game+level)
    }else{sum.small++;assert.equal(changed,0)}
    if(!axis104)report.push([names[game]+' '+level,n,empty,...counts,split.size])
   }
  }
 }
 assert.equal(report.length,78);
 const live=R.build(sources).ranked;
 const benchmarks=live.filter(x=>x.r.sss138);
 assert.equal(benchmarks.length,65);
 for(const x of benchmarks){
  assert.equal(x.v,x.r.fine);
  if(x.review)assert(x.review.batch139); // Independent SSS table, never derived from the benchmark.
  assert(x.r.sss138.rating>0);
  for(const patch of [{gap:true},{removed:true},{ds:0},{dna91:[0]},{diff:'BASIC'}])
   assert(!R.benchmark138(x.g,{...x.r,...patch}))
 }
 const refs=live.filter(x=>x.review?.batch138);
 assert.equal(refs.length,61);
 for(const x of refs){
  const ref=x.review;
  assert.equal(x.r.fine,x.v);
  assert(Math.abs(x.v-1000*ref.base)<=49);
  for(const patch of [{gap:true},{removed:true},{ds:0},{dna91:[0]}]){
   const y={...x,r:{...x.r,...patch},review:null};
   R.review(y,0,true);assert(!y.review)
  }
 }
 const sd=live.filter(x=>x.r.sdOrder97?.model138);
 for(const x of sd){
  assert.equal(Math.round(x.r.model141.base*1000)%50,0);
  assert.equal(x.grade,'C');
  assert.equal(Math.round(x.r.sdOrder97.aux97[0]*20),Math.round(x.r.model141.base*1000)%1000/50)
 }
 for(const v of [15300,16400]){
  const group=sd.filter(x=>Math.round(x.r.model141.base*1000)===v);
  assert.equal(group.length,v===15300?214:54);
  assert(group.every((x,i)=>!i||group[i-1].r.sdOrder97.aux97[0]>=x.r.sdOrder97.aux97[0]));
  const summary=ctx.groupInfo138(group.map(x=>x.r));
  assert.equal(summary.model,group.length);// A former 0.050 block can now interleave with documented ratings.
  for(const value of new Set(group.map(x=>x.v))){
   const peers=live.filter(x=>x.g==='sdvx'&&x.r.level===group[0].r.level&&x.v===value);
   const block=ctx.groupInfo138(peers.map(x=>x.r));
   assert.equal(block.max-block.min+1,peers.length)
  }
 }
 console.log(totals,'SSS changed',refs.filter(x=>x.v!==x.review.original).length,'model',sd.length,sd.filter(x=>x.r.level==='15').length);
 if(process.argv.includes('--write')){
  const h=['게임·레벨','일반','이전 빈칸','졸업','최상','상','중상','중','중하','하','최하','입문','미평가','분할 상수 수'];
  const rows=[h,h.map(()=> '---'),...report];
  fs.writeFileSync('docs/V138-levels.md','# V138 서열표 종합 분포\n\n[검사 조건](V138.md) · 일반은 졸업·입문·미평가를 뺀 채보 수다. 이전 빈칸은 같은 입력에서 기존 경계만 적용했을 때 빈 일반 단계 수다.\n\n'+grid(rows)+'\n')
 }
}
run().catch(e=>{console.error(e);process.exitCode=1})

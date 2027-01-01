const assert=require('node:assert/strict');
const catalog=require('./catalog-v136.cjs');
async function test(){
 const {R,sources,byArea}=await catalog();
 const found=[];
 for(const [g,rows] of sources)for(const r of rows){
  const check=R.external137(g,r);
  if(!check)continue;
  found.push(r.key);
  assert(check.url.startsWith('https://'));
  for(const patch of [{removed:true},{dna91:[0]},{diff:'bad'},{ds:0,rawLevel:0}]){
   assert.equal(R.external137(g,{...r,...patch}),undefined)
  }
 }
 assert.equal(found.length,5);
 for(const area of ['','jp','intl','kr']){
  const input=area?byArea(area):sources;
  let ties=0;
  for(let goal=0;goal<5;goal++){
   const rows=R.build(input,goal).ranked,prev=new Map();
   for(const [i,x] of rows.entries()){
    assert.equal(x.rank,i+1);
    if(i)assert(x.ticks<rows[i-1].ticks);
    const p=prev.get(x.g);prev.set(x.g,x);
    if(!p)continue;
    assert.equal(x.gameRank,p.gameRank+1);
    if(x.v!==p.v)continue;
    assert(x.tieSize137>1);
    if(!x.r.rank||!p.r.rank)continue;
    assert(p.r.rank<x.r.rank,x.r.key);
    ties++;
   }
  }
  assert(ties>0);
  console.log(area||'merged',ties,'adjacent equal-value comparisons PASS')
 }
 // Without a local order, neither a larger chain count nor the input order wins.
 const mk=(key,count,rank)=>({key,title:key,level:'15',dna91:[count],rank,rankAxes134:[{grade:'B',v:15300}]});
 for(const rank of [undefined,1]){
  const a=mk('a',100,rank),b=mk('b',5000,rank?2:undefined);
  for(const rows of [[b,a],[a,b]]){
   const result=R.build([['sdvx',rows]]).ranked;
   assert.equal(result[0].r,a);assert.equal(result[0].tieSize137,2)
  }
 }
}
test().catch(e=>{console.error(e);process.exitCode=1});

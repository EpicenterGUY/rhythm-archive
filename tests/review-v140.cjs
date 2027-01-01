const assert=require('node:assert/strict'),fs=require('node:fs');
const catalog=require('./catalog-v136.cjs');
const names={maimai:'마이',chuni:'츄니',sdvx:'사볼',taiko:'태고'};
const count=(a,f)=>a.filter(f).length;
const table=(h,a)=>[h,h.map(()=> '---'),...a].map(r=>'| '+r.join(' | ')+' |').join('\n');
const score=x=>(x.ticks/10000).toFixed(4);
async function audit(){
 const {R,sources,byArea}=await catalog();
 const {ranked:a,unranked:u}=R.build(sources);
 assert.equal(a.length,27956);assert.equal(u.length,31);
 const levels=[],tops=[];
 for(const g of Object.keys(names)){
  let last=0;
  for(let v=1;v<=22000;v++){
   const index=R.estimate(g,v),base=R.index134(g,v);
   assert(index>last&&index<100);
   if(base<=80)assert.equal(index,base);
   last=index
  }
  const b=a.filter(x=>x.g===g);
  const marks=[100,50,10,2,1].map((n,i)=>b[n-1].v-R.reference[g][i]);
  tops.push([names[g],...[10,50,100].map(n=>count(b,x=>x.rank<=n)),b[0].r.title,score(b[0]),marks.join(' / ')]);
  const lv=s=>parseInt(s)+(String(s).endsWith('+')?.5:0);
  let lastMedian=0;
  for(const l of [...new Set(b.map(x=>x.r.level))].sort((l,r)=>lv(l)-lv(r))){
   const group=b.filter(x=>x.r.level===l),n=group.length;
   const mid=(group[Math.floor(n/2)].ticks+group[Math.floor((n-1)/2)].ticks)/20000;
   assert(mid>lastMedian,g+' '+l);lastMedian=mid;
   levels.push([names[g],l,n,score(group.at(-1)),mid.toFixed(4),score(group[0]),count(group,x=>x.grade==='C'),Math.max(...group.map(x=>Math.abs(x.offset)))])
  }
 }
 assert.equal(levels.length,78);
 console.log(tops);
 const c=a.filter(x=>x.review?.batch140);
 assert.equal(c.length,108);
 for(const x of c){
  const t=x.review,base=t.base*1000;
  assert.equal(x.v,x.r.fine);
  assert.equal(x.v,Math.max(base-49,Math.min(base+49,Math.round(.96*t.original+.04*base+.04*Math.round(t.offset*1000)))));
  for(const patch of [{removed:true},{diff:'EXP'},{gap:true},{ds:t.base+.1},{dna91:[t.count+1]}]){
   const z={...x,review:null,r:{...x.r,...patch}};R.review(z,0,true);assert(!z.review)
  }
 }
 for(const [area,n] of [['jp',108],['intl',102]]){
  const rows=R.build(byArea(area)).ranked.filter(x=>x.review?.batch140);
  assert.equal(rows.length,n);
  for(const x of rows)assert.equal(x.r.ds,x.review.base)
 }
 const jp=a.filter(x=>x.g==='taiko'&&x.r.wiki140);
 assert.equal(jp.length,149);
 const personal=jp.filter(x=>x.r.wiki140.includes('※'));
 assert.equal(personal.length,106);
 assert(personal.every(x=>!x.r.gap90&&x.grade!=='A'&&x.r.rankAxes134[1]?.grade!=='A'));
 assert.equal(count(personal,x=>!x.r.grade88&&!x.r.history35),3);
 for(let i=0;i<5;i++){
  const rows=i?R.build(sources,i).ranked:a;
  assert(rows.length);
  rows.forEach((x,j)=>{
   assert(x.rank===j+1&&x.ticks>0&&x.ticks<(j?rows[j-1].ticks:1000000));
   assert.equal(R.value(x),score(x));
   if(i)assert(!x.review?.batch140)
  });
  console.log(i,rows.length,'max shift',Math.max(...rows.map(x=>Math.abs(x.offset))))
 }
 if(process.argv.includes('--write'))fs.writeFileSync('docs/V140-levels.md','# V140 통합 지수 검사\n\n현행 통합판 종합 기준. 기준점 차이는 게임 내 100·50·10·2·1위 상수에서 V129 기준을 뺀 값이며 단위는 0.001이다.\n\n'+
 table(['게임','10위 내','50위 내','100위 내','게임 1위','지수','기준점 차이'],tops)+'\n\n표시 조정은 동순위 방지를 위해 반올림한 지수에서 이동한 최대 칸 수다. 한 칸은 0.0001이다. C는 근거가 약하거나 충돌한 채보다.\n\n'+
 table(['게임','레벨','평가','최소','중앙','최대','C','표시 조정'],levels)+'\n')
}
audit().catch(e=>{console.error(e);process.exitCode=1});

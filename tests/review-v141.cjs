const assert=require('node:assert/strict'),fs=require('node:fs');
const catalog=require('./catalog-v136.cjs');
const count=(a,p)=>a.filter(p).length;
const label={maimai:'마이',chuni:'츄니',sdvx:'사볼',taiko:'태고'};
const table=(h,a)=>[h,h.map(()=> '---'),...a].map(row=>'| '+row.map(x=>String(x).replaceAll('|','\\|')).join(' | ')+' |').join('\n');
async function test(){
 const {R,sources}=await catalog(),all=R.build(sources).ranked;
 const games=Object.keys(label),anchors=[];
 for(const [i,n] of [100,50,25,10].entries()){
  const sample=f=>games.map(g=>f(g,R.knots141[g][i]));
  const before=sample(R.prior141),after=sample(R.estimate);
  const span=a=>Math.max(...a)-Math.min(...a);
  assert(Math.abs(span(before)/2-span(after))<1e-9);
  assert(Math.abs(before.reduce((x,y)=>x+y)-after.reduce((x,y)=>x+y))<1e-9);
  anchors.push([n,span(before).toFixed(4),span(after).toFixed(4)])
 }
 for(const g of games){
  const end=R.reference[g][4];
  for(const v of [1,R.anchors[g][7]*1000,end,end+200])assert.equal(R.estimate(g,v),R.prior141(g,v));
  const sample=all.filter(x=>x.g===g);
  assert.deepEqual([100,50,25,10].map(n=>sample[n-1].v),Array.from(R.knots141[g]))
 }
 const models=all.filter(x=>x.r.model141),jp=all.filter(x=>x.r.review141);
 assert.equal(models.length,581);
 for(const x of models){
  const r=x.r,m=r.model141;
  assert.equal(x.g,'sdvx');assert(!r.removed&&!r.conflict97);
  assert.equal(x.v,Math.round(m.fine*1000));assert.equal(x.v%10,0);
  assert(Math.abs(m.fine-m.base)<.020001);
  assert.equal(x.grade,'C');
  assert.equal(+r.level,r.rawLevel);
  if(r.level==='15')assert.equal(r.rankAxes134[1].grade,'U')
 }
 assert.equal(jp.length,670);
 assert.equal(count(jp,x=>x.r.review141.hard),155);
 assert.equal(count(jp,x=>x.r.review141.hold),17);
 assert.equal(count(jp,x=>x.source==='fumen141'),151);
 for(const x of jp){
  const r=x.r,t=r.review141;
  assert.equal(x.g,'taiko');assert(['8','9'].includes(r.level)&&!r.removed);
  assert.equal(t.hard,r.diff==='hard');
  if(t.hold){assert.equal(x.v,Math.round(t.before*1000));assert.equal(x.grade,'C')}
  if(t.variable)assert.notEqual(x.grade,'A');
  if(x.source==='fumen141')assert.equal(r.rankAxes134[1].grade,'B');
 }
 const stats=[];
 for(const [g,l,expected] of [['sdvx','15',291],['sdvx','16',169],['taiko','8',416],['taiko','9',221]]){
  const group=all.filter(x=>x.g===g&&x.r.level===l);
  const sampled=group.filter(x=>x.r.review141||x.r.model141);
  const moved=count(sampled,x=>x.v!==Math.round(1000*(x.r.review141?.before??x.r.model141.base)));
  assert.equal(moved,expected);
  stats.push([label[g],l,group.length,sampled.length,moved,count(group,x=>x.grade==='C'),count(sampled,x=>x.r.review141?.hold)])
 }
 const top=all.slice(0,50).map(x=>[x.rank,label[x.g],x.r.title,x.r.diff,x.gameRank,(x.v/1000).toFixed(3),(x.ticks/10000).toFixed(4)]);
 assert.deepEqual(games.map(g=>count(all.slice(0,50),x=>x.g===g)),[12,7,15,16]);
 assert.equal(all[4].r.key,'xaleid◆scopix|DX|4');
 console.log(stats,anchors);
 if(process.argv.includes('--write'))fs.writeFileSync('docs/V141-audit.md','# V141 현행 통합판 검사\n\n'+
  table(['게임','레벨','평가','검토','상수 변경','전체 중 C','보정 보류'],stats)+'\n\n게임별 같은 순번에서 반올림 전 지수 최댓값과 최솟값의 차이\n\n'+
  table(['게임 내 순번','V140','V141'],anchors)+'\n\n'+table(['통합','게임','곡','채보','게임 내','상수','지수'],top)+'\n')
}
test().catch(e=>{console.error(e);process.exitCode=1});

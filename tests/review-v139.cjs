const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const catalog=require('./catalog-v136.cjs');
const html=fs.readFileSync('index.html','utf8');
const check=vm.runInNewContext(html.slice(html.indexOf('const levels139='),html.indexOf('function levelCheck(c)'))+';verify139',
 {externalLevels:new Map([['03365GRV',4]]),matchingSnapshot:true});
const good={title:'Grand Chariot',sid:'03365',diff:'GRV',level:17.5},counts=[887,618,592];
assert.equal(check(good,counts,'17').count,2097);
for(const p of [{removed:true},{title:'another'},{diff:'EXH'},{level:17},{sid:'00000'}])assert(!check({...good,...p},counts,'17'));
assert(!check(good,[887,618,593],'17'));assert(!check(good,counts,'17.5'));
const table=rs=>rs.map(r=>'|'+r.map(x=>String(x).replaceAll('|','\\|').replace(/[\r\n]/g,' ')).join('|')+'|').join('\n');
const fmt=v=>v==null?'—':v.toFixed(3);
async function run(){
 const {R,sources,byArea}=await catalog();
 const a=R.build(sources).ranked,m=a.filter(x=>x.review?.batch139);
 assert.equal(m.length,205);
 assert.equal(new Set(m.map(x=>x.r.key)).size,205);
 const refs=[];
 for(const x of m){
  const r=x.r,t=x.review;
  assert.equal(x.g,'maimai');assert.equal(r.fine,x.v);
  assert(t.base>=13&&t.base<14.5&&t.count===r.dna91[0]);
  assert(Math.abs(x.v-t.base*1000)<=49);
  assert.equal(x.v-t.original,Math.max(-49,Math.min(49,Math.round(40*t.offset))));
  for(const patch of [{gap:true},{ds:0},{removed:true},{diff:'BASIC'},{dna91:[t.count+1]}]){
   const copy={...x,r:{...r,...patch},review:null};R.review(copy,0,true);assert(!copy.review)
  }
  for(const goal of [1,2,3,4]){
   const copy={...x,review:null};R.review(copy,goal,true);assert(!copy.review)
  }
  refs.push(['['+r.title+']('+t.url+')',r.type,r.diff,r.level,t.count,t.offset,fmt(t.original/1000),fmt(x.v/1000)])
 }
 const sd=a.filter(x=>x.g==='sdvx'&&x.r.level==='17'),log=[];
 assert.equal(sd.length,864);
 const cause={rawGap:'VF와 첫 클리어',guideGap:'공략 포함',level:'레벨 대조'};
 for(const x of sd){
  const r=x.r,v=r.review139;
  assert.equal(x.grade,v.spread==null?'B':v.spread>.3?'C':'A');
  if(v.votes<2)assert.equal(v.spread,null);
  if(v.verified){
   assert.equal(v.verified.count,r.dna91[0]);assert.equal(v.verified.level,r.rawLevel);
   assert(!r.conflict97);assert.equal(r.rankAxes134[4].grade,'B')
  }
  if(!v.cause)continue;
  log.push([v.verified?'['+r.title+']('+v.verified.url+')':r.title,r.diff,cause[v.cause],v.verified?.old||'—',r.rawLevel.toFixed(1),fmt(v.delta==null?null:r.rawLevel+v.delta),v.votes,fmt(v.spread),x.grade])
 }
 assert.equal(log.length,138);
 for(const [key,n] of [['level',12],['rawGap',119],['guideGap',7]])assert.equal(sd.filter(x=>x.r.review139.cause===key).length,n);
 assert.equal(sd.filter(x=>x.grade==='C').length,3);
 const restored=sd.filter(x=>x.r.review139.verified);
 for(const [axis,n] of [[1,11],[2,12],[4,12]])assert.equal(restored.filter(x=>x.r.rankAxes134[axis].grade!=='U').length,n);
 for(const area of ['jp','intl']){
  const charts=R.build(byArea(area)).ranked.filter(x=>x.review?.batch139);
  assert(charts.length>0);
  for(const x of charts)assert.equal(x.review.base,x.r.ds);
  console.log(area,charts.length)
 }
 if(process.argv.includes('--write')){
  const section=(heading,h,rs)=>'## '+heading+'\n\n'+table([h,h.map(()=> '---'),...rs])+'\n';
  fs.writeFileSync('docs/V139-charts.md','# V139 채보별 검증표\n\n[검사 조건과 해석](V139.md)\n\n'+
   section('사볼 17 기존 검토 대상',['곡','종류','기존 사유','종전 위키','VF','첫 클리어','클리어 근거 수','환산 폭','종합 등급'],log)+'\n'+
   section('마이 SSS 보정',['곡','판형','채보','레벨','노트','SSS 편차','보정 전','보정 후'],refs))
 }
 console.log('V139 calibration, metadata guards, edition matching and evidence checks PASS')
}
run().catch(e=>{console.error(e);process.exitCode=1})

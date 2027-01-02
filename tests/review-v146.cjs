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
 const {R,sources,byArea}=await catalog(),report=[],refs=[],summary=[];
 const sd=sources.find(x=>x[0]==='sdvx')[1].filter(r=>!r.removed&&['15','16'].includes(r.level));
 const inspected=sd.filter(r=>r.review146);
 assert.equal(inspected.length,17);
 assert.equal(count(sd,r=>r.refs146),149);
 const ranks=R.build(sources);
 for(const r of inspected){
  assert(r.compare145.flag);
  assert.equal(r.fine,Math.round(r.model141.fine*1000));
  assert.equal(r.refs146.length,new Set(r.refs146.map(t=>t.url)).size);
  assert(r.refs146.every(t=>!t.rated&&new URL(t.url).protocol==='https:'));
  assert(R.view(ranks,{game:'sdvx',query:r.review146.topic}).some(x=>x.r.key===r.key));
  for(const p of [{removed:true},{conflict97:true},{gap:true},{key:''},{sid:''},{diff:'NOV'},{dna91:[0]},{level:'20'},{rawLevel:20},{compare145:null}])
   assert(!ctx.inspect146({...r,...p}));
  summary.push([r.title,r.diff,r.level,r.dna91[0],(r.fine/1000).toFixed(3),r.review146.topic,r.review146.tip,r.refs146.map(t=>'['+t.label.split(' · ')[0]+']('+t.url+')').join(' / ')])
 }
 for(const area of ['','jp','intl']){
  const all=(area?byArea(area):sources).find(x=>x[0]==='maimai')[1].filter(r=>!r.removed&&!r.noDetail134);
  const fresh=all.filter(r=>r.review136?.batch146);
  if(!area)assert.equal(fresh.length,305);
  for(const base of [13000,13100,13200,13300,13400,13500]){
   const group=fresh.filter(r=>r.review136.original===base),left=count(all,r=>r.fine===base);
   const n=count(group,r=>r.fine!==base);
   report.push([area||'통합',(base/1000).toFixed(3),left+n,group.length,n,left])
  }
  for(const r of fresh){
   const t=r.review136;
   assert.equal(r.fine,t.original+Math.round(40*t.offset));
   for(const patch of [{gap:true},{missing:true},{removed:true},{type:'X'},{ds:13.7},{dna91:[1]},{diff:'BASIC'}]){
    const x={r:{...r,...patch},v:t.original,g:'maimai',grade:'B'};R.review(x,0,true);assert(!x.review)
   }
   for(const [v,goal] of [[t.original+1,0],[t.original,2]]){
    const x={r,v,g:'maimai',grade:'B'};R.review(x,goal,true);assert(!x.review)
   }
   if(!area)refs.push([r.title,r.type,r.diff,t.count,t.date,t.base.toFixed(3),'['+t.offset.toFixed(1)+']('+t.url+')',(r.fine/1000).toFixed(3)])
  }
 }
 const ranked=ranks.ranked.filter(x=>x.review?.batch146);
 assert.equal(ranked.length,305);assert(ranked.every(x=>x.v===x.r.fine));
 console.log(report,summary.length);
 if(process.argv.includes('--write'))fs.writeFileSync('docs/V146-audit.md',[
 '# V146 검증표','## 마이마이 판본별 동일 상수 묶음',table(['판본','상수','이전','통계 확인','변경','잔여'],report),
 '## 사볼 재검토 17개','연습 팁은 채보 구성과 공략을 참고해 작성했다. 첫 클리어 등급과 종합 상수는 유지했다.',
 table(['곡','난이도','레벨','체인','종합','패턴','연습 팁','자료'],summary),
 '## 마이마이 채보 출처','편차를 누르면 CRITLOG의 최신 곡 통계가 열린다. 수치는 통계일 기준이다.',
 table(['곡','종류','난이도','노트','통계일','원상수','편차','종합 추정'],refs)
 ].join('\n\n')+'\n')
}
test().catch(e=>{console.error(e);process.exitCode=1})

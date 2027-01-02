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
 if(process.argv.includes('--data')){
  const fields='key sid level bpm fine dna91 gap gap90 conflict97 from127 reason goals88 model141 avg87 compare145'.split(' ');
  console.log(JSON.stringify(sd.map(r=>Object.fromEntries(fields.map(k=>[k,r[k]])))));
  return
 }
 for(const lv of ['15','16']){
  const rows=sd.filter(r=>r.level===lv),comp=rows.filter(r=>r.compare145);
  assert.equal(comp.length,lv==='15'?365:215);
  for(const r of rows){
   assert.equal(r.fine,Math.round(r.ds*1000));
   if(!r.compare145)continue;
   assert.equal(r.fine,Math.round(r.model141.fine*1000));
   const {alt,delta,flag}=r.compare145;
   assert.equal(flag,alt===null||Math.abs(delta)>=50);
   if(alt!==null)assert.equal(delta,Math.round(alt*1000)-r.fine)
  }
  summary.push([lv,rows.length,comp.length,count(comp,r=>r.compare145.alt===null),count(comp,r=>r.compare145.flag),count(comp,r=>!!r.avg87)])
 }
 for(const area of ['','jp','intl']){
  const all=(area?byArea(area):sources).find(x=>x[0]==='maimai')[1].filter(r=>!r.removed&&!r.noDetail134);
  const fresh=all.filter(r=>r.review136?.batch145);
  if(!area)assert.equal(fresh.length,184);
  for(const base of [13600,13800,13900]){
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
 const ranked=R.build(sources).ranked.filter(x=>x.review?.batch145);
 assert.equal(ranked.length,184);assert(ranked.every(x=>x.v===x.r.fine));
 console.log(report,summary);
 if(process.argv.includes('--write'))fs.writeFileSync('docs/V145-audit.md',[
 '# V145 검증표','## 마이마이 판본별 동일 상수 묶음',table(['판본','상수','이전','통계 확인','변경','잔여'],report),
 '## 사볼 종합 추정 비교','검토 대상은 차이가 0.050 이상이거나 비교 추정이 레벨 범위를 벗어난 경우다. 평균점수는 비교 대상 중 등록자 점수 집계가 있는 채보 수다.',
 table(['레벨','현행','비교 실행','범위 이탈','검토 대상','평균점수'],summary),
 '## 사볼 검토 대상',table(['레벨','곡','난이도','현재 종합','비교 추정','등록자 평균','등록자 수'],sd.filter(r=>r.compare145?.flag).map(r=>[r.level,r.title,r.diff,(r.fine/1000).toFixed(3),r.compare145.alt?.toFixed(3)??'범위 이탈',r.avg87?.[0]??'—',r.avg87?.[1]??'—'])),
 '## 마이마이 채보 출처','편차를 누르면 CRITLOG의 최신 곡 통계가 열린다. 수치는 통계일 기준이다.',
 table(['곡','종류','난이도','노트','통계일','원상수','편차','종합 추정'],refs)
 ].join('\n\n')+'\n')
}
test().catch(e=>{console.error(e);process.exitCode=1})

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
 const balance=ctx.balance142;
 for(const area of ['','jp','intl','kr']){
  for(const [game,source] of area?byArea(area):sources){
   const all=source.filter(r=>!r.removed&&!r.noDetail134);
   const mai=game==='maimai',taiko=game==='taiko',sd=game==='sdvx';
   Object.assign(ctx,{all,game,mai,taiko,sd});
   const fresh=all.filter(r=>r.review136?.batch143);
   if(mai){
    assert(fresh.length>0);
    for(const r of fresh){
     const t=r.review136;
     assert.equal(r.fine,t.original+Math.round(40*t.offset));
     assert.equal(t.count,r.dna91[0]);
     assert.equal(t.base,r.ds);
     if(!area)refs.push([r.level,r.title,r.type,r.diff,t.count,t.base.toFixed(3),(r.fine/1000).toFixed(3),'['+t.offset+']('+t.url+')']);
     for(const p of [{gap:true},{removed:true},{ds:0},{dna91:[0]},{diff:''},{type:''},{level:'12'}]){
      const x={g:game,r:{...r,...p},v:t.original,grade:'B'};
      R.review(x,0,true);assert.equal(x.review,undefined)
     }
    }
   }
   let total=0,moved=0,levels=0;
   for(const lv of new Set(all.map(r=>r.level))){
    if(mai&&!['13','13+','14','14+'].includes(lv))continue;
    const rows=all.filter(r=>r.level===lv);
    ctx.level.value='='+lv;
    ctx.balance142=(_a,_b,_c,f)=>f;
    const before=ctx.scale104();ctx.balance142=balance;
    const now=ctx.scale104();
    if(!now.bands.ranges){
     assert(before.bands.n<35||new Set(rows.filter(r=>before.grade(r)>0&&before.grade(r)<8).map(r=>r.fine)).size<7);
     assert(rows.every(r=>before.grade(r)===now.grade(r)));continue
    }
    const dist=s=>Array.from({length:7},(_,i)=>count(rows,r=>s.grade(r)===i+1));
    const a=dist(before),b=dist(now),n=now.bands.n;
    const loss=v=>v.reduce((s,k,i)=>s+(100*k-[8,14,18,20,18,14,8][i]*n)**2,0);
    assert(loss(b)<=loss(a)&&b.every(Boolean));
    const rev=balance([...rows].reverse(),r=>r.fine,before.grade,before.bands);
    let last=0,prev;
    for(const r of rows.sort((x,y)=>y.fine-x.fine)){
     const g=now.grade(r);
     assert.equal(g,rev.grade(r));
     if([0,8,9].includes(before.grade(r))){assert.equal(g,before.grade(r));continue}
     assert(g>=last&&g<=7);if(prev===r.fine)assert.equal(last,g);
     last=g;prev=r.fine
    }
    assert.equal(now.bands.changed,count(rows,r=>before.grade(r)!==now.grade(r)));
    levels++;total+=n;moved+=now.bands.changed;
    report.push([area||'통합',game,lv,n,a.join('·'),b.join('·'),now.bands.changed])
   }
   summary.push([area||'통합',game,levels,total,moved,fresh.length])
  }
 }
 for(let axis=0;axis<5;axis++){
  const {ranked}=R.build(sources,axis);
  ranked.forEach((x,i)=>{
   assert.equal(x.rank,i+1);assert(x.ticks<1000000&&(!i||ranked[i-1].ticks>x.ticks));
   if(x.review?.batch143){assert.equal(axis,0);assert.equal(x.v,x.r.fine)}
  });
  console.log(axis,ranked.length)
 }
 assert.equal(refs.length,205);console.table(summary);
 if(process.argv.includes('--write'))fs.writeFileSync('docs/V143-audit.md',[
 '# V143 검증표','일반 7단계만 집계했다. 재배치는 동일 입력에서 분포 최적화를 끈 경우와 비교한 값이다. 마이는 V142부터 최적화를 사용하므로 버전 간 이동 수와 다르다.',
 table(['판본','게임','레벨 수','일반 채보','재배치','신규 보정'],summary),
 '## 최상부터 최하까지의 분포',table(['판본','게임','레벨','일반','최적화 전','최적화 후','재배치'],report),
 '## 마이마이 종합 보정','2027-01-01 CRITLOG 통계 기준이다. 편차를 누르면 해당 곡의 최신 통계로 이동한다. 원상수와 노트 수가 다른 판본에는 적용하지 않는다.',
 table(['레벨','곡','종류','난이도','노트','원상수','종합 추정','SSS 편차'],refs)
 ].join('\n\n')+'\n')
}
test().catch(e=>{console.error(e);process.exitCode=1})

const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),html=fs.readFileSync('index.html','utf8').replace(/  \/\/ V138 MAIMAI[\s\S]*?(?=  \/\/ V135 CHUNITHM)/,'')
 // Freeze the original 23 references for the historical report.
 .replace(/  \/\/ V135 CHUNITHM[\s\S]*?  \/\/ V134.5 references/,'');
const R=vm.runInNewContext(html.slice(html.indexOf('const Rank134='),html.indexOf('const rankSources134='))+';Rank134');
const missing={key:'xaleid◆scopix|DX|0',type:'DX',diff:'BASIC'},snapshot={level:'7+',notes:600};
assert.equal(R.missingAxes(missing,snapshot)[0].v,7900);
assert(R.missingAxes(missing,{...snapshot,notes:601}).every(x=>x.grade==='U'));
assert(R.missingAxes({...missing,key:'other'},snapshot).every(x=>x.grade==='U'));
const fixture=fs.readFileSync('tests/maimai-v133.cjs','utf8').replace(' const both=rows.filter',`
 const matching=R.build([['maimai',rows.map(r=>({...r,rankAxes134:[{v:Math.round(r.ds*1000),grade:'B'}]}))]]).ranked;
 assert.equal(matching.filter(x=>x.review).length,16);
 const basic=absent.find(x=>x.key==='xaleid◆scopix|DX|0');
 for(const area of ['jp','intl'])assert.equal(R.missingAxes(basic,basic[area])[0].v,7900);
 console.log('V133 matched 16 charts and both BASIC editions');const both=rows.filter`);
require('child_process').execFileSync(process.execPath,['-e',"const R=(()=>{"+html.slice(html.indexOf('const Rank134='),html.indexOf('const rankSources134='))+"return Rank134})();"+fixture,'v133','mai.json','maimai-intl.json'],{stdio:'inherit'});
const sources=Object.keys(R.anchors).map(g=>[g,JSON.parse(fs.readFileSync(g+'.out')).rows.map(r=>({...r,rankAxes134:r.axes.map((v,i)=>({v,...r.evidence127[i]}))}))]);
const old=R.build(sources,0,'live','all','legacy').ranked,base=new Map(old.map(x=>[x.r,x]));
const data=R.build(sources),a=data.ranked,review=a.filter(x=>x.review);
console.log('matches',review.length,review.filter(x=>x.v!==x.review.original).length);
for(const x of review)console.log(x.r.title,x.r.diff,x.v,base.get(x.r).rank,x.rank,R.value(x));
assert.equal(review.length,23);
for(const x of review){
 assert.equal(x.v,Math.max(x.review.base*1000-49,Math.min(x.review.base*1000+49,Math.round(.9*x.review.original+.1*(x.review.base+x.review.offset)*1000))));
 const wrong={...x.r,count:0};assert(!R.build([[x.g,[wrong]]]).ranked[0].review)
}
for(let i=1;i<5;i++)assert(!R.build(sources,i).ranked.some(x=>x.review));
const counts=new Map(),fmt=v=>v==null?'—':(v/1000).toFixed(3);
let report='# V134.5 순위 검증표\n\nV129 보관 대장에 V134.4와 V134.5를 적용한 비교다. 대장에 빠진 칼레이도 BASIC은 별도 단위 검사로 확인했다. 약어 C·S·F·P는 각각 클리어, 고득점, FC, 최고 달성 상수다. 게임마다 달성 조건이 다르다. 집계 없는 칸은 —로 표시한다.\n';
const ctx={window:{}};vm.runInNewContext(fs.readFileSync('sdvx-data.js','utf8'),ctx);
const stats=JSON.parse(html.match(/const more88=(\{[^\n]+?\});/)[1]);
report+='\n## 통합 상위 30\n\n|이전→현재|게임·곡명·채보|지수|C / S / F / P|수량·평균 밀도|패턴·표본|판정|\n|---|---|---:|---|---|---|---|\n';
for(const x of a.slice(0,30)){
 const r=x.r,s=r.structure,info=[...(s.patterns||[])],axes=r.axes.slice(1).map((v,i)=>r.evidence127[i+1].grade==='U'?'—':fmt(v));
 if(x.review)info.push(x.review.band+' SSS '+x.review.sss+'%');
 if(x.g==='sdvx'){
  const candidates=ctx.window.SDVX_CATALOG.filter(c=>c[0]===r.title&&c[1]===r.diff&&String(c[2]>=100?Math.floor(c[2]/10):c[2])===String(r.level)&&c[7].reduce((a,b)=>a+b,0)===r.count);
  const rec=candidates.length===1&&stats[candidates[0][12]+r.diff];if(rec)info.push('평균 '+rec[0]+' ('+rec[1]+'명)')
 }
 if(s.composition)info.push(Object.entries(s.composition).map(([k,v])=>k+' '+v).join(' '));
 if(s.sections.length)info.push('구간 '+s.sections.map(y=>y.bars+' '+y.rate+'타/초').join(', '));
 const note=x.review?'SSS 보정':x.grade==='C'?'근거 충돌·보류':x.g==='taiko'?'클리어 중심 유지':'기존 서열 유지';
 report+='|'+[base.get(r).rank+'→'+x.rank,x.g+' '+r.title+' '+r.diff,R.value(x),axes.join(' / '),r.count+(s.meanPerSec?' · '+s.meanPerSec+'타/초':''),info.join(' · ')||'—',note].join('|')+'|\n'
}
report+='\n## SSS 공개 통계 대조\n\n마이마이 등가 레이팅 16,500 이상, 츄니즘 B30 17.50 이상이다. 링크는 곡별 CRITLOG 통계다.\n\n|채보|편차|SSS|상수 전→후|순위 전→후|\n|---|---:|---:|---|---|\n';
for(const x of review)report+='|['+x.r.title+' '+x.r.diff+']('+x.review.url+')|'+x.review.offset+'|'+x.review.sss+'%|'+fmt(x.review.original)+'→'+fmt(x.v)+'|'+base.get(x.r).rank+'→'+x.rank+'|\n';
report+='\n## 현행 전체 레벨별 점검\n\n|게임|레벨|평가|제외|C등급|지수 최저~최고|목표 자료 수 C/S/F/P|\n|---|---|---:|---:|---:|---|---|\n';
for(const [g,items] of sources){
 const levels=[...new Set(items.filter(r=>!r.removed).map(r=>r.level))].sort((x,y)=>parseFloat(x)-parseFloat(y)||x.localeCompare(y));
 for(const l of levels){
  const rows=a.filter(x=>x.g===g&&x.r.level===l),excluded=data.unranked.filter(x=>x.g===g&&x.r.level===l);
  assert.equal(rows.length+excluded.length,items.filter(r=>!r.removed&&r.level===l).length);
  assert(rows.every((x,i)=>x.levelRank===i+1));
  const goals=[1,2,3,4].map(i=>rows.filter(x=>x.r.axes[i]&&x.r.evidence127[i].grade!=='U').length);
  report+='|'+[g,l,rows.length,excluded.length,rows.filter(x=>x.grade==='C').length,rows.length?R.value(rows.at(-1))+'~'+R.value(rows[0]):'—',goals.join('/')].join('|')+'|\n';
  counts.set(g+l,rows.length)
 }
}
console.log('levels',counts.size);fs.writeFileSync('docs/V134.5-audit.md',report);

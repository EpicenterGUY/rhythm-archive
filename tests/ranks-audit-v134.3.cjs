const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),html=fs.readFileSync('index.html','utf8');
const R=vm.runInNewContext(html.slice(html.indexOf('const Rank134='),html.indexOf('const rankSources134='))+';Rank134');
const src=Object.keys(R.anchors).map(g=>[g,JSON.parse(fs.readFileSync(g+'.out')).rows.map(r=>({...r,rankAxes134:r.axes.map((v,i)=>({v,...r.evidence127[i]}))}))]);
const rows=R.build(src,0,'live','all',false).ranked,top=rows.slice(0,100),mai=rows.filter(x=>x.g==='maimai'&&['14+','15'].includes(x.r.level));
for(const [g,pts] of Object.entries(R.reference)){
 const a=rows.filter(x=>x.g===g);assert.equal([100,50,10,2,1].map(i=>a[i-1].v).join(),pts.join());
 console.log(g,top.filter(x=>x.g===g).length,a[0].r.title,R.value(a[0]))
}
assert.equal(mai.length,92);
const reverse=R.build(src.slice().reverse().map(([g,a])=>[g,a.slice().reverse()]),0,'live','all',false).ranked;
assert(rows.every((x,i)=>x.r.key===reverse[i].r.key&&x.g===reverse[i].g&&x.ticks===reverse[i].ticks));
for(const x of [...top,...mai]){assert(x.grade!=='U'&&x.v>0);assert.equal(x.index,R.estimate(x.g,x.v));assert(x.rank===1||x.ticks<rows[x.rank-2].ticks)}
console.log('max ticks',Math.max(...rows.map(x=>Math.abs(x.offset))),'top adjusted',top.filter(x=>x.offset).length);
let report='# V134.3 상위권 재현 검증\n\nV129 보관 대장 기준이다. V134.3 화면의 최신 데이터와 차이가 있을 수 있다. 순번 조정은 난이도 근거에 포함하지 않는다.\n';
for(const [title,a] of [['통합 상위 100',top],['마이 14+ 및 15',mai]]){
 report+='\n## '+title+'\n\n|순위|게임|곡명|종류|상수|추정|표시|근거|추가 목표 수|\n|---:|---|---|---|---:|---:|---:|---|---:|\n';
 for(const x of a)report+='|'+[x.rank,x.g,x.r.title.replaceAll('|','&#124;'),[x.r.type,x.r.diff].filter(Boolean).join(' '),x.v/1000,x.index.toFixed(4),R.value(x),x.grade+' '+x.source,x.r.rankAxes134.slice(1).filter(a=>a.v&&a.grade!=='U').length].join('|')+'|\n'
}
fs.writeFileSync('docs/V134.3-top.md',report)

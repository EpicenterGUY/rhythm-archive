const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('index.html','utf8').replace(/  \/\/ V138 MAIMAI[\s\S]*?(?=  \/\/ V135 CHUNITHM)/,'');
const core=html.slice(html.indexOf('const Rank134='),html.indexOf('const rankSources134='));
const engine=s=>vm.runInNewContext(s+';Rank134');
const R=engine(core),prev=engine(core.replace(/  \/\/ V135 CHUNITHM[\s\S]*?  \/\/ V134.5 references/,''));
const sources=Object.keys(R.anchors).map(g=>[g,JSON.parse(fs.readFileSync(g+'.out')).rows.map(r=>({...r,rankAxes134:r.axes.map((v,i)=>({v,...r.evidence127[i]}))}))]);
const before=new Map(prev.build(sources).ranked.map(x=>[x.r,x]));
const all=R.build(sources).ranked,added=all.filter(x=>x.review?.date==='2027-01-01');
assert.equal(added.length,41);
assert.equal(all.length,before.size);
for(const [i,x] of all.entries()){
 if(!added.includes(x))assert.equal(x.v,before.get(x.r).v);
 assert.equal(x.rank,i+1);
}
assert.equal(new Set(all.map(x=>R.value(x))).size,all.length);
assert(all.every(x=>Number(R.value(x))<100));
const mai=all.filter(x=>x.g==='maimai').slice(0,3);
assert.deepEqual(Array.from(mai,x=>x.r.key),['xaleid◆scopix|DX|4','系ぎて|DX|4','pandora paradoxxx|STD|4']);
console.log(mai.map(x=>[x.r.title,x.rank,x.gameRank]));
const fmt=v=>(v/1000).toFixed(3);
for(const x of added){
 const a=before.get(x.r),t=x.review;
 assert.equal(a.v,t.original);
 console.log('|['+x.r.title+' '+x.r.diff+']('+t.url+')|'+t.base+'|'+t.offset+'|'+t.sss+'%|'+fmt(a.v)+' → '+fmt(x.v)+'|'+a.gameRank+' → '+x.gameRank+'|'+a.rank+' → '+x.rank+'|')
}

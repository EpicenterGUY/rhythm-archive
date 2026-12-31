const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('index.html','utf8');
const core=html.slice(html.indexOf('const Rank134='),html.indexOf('const rankSources134='));
const R=vm.runInNewContext(core+';Rank134');
const r=(key,v,grade='B',removed=false,level='15')=>({key,title:key,level,diff:'MAS',removed,rankAxes134:[{v,grade}]});
const source=[['maimai',[r('A',10),r('B',10),r('C',5),r('D',1),r('U',15,'U'),r('deleted',20,'C',true)]],['chuni',[r('E',20),r('F',10),r('G',1)]],['taiko',[r('H',15)]],['sdvx',[r('I',7),r('J',7)]]];
const z=R.build(source),get=k=>z.ranked.find(x=>x.r.key===k);
assert.equal(get('E').percentile,'83.3333');assert.equal(get('G').percentile,'16.6667');
assert.equal(get('A').percentile,'75.0000');assert.notEqual(get('A').rank,get('B').rank);
assert.equal(get('A').gameRank,1);assert.equal(get('B').gameRank,2);assert.equal(get('C').gameRank,3);assert.equal(get('C').levelRank,3);
assert.equal(new Set(z.ranked.map(x=>x.rank)).size,z.ranked.length);
assert.equal(get('H').percentile,'50.0000');
assert.deepEqual(R.build(source.slice().reverse().map(([g,rs])=>[g,rs.slice().reverse()])).ranked.map(x=>x.r.key),z.ranked.map(x=>x.r.key));
assert.equal(R.view(z,{min:100,max:100}).length,0);
assert.equal(z.unranked.length,1);assert.equal(R.build(source,0,'removed').ranked.length,1);
assert.equal(R.build(source,0,'all','trusted').unranked.length,2);
assert.equal(R.build(source,1).ranked.length,0);
assert.equal(R.view(z,{game:"maimai",min:0.034,max:0.036}).length,2);
assert.equal(R.view(z,{game:'maimai',query:'C'})[0].rank,get('C').rank);
assert.equal(R.view(z,{sort:'asc'})[0].ticks,35);assert.equal(R.group(get('A'),2),'0.03');
assert.equal(R.view(z,{unrated:true,min:99,max:100}).length,1);
for(const [g,knots] of Object.entries(R.anchors)){
 knots.slice(1).forEach((k,i)=>assert.equal(R.index134(g,Math.round(k*1000)),R.scale[i+1]));
 let prev=0;
 for(let v=1;v<=22000;v++){
  const x=R.estimate(g,v);assert(x>prev&&x<100);prev=x
 }
 const chart=r('target',13000),single=R.build([[g,[chart]]]).ranked[0];
 const expanded=R.build([[g,[chart,r('low',1000),r('low2',3000)]]]).ranked[0];
 assert.equal(single.ticks,expanded.ticks);assert.notEqual(single.percentile,expanded.percentile);
}
assert.equal(R.index134('maimai',13000),65);
assert.equal(R.index134('maimai',13500).toFixed(4),'70.8333');
assert.equal(R.index134('maimai',14600),88);
for(let n=1;n<=100;n++){
 const src=[['maimai',Array.from({length:n},(_,i)=>r('r'+i,1+Math.floor(i/3)))]],p=R.build(src);
 assert.equal(p.ranked.length,n);
 for(let i=0;i<n;i++){
  const x=p.ranked[i];assert(x.ticks>=0&&x.ticks<1e6);
  assert.equal(x.rank,i+1);assert.equal(x.gameRank,i+1);assert.equal(x.levelRank,i+1);
  if(i)assert(R.cmp(p.ranked[i-1],x)>=0);
 }
}
console.log('V134 exact ranks, unique positions, endpoint, quality, scope, filter invariance, group, 100 population cases PASS');
// Optional pre-exported real audit catalogs (all rows, all five goals).
const files=process.argv.slice(2);
if(files.length){
 const catalogs=files.map(f=>{const d=JSON.parse(fs.readFileSync(f));return [d.game,d.rows.map(r=>({...r,rankAxes134:r.axes.map((v,i)=>({v,...r.evidence127[i]}))}))]});
 const count=catalogs.reduce((n,[,rs])=>n+rs.length,0),before=JSON.stringify(catalogs);let cases=0;
 for(const status of ['live','all','removed'])for(const quality of ['all','trusted'])for(let goal=0;goal<5;goal++){
  const p=R.build(catalogs,goal,status,quality),a=p.ranked;
  assert.equal(a.length+p.unranked.length,catalogs.flatMap(([,rs])=>rs).filter(r=>status==='all'||status==='live'&&!r.removed||status==='removed'&&r.removed).length);
  for(let i=0;i<a.length;i++){
   const x=a[i],prior=a[i-1];assert(x.ticks>=0&&x.ticks<1000000);
   assert.equal(x.ticks,Math.round(x.index*10000)+x.offset);if(i)assert(a[i-1].ticks>x.ticks);assert.equal(x.percentile,(100*x.num/x.den).toFixed(4));
   if(prior){assert(R.cmp(prior,x)>=0);assert.equal(x.rank,i+1)}else assert.equal(x.rank,1);
  }
  for(const key of [x=>x.rank,x=>[x.g,x.gameRank].join('|'),x=>[x.g,x.r.level,x.levelRank].join('|')])assert.equal(new Set(a.map(key)).size,a.length);
  const asc=R.view(p,{sort:'asc'});assert.equal(asc.length,a.length);
  assert(asc.every((x,i)=>!i||R.cmp(asc[i-1],x)<=0));
  if(status==='live'&&quality==='all')console.log('goal',goal,'ranked',a.length,'unranked',p.unranked.length,JSON.stringify(p.coverage));
  cases++;
 }
 assert.equal(JSON.stringify(catalogs),before);
 console.log('Catalog baseline',count,'charts',cases,'scope/goal/quality cases PASS; inputs unchanged');
}

const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('index.html','utf8');
function part(a,b){const i=html.indexOf(a),j=html.indexOf(b,i);assert(i>=0&&j>i,a);return html.slice(i,j)}
const ctx={game:'maimai',basis:false,mai:true,taiko:false,sd:false,signed39:String,compare96:(a,b)=>a.key.localeCompare(b.key)};
vm.createContext(ctx);
vm.runInContext(part('const Rank134=','const rankSources134=')+part('function evidence127(','function eligible127(')+part(' function common49(all){',' // Keep the original tab')+part(' function describeTies(rows){',' function rebuild(){')+
'this.R=Rank134;this.project=rows=>{'+part('  for(const r of rows)r.rankAxes134=r.six88','  const keys=new Set(rows.map(r=>r.key));')+'}',ctx);
const charts=[['xaleid◆scopix|DX|4',2222],['系ぎて|DX|4',1400],['pandora paradoxxx|STD|4',1342]];
let n=0;
for(const x of [null,14.51,15,15.49])for(const t of [null,14.51,15,15.49])for(const p of [null,14.51,15,15.49]){
 const rows=charts.map(([key,count],i)=>({key,ds:15,level:'15',type:key.split('|')[1],diff:'Re:MASTER',dna91:[count],signal:[x,t,p][i]}));
 ctx.common49(rows);
 for(const r of rows)r.six88=[{v:r.fine},null,null,null,null];
 ctx.project(rows);
 const src=[['maimai',rows]],a=ctx.R.build(src).ranked;
 assert.deepEqual(rows.map(r=>r.key),charts.map(r=>r[0]));
 for(const [i,r] of rows.entries()){
  assert.equal(a[i].v,r.fine);assert.equal(a[i].gameRank,r.rank);
  assert.equal(r.review136.original,r.rankAxes134[0].v);
  assert.equal(r.ds,15);
 }
 if(x===null&&t===15.49&&p===null){
  const old=ctx.R.build(src,0,'live','all','legacy').ranked;
  assert.equal(old[0].r.key,charts[1][0]);assert.equal(a[0].r.key,charts[0][0]);
  console.log('Partial statistics: old',old.map(y=>y.v),'new',a.map(y=>y.v))
 }
 n++;
}
console.log(n,'community availability and extreme-value combinations PASS');

const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('index.html','utf8');
const part=(a,b)=>{const i=html.indexOf(a),j=html.indexOf(b,i);assert(i>=0&&j>i,a);return html.slice(i,j)};
const ctx={game:'chuni',basis:true,mai:false,sd:false,taiko:false,signed39:String,window:{}};
const src=part('const Rank134=','const rankSources134=')+part('function evidence127(','function eligible127(')+part('window.ra28=','\n')+'\nconst ra28=window.ra28;'+
 part('const DIFFS=[[\'BAS\'','let chCharts=')+part('const normTitle=s=>','function chIntlState')+
 part('function num(v)','function chRank(')+part('function normalizeChuni(','async function loadChMusic')+
 part('const chEvidence=','window.archiveProviders.chuni={')+
 part(' function addCohortEstimates(',' function compareButton97(')+part(' function describeTies(',' function rebuild(')+
 part(' function common49(',' // Keep the original tab buttons')+';this.entries=wiki130;this.matches=exp130';
vm.runInNewContext(src,ctx);
const calc=c=>ctx.chArchiveValue(c);
for(const [id,[title,diff,notes,ds]] of Object.entries(ctx.entries)){
 const c={id,title,diff,notes,missing:true,edition130:'jp',level:String(Math.floor(ds))+(ds%1>=.5?'+':'')};
 const a=calc(c);
 assert.equal(a.ds,ds);assert.ok(a.url130);assert.equal(a.recovery130.kind,diff==='MAS'?'jpWiki':'wiki');
 for(const invalid of [{edition130:'intl'},{notes:notes+1},{title:title+'!'},{diff:'ADV'},{level:'14+'},{missing:false,ds}]){
  assert.ok(!calc({...c,...invalid}).url130)
 }
}
assert.equal(ctx.matches.size,327);
for(const [id,[title,notes,ds]] of ctx.matches){
 const c={id,title,notes,missing:true,edition130:'jp',diff:'EXP',level:String(Math.floor(ds))+(ds%1>=.5?'+':'')};
 const r=calc(c);
 assert.equal(r.recovery130.kind,'deepMatch',id);
 assert.ok(r.url130.includes('DeepChuni')&&r.support);
 for(const delta of [{title:'other'},{notes:notes+1},{missing:false,ds},{diff:'ADV'},{level:'14'}]){
  assert.notEqual(calc({...c,...delta}).recovery130?.kind,'deepMatch')
 }
}
for(const level of ['1','6','7','7+','8+','9','9+']){
 const r=calc({level,missing:true});assert.equal(r.recovery130.base,parseInt(level)+(level.endsWith('+')?.5:0))
}
assert.equal(calc({level:'10',missing:true}).origin,'unknown');
console.log('V130 identity and level checks passed');
if(process.argv.length>3){
 const sets=process.argv.slice(2,4).map((path,i)=>{
  const missing=[],db=ctx.normalizeChuni(JSON.parse(fs.readFileSync(path)),missing);
  for(const c of missing)c.edition130=i?'intl':'jp';
  return {db,missing}
 });
 const merged=new Map();
 for(const s of sets)for(const c of s.missing)merged.set(c.key,c);
 for(const s of sets)for(const c of s.db)merged.set(c.key,c);
 for(const [edition,list] of [...sets.map(s=>s.db.concat(s.missing)),[...merged.values()]].entries()){
  const rows=list.map(c=>({...c,type:'',dna91:[c.notes],...calc(c)}));
  ctx.common49(rows);
  const stats={};
  for(const r of rows.filter(x=>x.missing)){
   const x=r.recovery130;
   assert.ok(x,r.key);assert.equal(r.fine,Math.round(x.base*1000));
   assert.ok(x.sources.length||x.history,r.key);
   stats[x.kind]=(stats[x.kind]||0)+1
  }
  console.log(rows.length,stats);
  const R=vm.runInNewContext('Rank134',ctx);
  const checked=rows.filter(r=>r.review136&&!r.review136.batch140),newRefs=checked.filter(r=>r.ds<15.7);
  assert.equal(checked.length,[51,47,48][edition]);
  assert.equal(rows.filter(r=>r.ds>=15.3&&R.editionNote('chuni',r)).length,[1,3,3][edition]);
  assert(rows.filter(r=>r.ds>=15.4).every(r=>!!r.review136!==!!R.editionNote('chuni',r)));
  for(const r of checked){
   const t=r.review136;
   assert.equal(t.count,r.notes);assert.equal(t.base,r.ds);
   assert.equal(r.fine,Math.max(r.ds*1000-49,Math.min(r.ds*1000+49,Math.round(.9*t.original+.1*(r.ds*1000)+100*t.offset))));
   for(const patch of [{ds:r.ds+.1},{dna91:[r.notes+1]},{removed:true},{gap:true},{diff:'ADV'}]){
    const x={g:'chuni',r:{...r,...patch},v:t.original,grade:'B'};
    R.review(x,0,true);assert(!x.review)
   }
  }
  for(const r of rows){
   const axis={v:r.review136?.original??r.fine};
   r.rankAxes134=[{...axis,...ctx.evidence127('chuni',r,0,axis)}]
  }
  const ranked=R.build([['chuni',rows]]).ranked;
  assert.equal(ranked.filter(x=>x.review&&!x.review.batch140).length,checked.length);
  for(const x of ranked)assert.equal(x.v,x.r.fine,x.r.key);
  console.log('reviewed, added, changed, ranked',checked.length,newRefs.length,newRefs.filter(r=>r.fine!==r.review136.original).length,ranked.length);
  if(edition===2&&process.argv[4])fs.writeFileSync(process.argv[4],JSON.stringify(rows))
 }
}

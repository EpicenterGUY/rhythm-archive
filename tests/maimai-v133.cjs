const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('index.html','utf8');
function part(a,b){const i=html.indexOf(a),j=html.indexOf(b,i);assert(i>=0&&j>i,a);return html.slice(i,j)}
const ctx={window:{archiveProviders:{maimai:{}}},communityStats:new Map(),scores:new Map(),notes:new Map(),noteDNA91:n=>[n],youtubeUrl:()=>'',renderTable(){},renderRanking(){},STORAGE_COMMUNITY:'test',localStorage:{setItem(){}},console};
vm.createContext(ctx);
vm.runInContext(part('window.ra28=','\n')+';const ra28=window.ra28;'+part('  const DIFF =','  let charts =')+
 part('  function normTitle(s)','  function regionTagHTML')+part('  function adjustedFit','  function communityDeltaLabel')+
 part('  function normType(','  const RATING_COEFF')+part('  function normalizeOtoge','  function saveScores')+
 part('  function scoreFor(c)','  function rankOf(a)')+part('  async function loadCommunity','  async function loadMusic')+
 'this.provider={'+part('rows:(list=charts)=>{','  loadCache();refreshDynamicFilters()'),ctx);
const {adjustedFit,communityRate,communityFor,keyOf,chartKey133,normalizeOtoge,join133,provider,resolveImport133}=ctx;
const stat={cnt:100,cn:14,total:1000,fitDiff:15,dist:[...Array(13).fill(0),100],fcDist:[20,40,25,10,5]};
const c={title:'fixture',ds:14,type:'DX',idx:3,regionStatus:'intl',note:{total:1000}};
assert.equal(adjustedFit(c,stat),14.25);
assert.equal(communityRate(stat,'sssp'),100);
assert.equal(communityRate(stat,'fc'),80);
assert.equal(communityRate(stat,'ap'),15);
for(const bad of [[],[1,2,3,4,5],[-1,1,0,0,100]])assert.equal(communityRate({...stat,fcDist:bad},'fc'),null);
for(const direct125 of [false,true]){
 const k=keyOf(c.title,c.type,c.idx);
 ctx.communityStats.set(k,{...stat,direct125});
 assert.equal(communityFor(c).cnt,100);
 assert.equal(ctx.fit133({...c,chartNote106:c.note,note:{goal:true}}),14.25);
 for(const delta of [{regionStatus:'upcoming'},{regionStatus:'jp-only'},{ds:14.1},{note:{total:999}}])assert.equal(communityFor({...c,...delta}),null);
 for(const cnt of [29,Infinity,30.1])assert.equal(adjustedFit(c,{...stat,cnt}),null);
}
assert.equal(ctx.intlDateState('20990101',true),'upcoming');
assert.equal(ctx.intlDateState('2020-01-01',true),'intl');
async function run(){
 const mock=title=>({title,charts:[{type:'dx',difficulty:3,regions:{intl:{},cn:{internalLevel:14}},noteCounts:{total:1000},fitDiffDF:stat}]});
 ctx.fetchCommunity125=async()=>({musics:[mock('fixture'),mock('fixture'),mock('valid')]});
 await ctx.loadCommunity(false);
 assert.equal(communityFor(c),null);assert.equal(communityFor({...c,title:'valid'}).cnt,100);
 if(!process.argv[3])return;
 const missing=[[],[]];
 const [jp,intl]=process.argv.slice(2,4).map((p,i)=>normalizeOtoge(JSON.parse(fs.readFileSync(p)),missing[i]));
 const absent=ctx.missing133(...missing);
 console.log('unrated JP, INTL, combined',missing[0].length,missing[1].length,absent.length);
 assert.equal(absent.length,13);assert.equal(missing[0].length,9);
 const merged=join133(jp,intl);
 ctx.window.archiveProviders.maimai.editions={jp,intl};
 const rows=provider.rows(merged);
 assert.equal(new Set(rows.map(r=>r.key)).size,merged.length);
 const both=rows.filter(r=>r.edition133.jp&&r.edition133.intl);
 const diff=both.filter(r=>r.edition133.dsDiff);
 console.log({jp:jp.length,intl:intl.length,merged:rows.length,both:both.length,delta:diff.length,levels:both.filter(r=>r.edition133.levelDiff).length,notes:both.filter(r=>r.edition133.notesDiff).length});
 for(const r of rows)assert.equal(r.ds,(r.edition133.intl||r.edition133.jp).ds);
 assert.equal(rows.length,6551);assert.equal(both.length,6270);assert.equal(diff.length,651);
 assert.equal(rows.filter(r=>r.history133?.adjusted!=null).length,74);
 assert.equal(provider.rows(jp).filter(r=>r.history133?.adjusted!=null).length,0);
 assert.equal(both.filter(r=>r.edition133.notesDiff).length,0);
 const links=merged.filter(c=>c.title==='Link'&&c.idx===3);
 assert.equal(links.length,2);assert.notEqual(chartKey133(links[0]),chartKey133(links[1]));
 assert.equal(resolveImport133(links,{}),null);
 for(const c of links){
  assert.equal(resolveImport133(links,{genre:c.genre}),c);
  assert.equal(ctx.normalizeStoredScore({...c,achievements:99}).version,c.version);
 }
 ctx.scores.set('link|STD|3',{achievements:99});
 assert.equal(ctx.scoreFor(links.find(c=>c.note.total===613)).achievements,99);
 assert.equal(ctx.scoreFor(links.find(c=>c.note.total===308)),undefined);
 const refs=ctx.window.ra28.mai;
 for(const list of [jp,intl,merged]){
  let valid=0,blocked=0;
  ctx.communityStats.clear();
  for(const c of list){
   const ref=refs[[c.title,c.type,c.idx,c.note.total].join('|')];if(!ref)continue;
   ctx.communityStats.set(keyOf(c.title,c.type,c.idx),{cn:ref[0],fitDiff:ref[1],cnt:ref[2],total:c.note.total});
   if(communityFor(c)){valid++;assert.equal(c.ds,ref[0])}else blocked++;
  }
  assert.equal(valid,list===jp?0:74);assert.equal(valid+blocked,74);console.log('archived sample checks',valid,blocked)
 }
 const guides=vm.runInNewContext(part('const terms107=','function match107(g,c)')+';mai115');
 for(const key of ['System “Z”|STD4','おべんきょうたいむ|DX3',"Outlaw's Lullaby|STD3"]){
  const c=merged.find(c=>c.title+'|'+c.type+c.idx===key);
  assert.equal(c.note.total,guides[key].count);assert.equal(c.level,guides[key].level);assert.ok(guides[key].sections);
 }
}
run().catch(e=>{console.error(e);process.exitCode=1});

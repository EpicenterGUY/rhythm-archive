const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2]||'index.html','utf8');
const part=(a,b)=>{const i=html.indexOf(a),j=html.indexOf(b,i);assert(i>=0&&j>i,a);return html.slice(i,j)};
const ctx={};ctx.window=ctx;
vm.runInNewContext(fs.readFileSync('sdvx-data.js','utf8'),ctx);
const src=['ra35','ra31','ra28','ra27'].map(x=>part('window.'+x+'=','\n').split('</script>')[0]).join('\n')+'\n'+part('function comparison28(','window.ra27=')+
`const meta=SDVX_META,catalog=new Map(),byBase=new Map(),aliasKeys=new Map(),key=(t,d)=>t+'|'+d,compact=String,hangul=String;
const source=c=>catalog.get(c.key),playable=c=>!c.removed&&!c.orphan;
`+part('const wordsById=new Map()', 'function resolve(r)')+part('function tierInfo(c,mode)','function sortValue(c,m)')+part('const ranks={15:', 'const feels=')+part('function band(c,mode)','function describe(c,m)')+part('const puc131=', 'function detailText(c)')+part('function estimate16(c,', 'const personalNumber=')+
';this.rows=bridgePool.map(c=>[c,overview.get(c.key),source(c)]);';
try{vm.runInNewContext(src,ctx)}catch(e){console.error(e.message,e.stack.split('\n').filter(x=>x.includes('at ')).slice(0,3));process.exit(1)}
const rows=ctx.rows.filter(([c])=>c.level===16);
const lvl=ctx.rows.filter(([c])=>c.level===15);
assert.equal(lvl.length,568);
assert.equal(lvl.filter(([,b,a])=>a.clear).length,183);
assert.equal(lvl.filter(([,b,a])=>a.cell).length,11);
ctx.sd=true;ctx.mai=ctx.taiko=false;ctx.db=new Map();
vm.runInNewContext(part('function valid89(a)','function attachStats87(')+part(' function calculate109(all,personal',' function editor89(')+part('const evidenceText127=','function match107(g,c)')+
 'this.project=(c,b)=>({uid:c.sid+c.diff,fit:b.fit,fine:Math.round(b.lo*1000),'+part('goals88:!c.removed','from127:b?.from')+'});',ctx);
const group=lvl.map(([c,b])=>ctx.project(c,b)).filter(r=>r.median132);
assert.equal(group.length,365);
assert.equal(group.filter(r=>r.unseen132).length,272);
ctx.db.set(group[0].uid,{goals89:[15432,null,null,null]});
ctx.calculate109([group[0]],false,true);
assert.ok(group[0].six88[1].mine);assert.equal(group[0].six88[1].v,15432);
for(const r of group){
 ctx.calculate109([r],false,false);
 assert.equal(r.fine%50,0);
 assert.equal(r.six88[1].v,15250);
 assert.equal(ctx.evidence127('sdvx',r,1,r.six88[1]).grade,'U');
 assert.equal(ctx.evidence127('sdvx',r,0,r.six88[0]).grade,'C');
}
const guides=vm.runInNewContext(part('const terms107=','function match107(g,c)')+';sd114');
for(const id of ['01010EXH','01128EXH']){
 const [c,b,a]=lvl.find(([c])=>c.sid+c.diff===id);
 assert.equal(guides[id].title,c.title);assert.equal(guides[id].count,a.counts.reduce((x,y)=>x+y));
 assert.equal(guides[id].level,c.level);assert.equal(guides[id].sections.length,2);
}
console.log('V132 Lv15 labels, projections, overrides and guides passed');

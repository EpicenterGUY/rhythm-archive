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
console.log(ctx.rows.length,rows.length,rows.filter(([,b])=>b.from==='model').length);
if(process.argv[3])fs.writeFileSync(process.argv[3],JSON.stringify(rows.map(([c,b,a])=>[c.sid+c.diff,b.from,b.base,b.lo,a.pt,a.clear,c.title])));
assert.equal(ctx.rows.length,8741);
assert.equal(rows.length,767);
assert.equal(rows.filter(([,b])=>b.puc131).length,761);
const estimated=rows.filter(([,b])=>b.step131);
assert.equal(estimated.length,216);
for(const [c,b,a] of estimated){
 assert.equal(b.from,'model');assert.equal(b.lo,b.base);assert.ok(!a.clear&&!a.conflict);
 assert.ok(b.lo>=16.2&&b.lo<=16.8&&Number.isInteger(Math.round(b.lo*1000)/50));
 for(const change of [{title:'other'},{level:15},{removed:true}])assert.ok(!ctx.check131({...c,...change}));
 assert.equal(b.puc131.tier,a.pt);
}
assert.ok(rows.find(([c])=>c.sid==='07135')[1].puc131.url.includes('history'));
const [c,b]=estimated[0];
ctx.c=c;ctx.b=b;
ctx.sd=true;ctx.taiko=false;ctx.mai=false;
ctx.db=new Map([['a',{goals89:[16123,null,null,null]}]]);
vm.runInNewContext(part('function valid89(a)','function attachStats87(')+part(' function calculate109(all,personal',' function editor89(')+part('const evidenceText127=','function match107(g,c)')+
 'this.r={uid:"a",step131:true,fine:Math.round(b.lo*1000),'+part('goals88:!c.removed','from127:b?.from')+'};',ctx);
const {r,calculate109,evidence127}=ctx;
calculate109([r],false,true);
assert.equal(r.six88[1].v,16123);assert.ok(r.six88[1].mine);
calculate109([r],false,false);
assert.equal(r.six88[1].v,r.fine);assert.equal(evidence127('sdvx',r,1,r.six88[1]).grade,'C');
assert.equal(r.six88[4].v,Math.round(Number(b.puc131.tier)*1000));
console.log('V131 PUC identity, estimate, personal override and audit checks passed');

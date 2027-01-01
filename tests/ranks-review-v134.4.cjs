const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),html=fs.readFileSync('index.html','utf8');
const R=vm.runInNewContext(html.slice(html.indexOf('const Rank134='),html.indexOf('const rankSources134='))+';Rank134');
const r={key:'xaleid◆scopix|DX|4',title:'Xaleid◆scopiX',type:'DX',level:'15',diff:'Re:MASTER',ds:15,dna91:[2222],rankAxes134:Array(5).fill({v:15000,grade:'B'})};
const read=(patch={},goal=0,adjust=true)=>R.build([['maimai',[{...r,...patch}]]],goal,'all','all',adjust).ranked[0];
assert.equal(read().v,15020);
assert.equal(read({},0,false).v,15000);
for(const patch of [{removed:true},{dna91:[2221]},{ds:14.9},{type:'STD'},{diff:'MASTER'},{key:'other'},{gap:true},{level:'14+'}])assert(!read(patch).review);
for(let i=1;i<=4;i++)assert(!read({},i).review);
assert.equal(read({rankAxes134:[{v:15040,grade:'B'}]},0,'legacy').v,15049);
if(process.argv.includes('--catalog')){
 const v133=fs.readFileSync('tests/maimai-v133.cjs','utf8');
 const run=v133.replace(' const both=rows.filter',` const checked=R.build([['maimai',rows.map(r=>({...r,rankAxes134:[{v:Math.round(r.ds*1000),grade:'B'}]}))]],0,'live','all','legacy').ranked;
 assert.equal(checked.filter(x=>x.review).length,3); console.log('V133 provider matched all three');const both=rows.filter`);
 require('child_process').execFileSync(process.execPath,['-e',"const R=(()=>{"+html.slice(html.indexOf('const Rank134='),html.indexOf('const rankSources134='))+"return Rank134})();"+run,'v133','mai.json','maimai-intl.json'],{stdio:'inherit'});
 const src=Object.keys(R.anchors).map(g=>[g,JSON.parse(fs.readFileSync(g+'.out')).rows.map(r=>({...r,rankAxes134:r.axes.map((v,i)=>({v,...r.evidence127[i]}))}))]);
 const old=R.build(src,0,'live','all',false).ranked,rows=R.build(src,0,'live','all','legacy').ranked;
 const base=new Map(old.map(x=>[x.r,x]));
 assert.equal(rows.filter(x=>x.review).length,3);
 assert.deepEqual(Array.from(rows.filter(x=>x.review),x=>x.v),[15020,15000,14980]);
 for(const x of rows){
  const a=base.get(x.r);
  if(!x.review)assert.equal(a.v,x.v);
  if(x.review)console.log(x.r.title,a.rank,x.rank,x.v,R.value(x));
 }
}
console.log('V134.4 review guards PASS');

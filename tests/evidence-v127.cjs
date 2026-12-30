const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync('index.html','utf8'),ctx={};
const code=html.slice(html.indexOf('const evidenceText127='),html.indexOf('function match107(g,c)'));
vm.runInNewContext(code,ctx);
const {eligible127,evidence127}=ctx;
const x={v:15220};
const grade=(g,r,i=0,a=x)=>evidence127(g,r,i,a).grade;
for(const game of ['maimai','sdvx','taiko','chuni']){
 for(let i=0;i<5;i++){
  assert.equal(grade(game,{},i,null),'U');
  assert.equal(grade(game,{},i,{...x,mine:true}),'U');
 }
 for(const flag of ['removed','approx','gap','conflict97']){
  assert.equal(eligible127(game,{fine:x.v,[flag]:true}),false)
 }
}
assert.equal(grade('sdvx',{fit:true},1),'C');
assert.equal(grade('sdvx',{state127:'agree'}),'A');
assert.equal(grade('sdvx',{gap:true},2),'B');
assert.equal(eligible127('sdvx',{fine:x.v,fit:true}),false);
assert.equal(grade('taiko',{grade88:'B',gap90:{d:0.25}}),'A');
assert.equal(grade('taiko',{grade88:'B',gap90:{d:0.25}},3),'B');
assert.equal(grade('taiko',{center127:true}),'U');
assert.equal(grade('chuni',{origin:'rule'}),'C');
assert.equal(grade('chuni',{origin:'db'}),'B');
assert.equal(grade('maimai',{sample88:{cnt:299}},1),'C');
assert.equal(grade('maimai',{sample88:{cnt:300}},1),'B');
console.log('V127 evidence checks passed');

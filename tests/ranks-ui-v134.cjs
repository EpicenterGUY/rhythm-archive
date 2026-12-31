const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium}=require('playwright');
(async()=>{
const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--no-sandbox']});
try{
const p=await b.newPage({serviceWorkers:'block',viewport:{width:380,height:810}}),errors=[];
p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='warning'&&m.text().includes('V134'))errors.push(m.text())});
await p.route('**/*',r=>{
 const u=new URL(r.request().url()),a=u.pathname;
 if(u.hostname==='test.local'&&a==='/')return r.fulfill({contentType:'text/html',body:fs.readFileSync('index.html','utf8').replace('// END V134 rank engine','window.test134={Rank134,rankSources134};')});
 if(['score-tools.js','sdvx-data.js'].includes(a.slice(1)))return r.fulfill({path:a.slice(1)});
 const f=a.endsWith('database.json')?'taiko':a.includes('music-ex')?(a.includes('maimai')?a.includes('intl')?'maimai-intl':'mai':'chunithm'+(a.includes('intl')?'-intl':'')):'';
 if(f)return r.fulfill({path:f+'.json',headers:{'Access-Control-Allow-Origin':'*'}});
 return r.abort()
});
await p.goto('https://test.local/');await p.waitForFunction(()=>Object.values(archiveProviders).length===4&&Object.values(archiveProviders).every(a=>a.catalog().length>0));
await p.waitForTimeout(2000);
const result=await p.evaluate(()=>{
 const {Rank134:R,rankSources134:S}=test134,out={};
 for(const area of ['','jp','intl','kr']){
  const sources=[...S].map(([g,f])=>[g,f(area)]).filter(([,s])=>s).map(([g,s])=>[g,s.rows]);
  out[area||'all']={};
  for(let goal=0;goal<5;goal++){
   const z=R.build(sources,goal,'live'),a=z.ranked;
   for(let i=0;i<a.length;i++){
    const x=a[i];if(x.ticks<0||x.ticks>=1e6||i&&R.cmp(a[i-1],x)<0||i&&a[i-1].ticks<=x.ticks||x.rank!==i+1)throw Error('rank invariant');
   }
   out[area||'all'][goal]={ranked:a.length,excluded:z.unranked.length,coverage:z.coverage};
  }
 }return out
});console.log(JSON.stringify(result));
const snap=()=>p.evaluate(()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k!=='rhythm-hub:last-game').sort().map(k=>[k,localStorage.getItem(k)])));
const before=await snap();
await p.locator('.games48').selectOption('ranks');
const dlg=p.locator('.ranks134');await dlg.locator('.row134').first().waitFor({timeout:60000});
assert.match(await dlg.locator('.rankNum134 b').first().innerText(),/^\d+\.\d{4}$/);
assert.equal(await p.locator('dialog[open]').count(),0);await dlg.getByText('필터 · 정렬',{exact:true}).click();await dlg.getByLabel('최소 지수',{exact:true}).fill('90');await dlg.getByLabel('최대 지수',{exact:true}).fill('95');
for(const t of await dlg.locator('.rankNum134 b').allTextContents())assert(+t>=90&&+t<=95);
await dlg.getByLabel('정렬',{exact:true}).selectOption('asc');
const vals=(await dlg.locator('.rankNum134 b').allTextContents()).map(Number);assert(vals.every((v,i)=>!i||v>=vals[i-1]));
await dlg.getByLabel('지수 묶음',{exact:true}).selectOption('2');assert(await dlg.locator('.group134').count()>0);
const wait=p.waitForEvent('download');await dlg.getByRole('button',{name:'현재 결과 CSV'}).click();const dl=await wait;assert.equal(dl.suggestedFilename(),'rhythm-ranks-v134.3.csv');
assert.match(fs.readFileSync(await dl.path(),'utf8'),/난이도 지수/);
await dlg.getByLabel('최소 지수',{exact:true}).fill('99');assert.match(await dlg.locator('[aria-live]').innerText(),/최소/);
await dlg.getByRole('button',{name:'필터 초기화'}).click();await dlg.locator('.row134').first().waitFor({timeout:60000});
await dlg.getByLabel('평가 상태',{exact:true}).selectOption('unrated');assert.match(await dlg.locator('.rankNum134 b').first().innerText(),/—/);
await p.locator('.games48').selectOption('home');
assert.deepEqual(await snap(),before,'localStorage must not change by rank browsing');
assert.deepEqual(errors,[]);
console.log('V134 browser: four games, editions, five axes, filter, reverse, grouping, download and localStorage unchanged PASS');
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

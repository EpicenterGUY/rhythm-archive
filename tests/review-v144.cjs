const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const catalog=require('./catalog-v136.cjs'),html=fs.readFileSync('index.html','utf8');
function part(a,b){
 const i=html.indexOf(a),j=html.indexOf(b,i);
 assert(i>=0&&j>i,a);return html.slice(i,j)
}
const ctx={level:{},mine120:false,prepare88(){},axis104:0};
vm.runInNewContext(part('function evidence127(','function match107(')+
 part(' const value104=r=>',' function cover104(')+part(' function pending139(',' function toolbar138('),ctx);
vm.runInNewContext(part('const sources142=', 'function attachStats87('),ctx);
const table=(h,rows)=>[h,h.map(()=> '---'),...rows].map(r=>'| '+r.map(x=>String(x).replaceAll('|','\\|')).join(' | ')+' |').join('\n');
const count=(rows,fn)=>rows.filter(fn).length;
vm.runInNewContext(part('const names106=', 'function profile106('),ctx);
function screen(rows){
 const node=(tag,cls='',text='')=>({tag,cls,text,children:[],style:{},dataset:{},classList:{toggle(){},add(){}},setAttribute(k,v){this[k]=v},append(...a){this.children.push(...a)},add(x){this.append(x)},replaceChildren(...a){this.children=a},insertAdjacentHTML(){},scrollIntoView(){}});
 const board=node('div'),allNodes=(x=board)=>[x,...(x.children||[]).flatMap(allNodes)],get=cls=>allNodes().find(x=>x.cls===cls);
 const ui={...ctx,names106:vm.runInContext('names106',ctx),board103:board,shown:rows,level:{value:'=9+'},document:{documentElement:{lang:'ko'}},el:node,button:t=>node('button','',t),enabled46:()=>false,fold:t=>node('details','',t),Option:class{},setOptions106(){},compare106:()=>0,bandSort106:'rank',tags106:()=>'',dim106:()=>-1,pattern107:{value:''},q:{value:''},localStorage:{getItem(){}}};
 vm.runInNewContext(part(' const names103=', ' function build120(')+part(' const value104=r=>',' function setMode103('),ui);
 ui.draw103();
 assert.equal(get('legend103').children.length,1);
 assert.equal(get('head103').children[0].text,'동일 상수');
 const picks=()=>get('tools138').children;
 assert.equal(picks().length,8);
 for(let i=0;i<7;i++){
  const n=rows.filter(r=>ctx.focus144(r,i)).length;
  assert.equal(picks()[i+1].disabled,n===0);
  if(!n)continue;
  picks()[i+1].onclick();
  assert.equal(get('head103').children[2].text,n+'채보');
  assert.equal(picks()[i+1]['aria-pressed'],'true')
 }
 picks()[0].onclick();assert.equal(get('head103').children[2].text,rows.length+'채보');
 picks()[1].onclick();ui.level.value='=8';ui.shown=ctx.all.filter(r=>r.level==='8');
 ui.document.documentElement.lang='ja';ui.draw103();
 assert.equal(picks()[0]['aria-pressed'],'true');
 assert.equal(get('head103').children[0].text,'同一定数')
}
async function test(){
 const {R,sources,byArea}=await catalog(),summary=[],levels=[],refs=[];
 for(const area of ['','jp','intl']){
  const data=area?byArea(area):sources;
  const live=g=>data.find(a=>a[0]===g)[1].filter(r=>!r.noDetail134&&!r.removed);
  const rows=live('maimai'),fresh=rows.filter(r=>r.review136?.batch144);
  const same=count(rows,r=>r.fine===13700),changed=count(fresh,r=>r.fine!==13700);
  assert(fresh.length);
  if(!area){assert.equal(fresh.length,95);assert.equal(changed,73);assert.equal(same,42)}
  for(const r of fresh){
   const t=r.review136;
   assert.equal(t.original,13700);assert.equal(r.fine,13700+Math.round(40*t.offset));
   for(const patch of [{gap:true},{missing:true},{removed:true},{type:'X'},{ds:13.6},{dna91:[1]},{diff:'BASIC'}]){
    const x={r:{...r,...patch},v:13700,g:'maimai',grade:'B'};R.review(x,0,true);assert(!x.review)
   }
   for(const [v,goal] of [[13701,0],[13700,2]]){
    const x={r,v,g:'maimai',grade:'B'};R.review(x,goal,true);assert(!x.review)
   }
   if(!area)refs.push([r.title,r.type,r.diff,t.count,t.date,'['+t.offset.toFixed(1)+']('+t.url+')',(r.fine/1000).toFixed(3)])
  }
  const all=live('chuni');
  Object.assign(ctx,{game:'chuni',all,mai:false,taiko:false,sd:false});
  let total=0;
  for(const lv of ['1','2','3','4','5','6','7','7+','8','8+','9','9+']){
   ctx.level.value='='+lv;
   const list=all.filter(r=>r.level===lv),s=ctx.scale104();
   assert(s.bands.single144&&list.every(r=>s.grade(r)===4));assert.equal(s.bands.split.size,0);
   total+=list.length;
   ctx.focus144=ctx.practiceFilter144(list);
   assert(list.every(r=>!r.metrics110));
   const hits=Array.from({length:7},(_,i)=>count(list,r=>ctx.focus144(r,i)));
   assert(hits[0]>0&&hits[6]>0&&hits.every(n=>n<list.length));
   levels.push([area||'통합',lv,list.length,...hits]);
   if(!area&&lv==='9+')screen(list)
  }
  if(!area)assert.equal(total,4205);
  summary.push([area||'통합',same+changed,fresh.length,changed,same,total])
 }
 console.log(summary);
 if(process.argv.includes('--write'))fs.writeFileSync('docs/V144-audit.md',[
 '# V144 판본별 검증','마이마이 13.700과 츄니즘 1~9+ 현행 채보 기준이다.',
 table(['판본','13.700 이전','통계 일치','상수 변경','13.700 잔여','츄니즘 동일 상수 표시'],summary),
 '## 츄니즘 연습 항목','여러 항목에 해당하는 채보가 있어 각 열의 합은 전체와 다르다.',
 table(['판본','레벨','전체','NOTES','TAP','HOLD','SLIDE','AIR','FLICK','BPM'],levels),
 '## 마이마이 통합판 검토 기록','편차를 누르면 CRITLOG 곡 페이지가 열린다. 통계는 이후 바뀔 수 있다.',
 table(['곡','종류','난이도','노트','통계일','편차','종합 추정'],refs)
 ].join('\n\n')+'\n')
}
test().catch(e=>{console.error(e);process.exitCode=1})

const assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto');
const catalog=require('./catalog-v136.cjs');
const level=x=>parseInt(x.r.level)+(String(x.r.level).endsWith('+')?.5:0);
const count=(a,f)=>a.filter(f).length;
const group=(a,key)=>{
 const m=new Map();
 for(const x of a){const k=key(x);if(!m.has(k))m.set(k,[]);m.get(k).push(x)}
 return m
};
const fmt=v=>(v/1000).toFixed(3);
const median=a=>(a[Math.floor((a.length-1)/2)].v+a[Math.floor(a.length/2)].v)/2;
const conflict=x=>x.source==='conflict';
const weak=x=>x.grade==='C';
const edition=x=>!!(x.r.edition133?.dsDiff||x.r.edition133?.levelDiff||x.r.edition133?.notesDiff);
const names={maimai:'마이',chuni:'츄니',sdvx:'사볼',taiko:'태고'};
const sections={maimai:[10,13,15],chuni:[10,13,16],sdvx:[10,16,20],taiko:[5,8,11]};
const band=x=>['하위','중반','후반','최상'][sections[x.g].filter(v=>level(x)>=v).length];
const table=rows=>rows.map(r=>'|'+r.map(v=>String(v).replaceAll('|','\\|').replace(/[\r\n]/g,' ')).join('|')+'|').join('\n');
const summarize=(a,k)=>[k,a.length,count(a,weak),count(a,conflict),count(a,edition),count(a,x=>x.same>1),Math.max(...a.map(x=>x.same)),count(a,x=>x.cross)];
async function audit(){
 const {R,sources}=await catalog();
 const snapshot=()=>crypto.createHash('sha256').update(JSON.stringify(sources)).digest('hex');
 const before=snapshot(),{ranked,unranked,coverage}=R.build(sources);
 assert.deepEqual(Array.from(coverage,x=>[x.ranked,x.unranked]),[[6552,12],[7074,0],[8741,0],[5589,19]]);
 assert.equal(count(ranked,x=>x.review&&!x.review.batch138&&!x.review.batch139&&!x.review.batch140),64);
 assert.equal(count(ranked,x=>x.review?.batch138),61);
 const boundaries=[],ties=[],levels=[],bands=[],flags=[],axes=[];
 for(let i=0;i<5;i++){
  const {ranked:a,unranked:u}=R.build(sources,i);
  assert.equal(a.length+u.length,27987);
  const seen=new Map();
  for(const [j,x] of a.entries()){
   assert.equal(x.rank,j+1);assert(x.ticks>=0&&x.ticks<1000000);
   if(j)assert(x.ticks<a[j-1].ticks&&x.index<=a[j-1].index);
   for(const [k,pos] of [[x.g,x.gameRank],[x.g+'|'+x.r.level,x.levelRank]]){
    seen.set(k,(seen.get(k)||0)+1);assert.equal(pos,seen.get(k))
   }
  }
  axes.push([['종합','클리어','고득점','FC','최고 달성'][i],...sources.map(([g])=>count(a,x=>x.g===g))])
 }
 for(const [g] of sources){
  const a=ranked.filter(x=>x.g===g),u=unranked.filter(x=>x.g===g);
  const buckets=[...group(a,level)].sort(([x],[y])=>x-y);
  assert(u.every(x=>buckets.some(([l])=>l===level(x))));
  for(const [i,[l,b]] of buckets.entries()){
   for(const same of group(b,x=>x.v).values())for(const x of same)x.same=same.length;
   // Restrict the comparison to the same live membership and the same constant.
   const groups=[...group(b,x=>x.v).values()].sort((a,b)=>b.length-a.length);
   let moved=0,largest=0;
   for(const peers of groups){
    if(peers.length<2||peers.some(x=>!x.r.rank||x.r.fine!==x.v))continue;
    const prior=new Map([...peers].sort((x,y)=>x.r.rank-y.r.rank).map((x,j)=>[x,j]));
    peers.forEach((x,j)=>{
     if(j!==prior.get(x))moved++;
     largest=Math.max(largest,Math.abs(j-prior.get(x)))
    })
   }
   const lead=groups[0],first=lead[0];
   ties.push([names[g]+' '+first.r.level,fmt(first.v),lead.length,first.levelRank+'~'+lead.at(-1).levelRank,moved,largest]);
   const lower=buckets[i-1]?.[1],higher=buckets[i+1]?.[1];
   if(higher){
    let pairs=0,n=0;
    for(const x of b){
     const wins=count(higher,y=>x.v>y.v);
     pairs+=wins;if(wins)n++
    }
    const top=b[0],last=higher.at(-1);
    const describe=x=>x.r.title+' '+x.r.diff+' '+fmt(x.v);
    boundaries.push([names[g]+' '+top.r.level+' → '+last.r.level,n,pairs,b.length*higher.length,(100*pairs/b.length/higher.length).toFixed(3)+'%',pairs?describe(top):'—',pairs?describe(last):'—'])
   }
   for(const x of b){
    x.cross=higher&&x.v>median(higher)?'위 중앙값 초과':lower&&x.v<median(lower)?'아래 중앙값 미만':'';
    if(x.cross||conflict(x)||edition(x)||R.editionNote(g,x.r))flags.push(x)
   }
   levels.push([...summarize(b,names[g]+' '+b[0].r.level),count(u,x=>level(x)===l),fmt(median(b))])
  }
  for(const [k,b] of group(a,band))bands.push(summarize(b,names[g]+' '+k));
  console.log(g,summarize(a,'전체'),Object.fromEntries([...group(a,x=>x.source)].map(([k,b])=>[k,b.length])))
 }
 assert.equal(levels.length,78);assert.equal(boundaries.length,74);assert.equal(snapshot(),before);
 assert.equal(flags.length,879);
 assert.equal(count(ranked,conflict),289);
 assert.equal(count(ranked,x=>x.cross),1);
 assert.equal(ranked.find(x=>x.cross).r.key,'HECATONCHEIR|EXP');
 const unified=typeof R.external137==='function';
 if(unified)assert(ties.every(t=>t[4]===0&&t[5]===0),'game and overall tie order must agree');
 assert.deepEqual(ties.find(r=>r[0]==='마이 13+').slice(1),['13.700',120,'258~377',0,0]);
 assert.deepEqual(ties.find(r=>r[0]==='사볼 15').slice(1),['15.280',73,'243~315',...(unified?[0,0]:[360,209])]);
 const header=['범위','평가','C','충돌','판본차','같은 값','최대 묶음','경계'];
 const grid=(h,a)=>table([h,h.map(()=> '---'),...a]);
 const row=x=>[names[x.g],x.r.level,x.r.title,x.r.type+' '+x.r.diff,x.gameRank,x.levelRank,fmt(x.v),x.grade,x.source,x.cross||'—',x.same,R.editionNote(x.g,x.r)||(edition(x)?['jp','intl'].map(k=>k+' '+x.r.edition133[k].level+' ('+x.r.edition133[k].ds+')').join(' / '):'—'),x.r.reason||''];
 console.log('flags',flags.length,'excluded',unranked.length);
 if(unified&&process.argv.includes('--write')&&!ranked.some(x=>x.review?.batch138)){
  fs.writeFileSync('docs/V137-order.md','# V137 동일 상수 비교\n\n[검사 기준](V137.md)\n\n'+grid(['레벨','최대 묶음 상수','크기','순위 구간','순번 차이 수','최대 이동'],ties)+'\n');
  return
 }
 if(!unified&&process.argv.includes('--write')){
  const out=['# V136 전 레벨 감사 결과','[검사 기준과 해석](V136.md)','## 구간별 결과',grid(header,bands),'## 목표별 평가 수',grid(['목표',...Object.values(names)],axes),'## 레벨별 결과',grid([...header,'미평가','중앙값'],levels),'## 인접 레벨 비교',grid(['경계','앞선 채보','역전 쌍','전체 쌍','비율','아래 레벨 최고','위 레벨 최저'],boundaries),'## 동일 상수 안에서의 순번 비교',grid(['레벨','최대 묶음 상수','크기','순위 구간','순번 차이 수','최대 이동'],ties),'## 미평가 목록',grid(['게임','Lv','곡','채보','사유'],unranked.map(x=>[names[x.g],x.r.level,x.r.title,x.r.type+' '+x.r.diff,x.source]))];
  fs.writeFileSync('docs/V136-levels.md',out.join('\n\n')+'\n');
  const h=['게임','Lv','곡','채보','게임 순위','레벨 순위','상수','등급','근거','경계','같은 값','판본','상세'];
  fs.writeFileSync('docs/V136-review.md','# V136 검토 후보 '+flags.length+'개\n\n[검사 기준과 해석](V136.md)\n\n'+table([h,h.map(()=> '---'),...flags.map(row)])+'\n')
 }
}
audit().catch(e=>{console.error(e);process.exitCode=1})

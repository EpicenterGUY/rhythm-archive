// Analyze local, normalized gameplay event metadata. No scores or raw events in output.
const fs=require('node:fs');
function analyze(row,data){
 const {events,durationMs,source,count,level}=data;
 if(!source?.trim()||count!==row.count||!(count>0)||level!==row.level||!Number.isSafeInteger(durationMs)||durationMs<1000||!Array.isArray(events)||events.length!==count)
  throw Error('Metadata or event count mismatch: '+row.key);
 const bins=new Map();let left=0,peak=0,start=0,changes=0,chords=0,last=null,active=null;
 const flush=()=>{if(!active)return;
  const signature=active.sort().join('|');
  if(last!==null&&signature!==last)changes++;
  if(active.length>1)chords++;
  last=signature
 };
 let groups=0,prev=-1;
 for(let i=0;i<count;i++){
  const [t,kind]=events[i];
  if(!Number.isSafeInteger(t)||t<0||t<prev||t>=durationMs||typeof kind!=='string'||!kind||kind.includes('|'))throw Error('Invalid event: '+row.key);
  if(t!==prev){flush();active=[];groups++}
  active.push(kind);prev=t;
  while(t-events[left][0]>=1000)left++;
  if(i-left+1>peak){peak=i-left+1;start=Math.min(events[left][0],durationMs-1000)}
  const bin=Math.floor(t/1000);bins.set(bin,(bins.get(bin)||0)+1)
 }
 flush();
 const n=Math.ceil(durationMs/1000),top=Math.ceil(n/10);
 const share=[...bins.values()].sort((a,b)=>b-a).slice(0,top).reduce((a,b)=>a+b,0)/count;
 return {key:row.key,source,peak1s:peak,windowStartMs:start,topBinCount:top,totalBins:n,topShare:share,simultaneousGroups:chords,groupCount:groups,typeChangeRate:groups>1?changes/(groups-1):null}
}
function batch(audit,inputs){
 const rows=new Map(audit.rows.filter(x=>!x.removed).map(x=>[x.key,x]));
 const seen=new Set();
 return inputs.map(x=>{
  if(x.game!==audit.game||!rows.has(x.key)||seen.has(x.key))throw Error('Unknown, removed or duplicate chart: '+x.key);
  seen.add(x.key);return analyze(rows.get(x.key),x)
 })
}
module.exports={batch};
if(require.main===module){
 const [audit,inputs]=process.argv.slice(2).map(p=>JSON.parse(fs.readFileSync(p,'utf8')));
 console.log(JSON.stringify(batch(audit,inputs),null,2))
}

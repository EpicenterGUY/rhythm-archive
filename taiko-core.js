/* Core timing helpers. All times are playback milliseconds (including the 1800ms ready lead). */
function taikoCore(){
 function lower(a,v,key=x=>x){let l=0,h=a.length;while(l<h){let m=(l+h)>>1;if(key(a[m])<v)l=m+1;else h=m}return l}
 function upper(a,v,key=x=>x){let l=0,h=a.length;while(l<h){let m=(l+h)>>1;if(key(a[m])<=v)l=m+1;else h=m}return l}
 function indexIntervals(items,start,end){let rows=items.map((o,i)=>({o,i,a:start(o),b:end(o)})).filter(x=>Number.isFinite(x.a)&&Number.isFinite(x.b)&&x.b>=x.a).sort((a,b)=>a.a-b.a||a.i-b.i),prefix=[],max=-Infinity;for(let x of rows){max=Math.max(max,x.b);prefix.push(max)}return {rows,prefix}}
 function query(index,lo,hi){let out=[],a=lower(index.prefix,lo),b=upper(index.rows,hi,x=>x.a);for(let i=a;i<b;i++)if(index.rows[i].b>=lo)out.push(index.rows[i]);return out}
 function specialAt(index,t){let best=null;for(let x of query(index,t,t))if(!best||x.i<best.i)best=x;return best?.o||null}
 function normalizeSV(a){let prev=null;for(let n of a){let sv=Number(n.sv);n.sv=Number.isFinite(sv)&&sv>0?Math.max(.1,Math.min(10,sv)):1;n.pos=prev?prev.pos+(n.at-prev.at)*prev.sv:n.at;prev=n}return a}
 function gaps(s){let margin=Math.max(s.hitWindow.good,s.hitWindow.miss||0)+Math.abs(s.offset)+50,all=s.a.map(n=>({a:n.at-margin,b:n.at+margin}));for(let n of s.other)all.push({a:n.at-margin,b:n.to+margin});all.sort((x,y)=>x.a-y.a);let merged=[];for(let x of all){let last=merged.at(-1);if(last&&x.a<=last.b)last.b=Math.max(last.b,x.b);else merged.push({...x})}return merged}
 function skipTarget(s,t){if(!Number.isFinite(t)||s.isCustom||s.altLocked||s.audioFallback||!s.skipGaps?.length)return null;let i=upper(s.skipGaps,t,x=>x.a),prev=s.skipGaps[i-1],next=s.skipGaps[i];if(!next||prev&&t<=prev.b)return null;let target=next.a-1800;if(target<1800||target-t<3500)return null;let n=s.a[s.idx];if(n&&n.at<next.a)return null;return target}
 function audioOffset(origin,t,r){return Math.max(0,(origin+(t-1800)*r)/1000)}
 function eventDelay(stamp,now){return Number.isFinite(stamp)&&stamp>=0&&stamp<=now&&now-stamp<=1000?now-stamp:0}
 return {lower,upper,indexIntervals,query,specialAt,normalizeSV,gaps,skipTarget,audioOffset,eventDelay}
}

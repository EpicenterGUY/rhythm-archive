const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const src=fs.readFileSync('index.html','utf8');
const part=(start,end)=>src.slice(src.indexOf(start),src.indexOf(end,src.indexOf(start)));
const context={AbortController,setTimeout,clearTimeout,console:{warn(){}},COMMUNITY_URL:'fixture',keyOf:(t,k,i)=>[t,k,i].join('|'),communityStats:new Map()};
vm.createContext(context);
vm.runInContext(part('function fetchCommunity125','async function loadCommunity').replace('function fetchCommunity125','async function fetchCommunity125')+part('function adjustedFit','function communityRate'),context);
(async()=>{
 const m={title:'fixture',id:'10123',type:'DX',charts:[{notes:[5,2,1,1,1]}],ds:[12.8]},x={cnt:100,fit_diff:12.7};
 let songs=[m],primary=null;
 context.fetch=async url=>({ok:true,json:async()=>url==='fixture'?primary:url.endsWith('music_data')?songs:{charts:{10123:[x]}}});
 const get=async()=> (await context.fetchCommunity125(false)).musics.flatMap(m=>m.charts);
 assert.equal((await get()).length,1);
 songs=[m,m];assert.equal((await get()).length,0);
 songs=[m];x.cnt=29;assert.equal((await get()).length,0);
 x.cnt=100;m.charts[0].notes=[1,2,3];assert.equal((await get()).length,0);
 primary={musics:[{charts:[{regions:{intl:{}},fitDiffDF:{cnt:100}}]}]};
 assert.equal(await context.fetchCommunity125(false),primary);
 const c={title:'fixture',type:'DX',idx:0,ds:12.8,note:{total:10},regionStatus:'intl'};
 const stat={direct125:true,cn:12.8,cnt:100,fitDiff:12.7,total:10};
 context.communityStats.set('fixture|DX|0',stat);
 assert.equal(context.communityFor(c),stat);
 for(const change of [{note:{total:9}},{ds:12.7},{regionStatus:'jp-only'},{regionStatus:'upcoming'}])assert.equal(context.communityFor({...c,...change}),null);
 console.log('V125 statistics checks passed');
})().catch(e=>{console.error(e);process.exitCode=1})

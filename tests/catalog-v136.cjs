// Offline app bootstrap for ranking tests only. No persistent storage or remote requests.
// Run from repository root with the five JSON inputs listed in docs/V136.md.
const fs=require('fs'),vm=require('vm'),html=fs.readFileSync('index.html','utf8').replace('// END V134 rank engine','window.S=rankSources134;window.R=Rank134;')
const nodes=new Map(),noop=()=>{},node=tag=>({tagName:tag.toUpperCase(),previousElementSibling:{},
 className:'',style:{setProperty:noop},value:'',textContent:'',innerHTML:'',selectedOptions:[{dataset:{},text:'전체'}],options:[{}],children:[],childNodes:[],dataset:{},
 classList:{add:noop,toggle:noop,remove:noop,contains:()=>false},setAttribute:noop,getAttribute:()=>'',lastElementChild:{before:noop,append:noop},
 firstChild:{after:noop,append:noop},lastChild:{},add:noop,scrollIntoView:noop,
 firstElementChild:{remove:noop},insertBefore:noop,append(...ns){this.children.push(...ns)},appendChild:x=>x,prepend:noop,
 addEventListener:noop,remove:noop,replaceChildren:noop,insertAdjacentElement:noop,
 insertAdjacentHTML:noop,after:noop,replaceWith:noop,before:noop,
 querySelectorAll:()=>[],querySelector:get,closest:get,cloneNode:()=>node(tag),getContext:()=>null})
function get(id){
 if(!nodes.has(id)){
 let x=node('div');
 let b=node('button');b.classList.contains=()=>true;x.children=[b];x.id=id;nodes.set(id,x);x.parentElement=x.parentNode=node('section')}
 return nodes.get(id)
}
const document={...node('html'),body:node('body'),head:node('head'),
 documentElement:node('html'),getElementById:get,createElement:node,createTextNode:String,createDocumentFragment:()=>node('div')};

const ctx={queueMicrotask:noop,scrollTo:noop,document,location:new URL('https://test.local/'),
 history:{replaceState:noop},navigator:{},Option:class{constructor(text,value){this.text=text;this.value=value}},
 localStorage:{getItem:()=>null,setItem:noop,removeItem:noop},console:{...console,warn:(...args)=>{if(!String(args).includes("HTTP 404"))console.warn(...args)}},URL,Blob,AbortController,URLSearchParams,Intl,
 TextEncoder,performance,structuredClone,alert:noop,setTimeout:noop,clearTimeout,setInterval:noop,requestAnimationFrame:noop,
 addEventListener:noop,
 matchMedia:()=>node('div'),MutationObserver:class{observe(){}},
 fetch:async u=>{
const a=String(u),f=a.endsWith('database.json')?'taiko':a.includes('music-ex')?(a.includes('maimai')?a.includes('intl')?'maimai-intl':'mai':'chunithm'+(a.includes('intl')?'-intl':'')):'';
return f?new Response(fs.readFileSync(f+'.json')):new Response('',{status:404})}};
ctx.window=ctx;vm.createContext(ctx)
let i=0;for(let [,path,s] of html.matchAll(/<script(?: src="([^"]+)")?>([\s\S]*?)<\/script>/g)){
vm.runInContext(path?fs.readFileSync(path,'utf8'):s,ctx,{filename:'s'+(++i)})}

module.exports=async function catalog(){
 // Drain fetch/Response.json promise chains without triggering UI timers.
 await new Promise(resolve=>setImmediate(resolve));
 return {R:ctx.R,byArea:area=>[...ctx.S].flatMap(([g,f])=>{const s=f(area);return s?[[g,s.rows]]:[]}),sources:['maimai','chuni','sdvx','taiko'].map(g=>[g,ctx.S.get(g)('').rows])}
}

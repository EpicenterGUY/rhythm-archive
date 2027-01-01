const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('index.html','utf8');
const part=(a,b)=>{const i=html.indexOf(a),j=html.indexOf(b,i);assert(i>0&&j>i);return html.slice(i,j)};
class Node{
 constructor(tag,cls,text){Object.assign(this,{tag,cls,text,children:[]})}
 append(...nodes){this.children.push(...nodes)}
 replaceChildren(...nodes){this.children=nodes}
 setAttribute(k,v){this[k]=v}
}
const sort={value:'rank'},out=new Node(),quick138=new Node(),tr106=(ko,ja)=>ko;
const ctx={mai:false,sort,out,quick138,tr106,el:(...a)=>new Node(...a),button:t=>new Node('button','',t),
 document:{createDocumentFragment:()=>new Node()},basis:false,expanded:new Set(),fill:(body,rows)=>body.append(...rows)};
vm.createContext(ctx);
vm.runInContext(part(' function pending139(',' function draw(force=false)')+'function render(shown){'+
 part("  const groups=new Map();\n  for(const r of shown){\n   const key=r.fine?",'  out.append(fragment);')+'  out.replaceChildren(...fragment.children)}',ctx);
const row=(fine,local)=>({fine,local,level:'15',key:String(local),score:local===1?0:null});
const rows=[row(15304,1),row(15300,2),row(15300,3),row(15300,4),row(null,0)];
sort.onchange=()=>{ctx.toolbar138();ctx.render(rows)};
ctx.toolbar138();
for(const [i,value] of ['rank','group','compact96','large138'].entries()){
 const bar=quick138.children[0];assert.equal(bar.children.length,4);
 bar.children[i].onclick();assert.equal(sort.value,value);
 assert.equal(quick138.children[0].children[i]['aria-pressed'],'true');
 if(i)assert.match(out.children.at(-1).children[0].text,/미평가/);
 if(i===1)assert.equal(out.children.length,3);
 if(i===2){
  assert.equal(out.children.length,2);
  assert.match(out.children[0].children[0].children[1].text,/1~4위 · 플레이 1 \/ 4/)
 }
}
const first=out.children[0];assert.match(first.children[0].text,/15.300/);
assert.equal(first.children[0].children[0].text,'3채보');
first.isConnected=true;first.open=true;first.ontoggle();first.ontoggle();
assert.equal(first.children.length,2);assert.equal(first.children[1].children.length,3);
assert.equal(rows[0].fine,15304);
console.log('V138 grouping controls, truncation, rank range, play count, expansion PASS');

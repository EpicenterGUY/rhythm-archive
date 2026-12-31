const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('index.html','utf8');
const extract=(a,b)=>html.slice(html.indexOf(a),html.indexOf(b,html.indexOf(a)));
class N{
 constructor(tag,cls='',t=''){this.tag=tag;this.className=cls;this.textContent=t;this.children=[];this.attrs={};this.value='';this.classList={add:c=>this.className+=' '+c};this.validity={valid:true};this._selected=0}
 set value(v){this._value=String(v)}
 get value(){return this._value}
 append(...ns){this.children.push(...ns)}
 prepend(n){this.children.unshift(n)}
 add(n){this.children.push(n);if(this.children.length===1)this.value=n.value}
 replaceChildren(...ns){this.children=ns;if(this.tag==='select')this.value=ns[0]?.value??''}
 setAttribute(k,v){this.attrs[k]=v}
 set selectedIndex(i){this._selected=i;this.value=this.children[i]?.value??''}
 get selectedIndex(){return this._selected}
 showModal(){this.open=true}
 scrollIntoView(){}
}
const el=(...x)=>new N(...x),button=t=>el('button','',t),tools50=el('div'),data=new Map(),calls=[],dialog=[];
const ctx={el,button,tools50,ids50:['maimai','chuni','sdvx','taiko'],names50:{maimai:'Mai',chuni:'Chuni',sdvx:'SDVX',taiko:'Taiko'},Option:class{constructor(text,value){this.text=text;this.value=value}},
 panel50:t=>{const d=el('dialog','',t);dialog.push(d);return d},fold:t=>el('details','',t),requestAnimationFrame:f=>f(),setTimeout:f=>f(),console,Blob,
 send50:(b,n)=>calls.push([b,n]),evidenceText127:{db:['DB']},localStorage:{setItem(){throw Error('storage write')},removeItem(){throw Error('storage removal')},clear(){throw Error('storage clear')}}};
const nav={addEventListener:(k,f)=>nav.click=f},root={replaceChildren(d){d.isConnected=true;dialog.push(d)}};
ctx.document={querySelector:()=>nav,getElementById:()=>root};ctx.window={addEventListener(){}};
assert(html.includes("ranks:'ranksApp'"));assert(!extract('// V134 rank engine','// END V134 rank engine').includes('showModal'));
vm.createContext(ctx);vm.runInContext(extract('// V134 rank engine','// END V134 rank engine')+';this.sources=rankSources134;',ctx);
const mk=(k,v,grade='B')=>({key:k,title:k,level:'15',diff:'MAS',rankAxes134:[{v,grade,source:'db'}]});
for(const g of ctx.ids50){const rows=[mk(g+' hard',({maimai:14000,chuni:14500,sdvx:18000,taiko:10000})[g]),mk(g+' easy',({maimai:10000,chuni:10000,sdvx:12000,taiko:6000})[g]),mk(g+' missing',15,'U')];data.set(g,rows);ctx.sources.set(g,area=>area&&g==='sdvx'?null:{rows,open:r=>calls.push(r.key)})}
const before=JSON.stringify([...data]);tools50.children[0].onclick();
const d=dialog[0],all=n=>[n,...(n.children||[]).flatMap(x=>typeof x==='object'?all(x):[])],find=(k,v)=>all(d).find(x=>x[k]===v),control=t=>all(d).find(x=>x.attrs?.['aria-label']===t);
const rows=()=>all(d).filter(x=>x.className==='row134'),values=()=>rows().map(x=>x.children[0].children[0].textContent);
assert.equal(rows().length,8);assert.equal(values()[0],'80.0002');
const lo=control('최소 지수'),hi=control('최대 지수');lo.value='75';lo.oninput();assert.equal(rows().length,4);
lo.value='0';lo.oninput();const sort=control('정렬');sort.value='asc';sort.onchange();assert.equal(values()[0],'34.9999');
const group=control('지수 묶음');group.value='2';group.onchange();assert.equal(all(d).filter(x=>x.className==='group134').length,4);
hi.value='36';hi.oninput();assert.equal(rows().length,4);lo.value='80';lo.oninput();assert.equal(rows().length,0);
find('textContent','필터 초기화').onclick();assert.equal(rows().length,8);
const mode=control('평가 상태');mode.value='unrated';mode.onchange();assert.equal(rows().length,4);assert(values().every(x=>x==='—'));
find('textContent','현재 결과 CSV').onclick();assert.equal(calls[0][1],'rhythm-ranks-v134.5.csv');
mode.value='ranked';mode.onchange();control('판본').value='intl';control('판본').onchange();assert.equal(rows().length,6);
rows()[0].children[2].onclick();assert.equal(typeof calls[1],'string');assert.equal(JSON.stringify([...data]),before);
calls[0][0].text().then(csv=>{assert(csv.includes('게임 내 백분위'));assert(!csv.includes('동점'));assert(csv.includes('missing'));console.log('V134 simulated DOM controls, CSV, detailed link, edition exclusion and read-only inputs PASS')});

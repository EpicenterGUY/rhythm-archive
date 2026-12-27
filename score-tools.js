// Rhythm Archive – run on the user's score pages, without loading remote scripts.
(() => {
'use strict';
const create=(tag,text,cls='')=>{
 const e=document.createElement(tag);e.className=cls;e.textContent=text;return e
};
function readSdvx(doc){
 const rows=doc.querySelectorAll('#pc-list tr.data_col');
 if(!rows.length)throw Error('곡 목록을 찾지 못했어요. 로그인 상태와 곡별 기록 열람 권한을 확인해 주세요.');
 const lamps={play:'CRASH',comp:'COMP',comp_ex:'EXC',comp_max:'MXC',uc:'UC',per:'PUC'};
 const records=[],titles=[];
 let skipped=0;
 for(const row of rows){
  const title=row.querySelector('td.music .title a')?.textContent.replace(/\s+/g,' ').trim();
  if(!title)continue;
  titles.push(title);
  const artist=row.querySelector('td.music .artist')?.textContent.trim()||'';
  for(const col of ['nov','adv','exh','mxm','inf','ult']){
   const cell=row.querySelector('td.'+col);if(!cell)continue;
   const name=cell.querySelector('img[src*="rival_mark_"]')?.getAttribute('src')?.match(/rival_mark_(\w+)\.png/i)?.[1];
   if(name==='no')continue;
   const digits=cell.textContent.replace(/(\d),(?=\d{3})/g,'$1').match(/\b\d{5,8}\b/g);
   if(!digits&&!name)continue;
   if(!Object.hasOwn(lamps,name)||digits?.length!==1){skipped++;continue}
   records.push({title,artist,diff:col==='inf'?'SPECIAL':col.toUpperCase(),score:Number(digits[0]),lamp:lamps[name]});
  }
 }
 if(!titles.length)throw Error('곡명 구조를 확인하지 못했어요. CSV를 이용해 주세요.');
 const pages=Math.max(1,...Array.from(doc.querySelectorAll('#search_page option'),e=>Number(e.value)).filter(Number.isInteger));
 return {records,pages,skipped,signature:JSON.stringify(titles)}
}
async function collectSdvx(read){
 const path='/game/sdvx/vii/playdata/musicdata/index.html';
 if(location.origin!=='https://p.eagate.573.jp'||!location.pathname.startsWith('/game/sdvx/vii/playdata/'))return alert('공식 SDVX PLAY DATA 화면에서 실행해 주세요.');
 if(document.getElementById('ra-sdvx-export'))return;
 const box=document.createElement('aside');box.id='ra-sdvx-export';
 box.style.cssText='position:fixed;z-index:2147483647;inset:12px 12px auto;max-height:88vh;overflow:auto;padding:18px;background:#101827;color:white;font:15px/1.6 sans-serif;border-radius:14px';
 document.body.append(box);
 const add=(tag,text)=>{const e=document.createElement(tag);e.textContent=text;box.append(e);return e};
 const btn=(name,action)=>{const e=add('button',name);e.style.cssText='margin:5px;padding:10px;background:#d7f5ff;color:#123;border-radius:8px';e.onclick=action;return e};
 add('b','Rhythm Archive · SDVX');
 const msg=add('p','본인 곡별 기록에서 점수와 램프만 읽어요. 복사 전에는 이 화면에만 남아요.');
 let stopped=false,running=false;
 const records=[],seen=new Set(),abort=new AbortController();
 let skipped=0;
 const readPages=async current=>{
  if(running)return;
  running=true;start.disabled=one.disabled=true;stop.hidden=false;
  let pages=1,end='완료';
  try{
   for(let page=1;page<=pages;page++){
    if(stopped)break;
    msg.textContent=page+' / '+pages+'쪽 · '+records.length+'개 읽음';
    let doc=document;
    if(!current){
     const res=await fetch(path+'?sort=0&page='+page,{cache:'no-store',credentials:'same-origin',mode:'same-origin',signal:abort.signal});
     if(!res.ok)throw Error('페이지 요청 실패 '+res.status);
     const t=document.createElement('template');t.innerHTML=await res.text();doc=t.content
    }
    const part=read(doc);
    if(page===1&&!current){
     pages=part.pages;
     if(pages>300)throw Error('페이지 수를 확인해 주세요.');
     if(!doc.querySelector('#search_page'))end='쪽수 미확인 · 첫 쪽만 수집'
    }
    if(seen.has(part.signature))throw Error('중복 페이지에서 중단');
    seen.add(part.signature);skipped+=part.skipped;records.push(...part.records);
    if(page<pages)await new Promise(resolve=>setTimeout(resolve,900));
   }
  }catch(e){end=e.message}
  if(!box.isConnected)return;
  msg.textContent=(stopped?'중단':end)+' · '+seen.size+'쪽 · '+records.length+'개 · 판독 제외 '+skipped+'개';
  stop.hidden=true;
  if(!records.length)return;
  const area=add('textarea','');area.value=JSON.stringify({game:'sdvx',records});area.readOnly=true;area.style.cssText='width:100%;height:120px;color:#123;background:white';
  btn('기록 복사',async e=>{const b=e.currentTarget;try{await navigator.clipboard.writeText(area.value);b.textContent='복사됨 · 아카이브에 붙여넣기'}catch{area.focus();area.select();b.textContent='선택한 내용을 복사하세요'}});
  btn('JSON 저장',()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([area.value],{type:'application/json'}));a.download='sdvx-scores.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)});
 };
 const start=btn('전체 읽기',()=>readPages(false)),one=btn('현재 쪽만',()=>readPages(true));
 one.disabled=!document.querySelector('#pc-list tr.data_col');
 const stop=btn('중단',()=>{stopped=true;abort.abort()});stop.hidden=true;
 btn('닫기',()=>{stopped=true;abort.abort();box.remove()})
}
const groups={
 maimai:['DX NET','https://maimaidx-eng.com/maimai-mobile/','https://maimaidx.jp/maimai-mobile/','BASIC~Re:MASTER 달성률과 FC·FS를 읽어요. 공식 레이팅과 B50을 반영하려면 기존 DX NET 가져오기를 이용하세요.'],
 chuni:['CHUNITHM-NET','https://chunithm-net-eng.com/mobile/','https://new.chunithm-net.com/chuni-mobile/html/mobile/','BASIC~ULTIMA 점수와 FC·AJ를 읽어요. 일본판은 시험 지원이에요.'],
 taiko:['동더히로바','https://donderhiroba.jp/',null,'최근 플레이 이력에서 읽어요. 같은 채보를 여러 번 플레이했다면 미리보기에서 최고 점수와 왕관을 합쳐요.'],
 sdvx:['e-amusement','https://p.eagate.573.jp/game/sdvx/vii/playdata/musicdata/index.html',null,'곡별 점수·램프 수집은 시험 지원이에요. 열람 권한이 필요할 수 있어요. 공식 CSV나 저장한 곡 목록 HTML 한 쪽도 열 수 있어요.']
};
function chuniPage(){
 if(location.hostname!=='new.chunithm-net.com')return alert('일본판 CHUNITHM-NET에서 실행해 주세요.');
 const records=[];
 for(const form of document.querySelectorAll('form')){
  const title=form.querySelector('.music_title')?.textContent.trim();
  const score=Number(form.querySelector('.text_b')?.textContent.replace(/\D/g,''));
  if(!title||!Number.isInteger(score)||score<=0||score>1010000)continue;
  const detail=[...form.querySelectorAll('img')].map(i=>i.getAttribute('src')).join(' ');
  const raw=form.querySelector('input[name="diff"]')?.value;
  const diff=({0:'BAS',1:'ADV',2:'EXP',3:'MAS',4:'ULT'})[raw]||['basic','advanced','expert','master','ultima'].find(k=>detail.toLowerCase().includes(k));
  const clear=/alljustice/i.test(detail)?'AJ':/fullcombo/i.test(detail)?'FC':'';
  records.push({title,score,diff,clear})
 }
 if(!records.length)return alert('열린 페이지에 점수 목록이 없어요. 난이도별 곡 기록 화면에서 실행해 주세요.');
 if(records.some(r=>!r.diff)){
  const diff=prompt('현재 곡 목록이 한 난이도인 경우 BAS, ADV, EXP, MAS, ULT 중 하나를 입력하세요. 여러 난이도가 섞였다면 취소하세요.')?.trim().toUpperCase();
  if(!['BAS','ADV','EXP','MAS','ULT'].includes(diff)||records.some(r=>r.diff&&r.diff.slice(0,3).toUpperCase()!==diff))return;
  for(const r of records)r.diff=diff
 }
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify({game:'chunithm',records})],{type:'application/json'}));a.download='chunithm-page.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),4000)
}

function setup({game,api,modal,input,file,preview,before}){
 const [name,href,jp,help]=groups[game],sd=game==='sdvx';
 const code=sd?'javascript:('+collectSdvx.toString()+')('+readSdvx.toString()+')':api.collector;
 const info=create('details','','raFold raGuide');
 info.append(create('summary',name+'에서 가져오기'),create('p',help));
 const copy=create('button','수집 코드 복사','btn ghost'),bookmark=create('a','기록 수집','btn ghost');
 const url='javascript:'+encodeURIComponent(code.slice(11));
 bookmark.href=url;bookmark.onclick=e=>{e.preventDefault();copy.click()};
 const text=create('textarea','');text.readOnly=true;text.hidden=true;text.value=url;
 const helpText=create('p','1. 코드를 복사해 새 북마크의 주소로 저장하세요. PC에서는 아래 링크를 북마크 바로 드래그해도 돼요.');
 const links=create('div','','raLinks');
 function link(label,href){
  const a=create('a',label,'btn ghost');a.href=href;a.target='_blank';a.rel='noopener noreferrer';links.append(a)
 }
 link(jp?'국제판 열기':name+' 열기',href);
 if(jp)link('일본판 열기',jp);
 if(sd)link('공식 CSV','https://p.eagate.573.jp/game/sdvx/vii/playdata/download/index.html');
 info.append(helpText,copy,bookmark,text,create('p','2. 공식 사이트에 로그인한 뒤 그 페이지에서 북마크를 실행하세요. 모바일 Chrome은 주소창에 북마크 이름을 입력하고 추천 항목을 선택하세요.'),links,create('p','3. 결과를 복사해 이 창에 붙여넣고 저장할 판본을 확인하세요. 아래 미리보기에서 제외된 곡을 직접 연결할 수 있어요.'));
 copy.onclick=async()=>{try{await navigator.clipboard.writeText(url);copy.textContent='코드 복사됨'}catch{text.hidden=false;text.value=url;text.focus();text.select();copy.textContent='선택한 코드 복사'}};
 if(game==='chuni'){
  copy.textContent='국제판 코드 복사';bookmark.textContent='국제판 북마크';
  const jpCopy=create('button','일본판 코드 복사','btn ghost');
  jpCopy.onclick=async()=>{
   const data='javascript:'+encodeURIComponent('('+chuniPage.toString()+')()');
   try{await navigator.clipboard.writeText(data);jpCopy.textContent='일본판 코드 복사됨'}catch{text.hidden=false;text.value=data;text.select()}
  };
  info.append(jpCopy,create('p','일본판은 난이도별로 현재 열린 곡 목록을 JSON으로 저장해요. 파일을 선택한 뒤 판본을 확인하세요.'))
 }
 before.before(info);
 if(sd)file.accept+=',.html,.htm';
 const paste=create('button','붙여넣기','btn ghost');
 paste.onclick=async()=>{
  try{
   const value=await navigator.clipboard.readText();
   if(!modal.open||!value)return;
   input.value=value;input.dispatchEvent(new Event('input'));preview.click()
  }catch{input.focus();paste.textContent='입력칸에 직접 붙여넣기'}
 };
 preview.before(paste)
}
function htmlToJSON(text){
 const t=document.createElement('template');t.innerHTML=text;
 const {records,skipped}=readSdvx(t.content);
 return {records,skipped}
}
function manual({catalog,missing,bindings,redraw,host,clean}){
 if(!missing.length&&!bindings.size)return;
 const panel=create('div','','raManual'),select=create('select',''),find=create('input',''),items=create('div','','raMatches');
 select.setAttribute('aria-label','연결할 기록');find.placeholder='곡명 또는 아티스트 검색';find.type='search';find.setAttribute('aria-label','연결할 곡 검색');
 const label=c=>[c.title,c.artist,c.type,c.diff,'Lv.'+c.level,c.removed?'삭제곡':''].filter(Boolean).join(' · ');
 for(const x of missing)select.add(new Option((x.i+1)+'행 · '+String(x.title).slice(0,90)+' · '+x.diff+' · '+x.score,x.i));
 const toggle=create('button','직접 연결 · 미연결 '+missing.length+' / 연결 '+bindings.size,'btn ghost');
 toggle.type='button';toggle.setAttribute('aria-expanded','false');
 panel.hidden=true;
 toggle.onclick=()=>{panel.hidden=!panel.hidden;toggle.setAttribute('aria-expanded',String(!panel.hidden))};
 host.append(toggle,panel);
 for(const [i,b] of bindings){
  const undo=create('button',(i+1)+'행 → '+b.label+' · 해제','btn ghost');
  undo.onclick=()=>{bindings.delete(i);redraw()};panel.append(undo)
 }
 if(!missing.length)return;
 const normalize=s=>clean(s).replace(/\s+/g,'');
 function search(){
  const x=missing[select.selectedIndex],entry=normalize(find.value);
  const hits=[];
  for(const c of catalog){
   const title=normalize(c.title),matches=title.includes(entry)||normalize(c.artist).includes(entry)||normalize(c.korean).includes(entry);
   if(!matches)continue;
   const diff=normalize(c.diff);
   const score=(title===entry?8:0)+(diff===x.diff||x.special&&['GRV','HVN','VVD','XCD','INF','NBL'].includes(diff)?4:0)+(String(c.level)===String(x.level)?2:0);
   hits.push({c,score})
  }
  hits.sort((a,b)=>b.score-a.score);
  items.replaceChildren(create('p',hits.length?hits.length+'개 후보 · 상위 30개 표시':'검색어를 줄이거나 다른 표기를 입력하세요.'));
  for(const {c} of hits.slice(0,30)){
   const link=create('button',label(c),'btn ghost');
   link.onclick=()=>{bindings.set(x.i,{uid:c.uid,label:label(c)});redraw()};
   items.append(link)
  }
 }
 select.onchange=()=>{find.value=missing[select.selectedIndex].title||'';search()};
 find.oninput=search;panel.append(create('p','후보를 고르면 미리보기만 갱신돼요. 점수와 채보를 확인하고 저장하세요.'),select,find,items);select.onchange()
}

window.archiveTools={setup,htmlToJSON,manual};
})();

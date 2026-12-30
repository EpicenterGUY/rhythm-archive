from playwright.sync_api import sync_playwright
import os
# Set ARCHIVE_FIXTURES to replay the six API snapshots locally.
# Save the two music-ex[-intl].json files for each game as e.g.
# maimai-music-ex, chunithm-music-ex-intl, plus meta.next.json as meta
# and the Taiko database.json as taiko. Otherwise use live catalog APIs.
fixtures=os.getenv('ARCHIVE_FIXTURES','')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM'))
 page=b.new_page(viewport={'width':380,'height':820},service_workers='block')
 q=page.locator
 page.set_default_timeout(45000)
 errors=[]
 page.on('pageerror',lambda e:(errors.append(str(e)),print(e)))
 page.on('dialog',lambda d:d.accept())
 def route(r):
  url=r.request.url
  path=None
  if url.endswith('index.html'):path='index.html'
  elif url.endswith('sdvx-data.js'):path='sdvx-data.js'
  elif '/otoge-db/' in url:path=fixtures+'/'+('maimai' if '/maimai/' in url else 'chunithm')+'-'+url.split('/')[-1][:-5]
  elif 'meta.salt' in url:path=fixtures+'/meta'
  elif 'taikowiki' in url:path=fixtures+'/taiko'
  if path and not fixtures and path.startswith("/"):r.continue_()
  elif path:r.fulfill(path=path,content_type='text/html' if path.endswith('.html') else 'text/javascript' if path.endswith('.js') else 'application/json')
  else:r.abort()
 page.route('**/*',route)
 page.goto('http://localhost/index.html')
 page.wait_for_function("window.archiveProviders?.maimai?.catalog().length && window.archiveProviders.chuni.catalog().length && document.querySelector('.taikoSong')")
 page.set_default_timeout(18000)

 page.set_viewport_size(dict(width=344,height=820))
 # Exercise the classifier with controlled scores before loading any demo data.
 source=open('index.html').read()
 model=source[source.index(' function patternModel119('):source.index(' function open92(')]
 median=source[source.index(' const median32='):source.index(' function workout32(')]
 assert page.evaluate('()=>{'+median+model+"""
   function classify(gaps,controls=5,mutate=()=>{}){
    const records=new Map(),rows=[];
    for(const [i,gap] of gaps.concat(Array(controls).fill(0)).entries()){
     const key='song'+i;
     rows.push({title:key,key,level:'15',fine:i<gaps.length?15100:15300,guide107:{labels:[i<gaps.length?'원핸드':'계단']}});
     records.set(key,{score:9500000+gap})
    }
    mutate(rows,records);
    return patternModel119(rows,records).axes.find(x=>x.id==='hand').state
   }
   const plus=Array(5).fill(50000);
   if(classify(plus)!=='strong'||classify(plus,4)!=='wait'||classify(plus.slice(1))!=='wait')return false;
   if(classify(Array(5).fill(-49999))!=='even'||classify([90000,90000,90000,-5000,-5000])!=='mixed')return false;
   for(const patch of [{removed:true},{missing:true},{extra:true},{level:'16'},{fine:15099},{title:'song1'},{guide107:null},{guide107:{labels:['원핸드'],old108:true}}]){
    if(classify(plus,5,r=>Object.assign(r[0],patch))!=='wait')throw Error(JSON.stringify(patch))
   }
   return classify(plus,5,(r,m)=>m.delete('song0'))==='wait'
 }""")
 q('.games48').select_option('sdvx')
 root=q('#sdvxApp')
 def launch(title):
  root.locator('.more48').click()
  root.locator('.drawer105').get_by_text(title,exact=True).click()
  q('.diag119').wait_for()
 dlg=q('dialog.skill92[open]')
 launch('패턴 진단')
 assert dlg.locator('.axis119[data-state=wait]').count()==5
 dlg.locator('.axis119').first.locator('summary').click()
 dlg.locator('.song119').first.wait_for()
 assert dlg.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
 page.keyboard.press('Escape')
 # Seed the isolated browser only. Never import personal scores.
 print(page.evaluate("""()=>{
  const api=archiveProviders.sdvx,m=api.external().records;
  const hand=family118.get('family118_hand');
  let n=0;
  for(const c of api.catalog()){
   const x=match107('sdvx',c);
   if(!x||x.old108||Math.floor(c.level)!==16)continue;
   m.set(c.key,{score:x.labels.some(t=>hand.includes(t))?9300000:9700000});
   n++
  }
  return n
 }"""))
 launch('패턴 진단')
 print(dlg.inner_text()[:420])
 hand=dlg.locator('[data-group=hand]')
 assert hand.get_attribute('data-state')=='practice'
 assert '-400,000' in hand.inner_text()
 hand.locator('summary').click()
 hand.locator('.song119').first.wait_for()
 assert dlg.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
 page.screenshot(path='/tmp/s119.png')
 hand.locator('select').select_option('한손 AC·BD')
 assert '자료 부족' in hand.locator('.body119').inner_text()
 dlg.locator('.diagHead119 select').select_option('15')
 assert dlg.locator('.axis119[data-state=wait]').count()==5
 dlg.locator('.diagHead119 select').select_option('16')
 hand.locator('summary').click()
 hand.locator('.song119').first.click()
 q('.sheet49[open]').wait_for()
 page.keyboard.press('Escape')
 q('#lang100').click()
 launch('配置診断')
 assert '要練習' in hand.inner_text()
 assert dlg.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
 page.keyboard.press('Escape')
 q('#lang100').click()
 root.locator('.quick92 button').last.click()
 dlg.locator('[data-tab95="3"]').click()
 assert hand.get_attribute('data-state')=='practice'
 assert not errors,errors
 b.close()

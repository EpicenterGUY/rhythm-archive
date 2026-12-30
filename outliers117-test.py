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
  if url.endswith('index.html'):
   # Expose the actual classifier to exercise every level without changing UI state.
   html=open('index.html').read().replace('function scale104(){','function scale104(testLevel){').replace('const lv=level.value.replace','const lv=testLevel||level.value.replace')
   html=html.replace('function cover104(r){','(window.audit117??={})[game]=()=>({all,scale104});function cover104(r){')
   r.fulfill(body=html,content_type='text/html')
   return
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
 for g in ['sdvx','maimai','chuni','taiko']:
  q('.games48').select_option(g)
  root=q('#'+g+'App')
  root.locator('.tier103').click()
  result=page.evaluate("""g=>{
   const {all,scale104}=audit117[g](),counts={};
   for(const l of new Set(all.map(r=>String(r.level)))){
    const scale=scale104(l);
    for(const r of all.filter(r=>String(r.level)===l)){
     const band=scale.grade(r),e=scale.exception(r);
     if(!r.fine&&band!==9)throw Error('unrated');
     if(!e)continue;
     if(![0,8].includes(band)||scale.n<5||!e.near)throw Error('bad exception');
     if(e.kind!=='median'&&(r.gap||r.removed||scale.n<20||e.ratio<.6||e.z<1.8))throw Error('bad guard');
     const k=l+'/'+band+'/'+e.kind;counts[k]=(counts[k]||0)+1
    }
   }
   return counts
  }""",g)
  print(g,result)
  if g=='sdvx':
   root.locator('.simple98 .raLine select').first.select_option(label='Lv.15')
   board=root.locator('.board103')
   for i in [0,8]:
    board.locator('button[data-band="'+str(i)+'"]').click()
    assert ('졸업' if i==0 else '입문') in board.locator('.head103').inner_text()
    assert ('마지막 관문' if i==0 else '처음 시작') in board.locator('.meaning117').inner_text()
    assert board.locator('.why117').count()>0
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
   board.locator('button[data-band="0"]').click()
   root.locator('.simple98 input[type=search]').first.fill('キュリオシティ')
   assert '공략 평가 일치' in board.locator('.why117').inner_text()
   q('#lang100').click()
   assert '次のレベルに挑む前の腕試し' in board.locator('.meaning117').inner_text()
   assert '攻略評価と一致' in board.locator('.why117').inner_text()
   q('#lang100').click()
 assert not errors,errors
 b.close()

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
 q('.games48').select_option('sdvx')
 root=q('#sdvxApp')
 def launch(title):
  root.locator('.more48').click()
  root.locator('.drawer105').get_by_text(title,exact=True).click()
 launch('레벨 졸업 시험')
 exam=q('dialog.exam122[open]')
 lv=exam.locator('select').first
 goal=exam.locator('select').last
 tasks=exam.locator(".task121")
 def choose():
  exam.get_by_text('내 약점 시험',exact=True).click()
 def ids():
  return tasks.evaluate_all('a=>a.map(b=>b.dataset.id)')
 choose()
 assert not tasks.count() and '5곡 이상' in exam.inner_text()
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
 choose()
 print(exam.inner_text()[:350])
 assert '한손·출장 집중 3곡' in exam.inner_text() and '-400,000' in exam.inner_text()
 assert tasks.count()==5 and len(set(ids()))==5 and not exam.locator('button:disabled').count()
 assert exam.evaluate("e=>e.scrollWidth<=e.clientWidth+1")
 goal.select_option('s')
 first=ids()
 assert len(first)==5
 page.screenshot(path='/tmp/personal123.png')
 page.evaluate("""ids=>{
  const p=archiveProviders.sdvx;
  ids.forEach(id=>{
   const c=p.catalog().find(x=>x.sid+x.diff===id);
   p.external().records.set(c.key,{score:9900000})
  })
 }""",first)
 page.keyboard.press('Escape')
 launch('레벨 졸업 시험')
 goal.select_option('s')
 choose()
 assert first==ids() and '5 / 5' in exam.inner_text()
 with page.expect_download() as event:
  exam.locator('.save122').click()
 assert event.value.suggested_filename.endswith('personal.png')
 goal.select_option('clear')
 assert '0 / 5' in exam.inner_text()
 exam.locator('.focus123 summary').click()
 exam.get_by_text('현재 기록으로 다시 선정').click()
 assert tasks.count()==5
 lv.select_option('17')
 assert not tasks.count()
 page.keyboard.press('Escape')
 q('#lang100').click()
 launch('レベル卒業試験')
 exam.get_by_text('苦手対策',exact=True).click()
 assert '集中3曲' in exam.inner_text()
 assert not errors,errors
 b.close()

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
 tasks=exam.locator('.task121')
 def fit():
  assert exam.evaluate("e=>e.scrollWidth<=e.clientWidth+1")
 for i in range(14,21):
  lv.select_option(str(i))
  assert tasks.count()==5
  print(i,tasks.evaluate_all("a=>a.map(b=>[b.dataset.id,b.disabled])"))
  assert not exam.locator('button:disabled').count()
  assert not exam.locator('canvas').count()
  fit()
 lv.select_option('16')
 page.screenshot(path='/tmp/exam122.png')
 tasks.first.click()
 q('.sheet49[open]').get_by_text('기록 입력',exact=True).first.click()
 q('#sdvxEditScore').fill('9900000')
 q('#sdvxEditLamp').select_option('COMP')
 q('#sdvxEditSave').click()
 exam.locator('.hero121').get_by_text('1 / 5',exact=True).wait_for()
 ids=tasks.evaluate_all('a=>a.map(b=>b.dataset.id)')
 page.evaluate("""ids=>{
  const p=archiveProviders.sdvx;
  ids.forEach((id,i)=>{
   const c=p.catalog().find(x=>x.sid+x.diff===id);
   p.external().records.set(c.key,{lamp:'COMP',score:i===4?9899999:9900000})
  })
 }""",ids)
 goal.select_option('s')
 assert '4 / 5' in exam.inner_text() and not exam.locator('canvas').count()
 goal.select_option('clear')
 assert '5 / 5' in exam.inner_text()
 exam.locator('input').fill('테스트 · TEST')
 fit()
 with page.expect_download() as event:
  exam.locator('.save122').click()
 event.value.save_as('/tmp/cert122.png')
 assert open('/tmp/cert122.png','rb').read(8)==b'\x89PNG\r\n\x1a\n'
 lv.select_option('15')
 assert not exam.locator('canvas').count()
 page.keyboard.press('Escape')
 q('#lang100').click()
 launch('配置別トレーニング')
 tree=q('dialog.tree121:not(.exam122)[open]')
 tree.locator('select').nth(1).select_option('16')
 tree.locator('select').last.select_option('s')
 tree.locator('.go122').click()
 assert '4 / 5' in exam.inner_text() and '課題曲' in exam.inner_text()
 fit()
 page.keyboard.press('Escape')
 assert tree.is_visible()
 assert not errors,errors
 b.close()

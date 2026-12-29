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
 import csv, collections, bisect
 page.set_viewport_size(dict(width=344,height=820))
 q('.gameBtn[data-game=home]').evaluate('e=>e.click()')
 q('.hubHero .launch94').click()
 d=q('.play94:not(.batch102)[open]')
 box=q('.batch102[open]')
 rows=box.locator('.list102 article')
 def open_list():
  d.locator('.collect102').click()
  assert box.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
 def saved():return page.evaluate("JSON.parse(localStorage.getItem('rhythm-folders:v57')).folders")
 d.get_by_label('게임',exact=True).select_option('sdvx')
 d.get_by_label('월드컵 규모').select_option('8')
 d.get_by_text('월드컵 시작').click()
 for i in range(7):d.locator('.vote94').first.click()
 winner=d.locator('.winner94 strong').inner_text()
 open_list()
 assert rows.count()==4 and rows.first.locator('strong').inner_text()==winner
 assert '3승' in rows.first.inner_text()
 rows.first.locator('button').click()
 q('.sheet49[open]').wait_for()
 page.keyboard.press('Escape')
 box.locator('.bar102 button').first.click()
 assert box.locator('input:checked').count()==3
 page.screenshot(path='/tmp/list102.png')
 box.locator('.save102').click()
 assert len(saved()[0]['items'])==3
 open_list()
 assert box.locator('input:disabled').count()==3
 box.locator('.bar102 button').nth(1).click()
 box.locator('.save102').click()
 assert len(saved()[0]['items'])==4
 d.get_by_text('직전 선택 취소').click()
 open_list()
 assert '3승' not in rows.all_inner_texts()[0]
 page.keyboard.press('Escape')
 d.locator('.tabs94 button').nth(1).click()
 d.get_by_text('다음 채보').click()
 open_list()
 assert rows.count()==2
 page.keyboard.press('Escape')
 d.locator('.tabs94 button').last.click()
 open_list()
 assert rows.count()==20
 box.get_by_text('새 폴더').click()
 box.locator('input[type=text],input[placeholder]').first.fill('연습 102')
 box.locator('form button').first.click()
 box.locator('.bar102 button').nth(1).click()
 box.locator('.save102').click()
 assert [len(f['items']) for f in saved()]==[4,20]
 page.keyboard.press('Escape')
 q('#lang100').click()
 q('.hubHero .launch94').click()
 d.locator('.tabs94 button').last.click()
 open_list()
 assert '全選択' in box.inner_text()
 assert not errors,errors
 print('collection passed')
 b.close()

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
 toggle=q('#lang100')
 toggle.click()
 assert page.evaluate('document.documentElement.lang')=='ja'
 page.reload()
 page.wait_for_function("window.archiveProviders?.maimai?.catalog().length && window.archiveProviders.chuni.catalog().length && document.querySelector('.taikoSong')")
 assert toggle.inner_text()=='한국어'
 for g,k in [('sdvx','s'),('maimai',''),('chuni','c'),('taiko','t')]:
  q('.games48').select_option(g)
  root=q('#'+g+'App')
  tab=root.locator('[data-'+k+'view=constants]').first
  assert tab.inner_text()=='定数表'
  tab.click()
  panel=root.locator('.simple98')
  title=root.locator('.title98').first
  name=title.inner_text()
  assert name
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  panel.locator('.filterBtn98').click()
  s=panel.locator('select:has(option[value=deleted])')
  s.select_option('all')
  toggle.click()
  assert tab.inner_text()=='상수표' and s.input_value()=='all'
  assert '삭제 포함' in panel.locator('.chips98').inner_text()
  toggle.click()
  assert tab.inner_text()=='定数表' and s.input_value()=='all'
  s.select_option('live')
  panel.locator('.filterBtn98').click()
  assert name==title.inner_text()
  title.click()
  assert '総合順位' in q('.sheet49[open]').inner_text()
  page.keyboard.press('Escape')
  root.locator('.inline98 button').nth(1).click()
  assert '保存' in q('dialog[open]').last.inner_text()
  page.keyboard.press('Escape')
  for i in range(4):
   root.locator('.quick92 button').nth(i).click()
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
   if i>=2:page.keyboard.press('Escape')
  print(g,'OK')
 toggle.click()
 assert page.evaluate('document.documentElement.lang')=='ko'
 assert not errors,errors
 b.close()

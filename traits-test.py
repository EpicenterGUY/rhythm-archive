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
 for g,prefix in [('sdvx','s'),('maimai',''),('chuni','c'),('taiko','t')]:
  q('.games48').select_option(g)
  root=q('#'+g+'App')
  art=root.locator('article[data-'+prefix+'key]').first
  art.wait_for()
  print(g,art.inner_text()[:210])
  art.locator('.traits106').first.wait_for()
  art.scroll_into_view_if_needed()
  page.screenshot(path='/tmp/'+g+'C106.png')
  root.locator('.tier103').click()
  board=root.locator('.board103')
  chips=board.locator('.legend103 button')
  print(g,chips.all_inner_texts())
  assert chips.count()==10
  assert chips.nth(1).inner_text().startswith('최상')
  assert int(chips.nth(1).locator('span').inner_text())>0
  assert chips.nth(1).is_enabled()
  assert board.locator('.entry103 .traits106').first.is_visible()
  counts=chips.all_inner_texts()
  board.locator('.sort106 select').select_option('dim106_0')
  assert chips.all_inner_texts()==counts
  for band in board.locator('.band103').all():
   values=band.locator('.entry103 .traits106 em:last-child').all_inner_texts()
   nums=[int(v.split()[-1]) for v in values if v.startswith(('CHAIN ','NOTES ','COMBO '))]
   assert nums==sorted(nums,reverse=True),values
  row=board.locator('.entry103').first
  print(row.inner_text())
  page.screenshot(path='/tmp/'+g+'T106.png')
  row.click()
  review=q('.sheet49[open] .review106')
  print(review.inner_text()[:230])
  assert '중앙값' in review.inner_text()
  page.keyboard.press('Escape')
  root.locator('[data-'+prefix+'view=constants]').first.click()
  root.locator('.filterBtn98').click()
  root.locator('.filter98 select:has(option[value="dim106_0"])').first.select_option('dim106_0')
  print('sorted',root.locator('.brief98 .traits106').first.inner_text())
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  q('#themeToggle').click()
 assert not errors,errors
 b.close()

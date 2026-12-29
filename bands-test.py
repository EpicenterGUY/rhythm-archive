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
 q('.games48').select_option('home')
 page.screenshot(path='/tmp/home103.png')
 for g,k in [('sdvx','s'),('maimai',''),('chuni','c'),('taiko','t')]:
  q('.games48').select_option('home')
  q('.hubCard[data-code='+g+'] .actions32 button').last.click()
  root=q('#'+g+'App')
  tab=root.locator('.tier103')
  assert tab.evaluate("e=>e.classList.contains('active')")
  board=root.locator('.board103')
  board.locator('.entry103').first.wait_for()
  page.screenshot(path='/tmp/'+g+'103.png')
  def fit():assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  fit()
  counts=board.locator('.legend103 span').all_inner_texts()
  print(g,counts,errors)
  if g=='sdvx':assert sum(map(int,counts))==568
  entry=board.locator('.entry103').first
  name=entry.locator('strong').inner_text()
  band=board.locator('.band103').first.get_attribute('data-band')
  inp=root.locator('.simple98 input[type=search]').first
  inp.fill(name)
  assert board.locator('.band103[data-band="'+band+'"]').get_by_text(name,exact=True).count()
  root.locator(".chips98 button").last.click()
  assert not inp.input_value()
  assert board.locator(".legend103 span").all_inner_texts()==counts
  board.locator('.legend103 button:enabled').first.click()
  assert board.locator('.band103').count()==1
  entry.click()
  q('.sheet49[open]').wait_for()
  page.keyboard.press('Escape')
  root.locator('[data-'+k+'view=constants]').first.click()
  root.locator('.song98').first.wait_for()
  fit()
  if g=='sdvx':page.screenshot(path='/tmp/const103.png')
  tab.click()
  q('#lang100').click()
  assert '分類基準' in board.inner_text()
  fit()
  q('#lang100').click()
  root.locator('[data-'+k+'view=table]').first.click()
  assert not board.is_visible()
  if g=='sdvx':page.screenshot(path='/tmp/main103.png')
  page.set_viewport_size(dict(width=1200,height=820))
  tab.click()
  fit()
  page.set_viewport_size(dict(width=344,height=820))
  q('#themeToggle').click()
 assert not errors,errors
 print('bands passed')
 b.close()

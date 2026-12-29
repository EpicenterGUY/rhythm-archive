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
 for g,name in [('sdvx','SuddeИDeath'),('maimai','系ぎて'),('chuni','PANDORA PARADOXXX'),('taiko','Infinite Rebellion')]:
  q('.games48').select_option(g)
  root=q('#'+g+'App')
  root.locator('.tier103').click()
  board=root.locator('.board103')
  board.locator('.entry103').first.wait_for()
  def check():
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
   return board.locator('.legend103 button').all_inner_texts()
  print(g,check())
  if g=='sdvx':page.screenshot(path='/tmp/list104.png')
  board.locator('.layout104').click()
  print('covers',board.locator('img').count())
  check()
  page.screenshot(path='/tmp/'+g+'104.png')
  for i in [1,2,0]:
   board.locator('.axis104 button').nth(i).click()
   print(g,i,check())
   board.locator('.entry103').first.click()
   q('.sheet49[open]').wait_for()
   page.keyboard.press('Escape')
  board.locator('.layout104').click()
  if g=='sdvx':
   level=root.locator('.simple98 .raLine select').first
   level.select_option(label='Lv.18')
   board.locator('.axis104 button').nth(2).click()
   print('18 high',check())
   assert any('미평가' not in x for x in check())
   q('#lang100').click()
   board.locator('.axis104').get_by_text('高スコア',exact=True).wait_for()
   print('ja',check())
   q('#lang100').click()
   board.locator('.axis104 button').first.click()
  root.locator('.simple98 input[type=search]').first.fill(name)
  root.locator('.tier103').evaluate("e=>e.parentNode.children[1].click()")
  root.locator('.title98').first.click()
  note=q('.sheet49[open] .audit99').first
  print(g,note.inner_text())
  assert '자료 일치' in note.inner_text()
  page.keyboard.press('Escape')
  q('#themeToggle').click()
 assert not errors,errors
 b.close()

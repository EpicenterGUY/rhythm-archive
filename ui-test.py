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
 page.on('pageerror',lambda e:(errors.append(str(e)),print(e,e.stack)))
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
 for g in ['maimai','sdvx','chuni','taiko']:
  q('.games48').select_option(g)
  root=q('#'+g+'App')
  menu=root.locator('.more48')
  drawer=root.locator('.drawer105')
  menu.click()
  drawer.wait_for()
  page.wait_for_timeout(300)
  print(g,'drawer',drawer.inner_text())
  page.screenshot(path='/tmp/'+g+'D.png')
  drawer.locator('.links105 button').nth(2).click()
  root.locator('.board103 .entry103').first.wait_for()
  menu.click()
  drawer.locator('.links105 button').first.click()
  def edit():
   page.evaluate("""g=>{let a=archiveProviders[g],c=a.catalog().find(c=>a.eligible32(c)&&(c.ds>14||c.level>17||c.star==10));a.edit(g==='maimai'?a.key(c):c.key)}""",g)
  edit()
  d=q('.editor105[open]')
  d.wait_for()
  memo=d.locator('textarea').first
  memo.fill('hello105')
  def bounds():
   return d.evaluate("""d=>[d.scrollWidth-d.clientWidth,d.querySelector('.modalFoot').getBoundingClientRect().bottom-innerHeight,d.querySelector('.pane105:not([hidden])').scrollWidth-d.querySelector('.pane105:not([hidden])').clientWidth]""")
  for i in [0,1,2]:
   d.locator('.tabs105 button').nth(i).click()
   assert all(v<=1 for v in bounds()),(g,i,bounds())
   if i==2:assert d.locator('.change43,.nearRow').count()
   print(g,i,bounds(),d.locator('.pane105:visible').inner_text()[:75])
   page.screenshot(path='/tmp/'+g+str(i)+'.png')
  d.locator('.tabs105 button').first.click()
  assert memo.input_value()=='hello105'
  d.locator('.modalFoot button').last.click()
  edit()
  assert memo.input_value()=='hello105'
  d.locator('.modalFoot button').nth(1).click()
  menu.click()
  page.keyboard.press('Escape')
  assert not drawer.is_visible()
  menu.click()
  drawer.locator('.links105 button').nth(4).click()
  assert root.locator('.simple98:visible').count()
  menu.click()
  drawer.locator('.launch94').click()
  assert not drawer.is_visible() and q('dialog[open]').count()
  page.keyboard.press('Escape')
  q('#themeToggle').click()
 q('#lang100').click()
 menu.click()
 page.wait_for_timeout(300)
 page.screenshot(path='/tmp/jaD.png')
 assert 'ショートカット' in drawer.inner_text()
 assert not errors,errors
 b.close()

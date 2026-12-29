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
 for g,k in [('sdvx','s'),('maimai',''),('chuni','c'),('taiko','t')]:
  page.set_viewport_size(dict(width=344,height=820))
  q('.gameBtn[data-game="'+g+'"]').evaluate('e=>e.click()')
  root=q('#'+g+'App')
  root.locator('[data-'+k+'view=constants]').first.click()
  panel=root.locator('.simple98')
  rows=root.locator('.song98')
  assert rows.nth(2).bounding_box()['y']<820
  assert root.locator('.quick92 button:visible').count()==4
  def fits():assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  fits()
  f=panel.locator('.filterBtn98')
  y=f.bounding_box()['y']
  f.click()
  assert panel.locator('.filter98').is_visible() and abs(y-f.bounding_box()['y'])<2
  fits()
  view=panel.locator('select:has(option[value="compact96"])')
  view.select_option('compact96')
  assert root.locator('.raList > details').count()
  view.select_option('rank')
  panel.locator('.toolsBtn98').click()
  assert panel.locator('.tools98').is_visible() and not panel.locator('.filter98').is_visible()
  fits()
  panel.locator('.toolsBtn98').click()
  rows.first.locator('.inline98 button').last.click()
  page.keyboard.press('Escape')
  root.locator('.more48').click()
  root.locator('.menu98').get_by_text('프로필',exact=True).click()
  assert panel.locator('.personal98').is_visible() and not root.locator('.menu98').is_visible()
  panel.locator('.personal98 > summary').click()
  page.set_viewport_size(dict(width=1280,height=820))
  fits()
  root.locator('.more48').click()
  page.keyboard.press('Escape')
  assert not root.locator('.menu98').is_visible()
  q('#themeToggle').click()
  print(g,'OK')
 assert not errors,errors
 b.close()

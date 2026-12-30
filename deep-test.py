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
 for g,n in [('maimai',22),('sdvx',30)]:
  items=page.evaluate("""g=>archiveProviders[g].catalog().flatMap(c=>{let k=g==='maimai'?c.title+'@'+c.type+c.idx:c.sid+c.diff;if(!books109[k])return [];return [[k,c.title,c.level,!!match107(g,c)?.deep,archiveProviders[g].dims106?.(c)?.[0]]]})""",g)
  assert len(items)==n and all(i[3] for i in items),items
  print(g,n)
  q('.games48').select_option(g)
  root=q('#'+g+'App')
  root.locator('nav.moduleTabs button').nth(1).click()
  root.locator('.filterBtn98').click()
  pat=root.locator('.pattern107')
  pat.select_option('deep109')
  root.locator('.filterBtn98').click()
  for lang in ['ko','ja']:
   if lang=='ja':q('#lang100').click()
   assert pat.input_value()=='deep109'
   root.locator('.title98').first.click()
   group=q('.sheet49[open] .study109')
   group.locator('summary').first.click()
   group.locator('summary').last.click()
   if lang=='ja':assert group.locator('input').first.input_value()=='14.125'
   assert ('심층 공략' if lang=='ko' else '詳細攻略') in group.inner_text()
   group.locator('input').first.fill('14.125')
   group.locator('input').last.fill('14.025')
   print(group.inner_text())
   assert '-0.100' in group.inner_text() and group.locator('.axes109 b').count()==8
   assert group.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
   page.keyboard.press('Escape')
  q('#lang100').click()
 assert not errors,errors
 b.close()

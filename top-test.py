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
 for g,k,name,lv in [('sdvx','s','Everlasting Message','15'),('maimai','','PANDORA PARADOXXX','=14+'),('chuni','c','World Vanquisher','=14+'),('taiko','t','幽玄ノ乱','10')]:
  q('.gameBtn[data-game="'+g+'"]').evaluate('e=>e.click()')
  root=q('#'+g+'App')
  root.locator('.quick92 button').first.click()
  lab=root.locator('.lab90')
  rows=lab.locator('.goalRow88')
  rows.first.wait_for()
  for i in [0,1]:
   lab.locator('.tabs90 button').nth(i).click()
   assert rows.count()==100,(g,i,rows.count())
   values=rows.locator('progress').evaluate_all('xs=>xs.map(x=>x.value)')
   assert values==sorted(values,reverse=True)
  lab.locator('.level92').select_option(lv)
  assert rows.count()<=100
  lab.locator('.switch99').click()
  lab.locator('.level92').select_option(index=0)
  lab.locator('summary').first.click()
  panel=root.locator('.simple98')
  panel.get_by_label('상수표 검색').fill(name)
  root.locator('.title98').first.click()
  dlg=q('.sheet49[open]')
  print(g,dlg.locator('.audit99').inner_text())
  assert '자료 일치' in dlg.locator('.audit99').inner_text()
  assert dlg.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
  if g=='sdvx':page.screenshot(path='/tmp/peer99.png')
  for i in [0,1]:
   dlg.locator('.near99 .tabs90 button').nth(i).click()
   rank=int(dlg.locator('.facts49 b').nth(2+i).inner_text().replace('위','').replace(',',''))
   peers=dlg.locator('.peer99')
   last=g=="maimai" and i==1
   assert peers.count()==(1 if rank==1 or last else 2)
   target=rank-1 if last else rank+1
   assert str(target)+"위" in peers.last.inner_text()
  peers.last.click()
  assert dlg.locator(".facts49 b").nth(3).inner_text()==str(target)+"위"
  assert dlg.locator(".near99 button[aria-pressed=true]").inner_text()=="레벨 앞뒤"
  page.keyboard.press('Escape')
  q('#themeToggle').click()
 assert not errors,errors
 b.close()

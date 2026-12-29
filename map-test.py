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
 page.evaluate("""()=>{
  const p=archiveProviders.sdvx,r=p.rows().filter(r=>!r.removed&&+r.level===15);
  r.slice(0,10).forEach((x,i)=>p.external().records.set(x.key,{score:i<3?9950000:9400000,lamp:i<8?'COMP':'CRASH'}))
 }""")
 q('.hubHero .launch93').click()
 dlg=q('dialog.map93[open]')
 cells=dlg.locator('.heat93')
 cells.first.wait_for()
 assert cells.count()==20
 import re
 def counts():
  groups=[list(map(int,re.search(r'· (\d+) / (\d+)',label).groups())) for label in cells.evaluate_all('a=>a.map(e=>e.getAttribute("aria-label"))')]
  return sum(k for k,n in groups),sum(n for k,n in groups)
 print(counts())
 assert counts()[0]==10 and counts()[1]>25000
 assert dlg.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
 for i,n in [(1,8),(2,3),(0,10)]:
  dlg.locator('.modes93 button').nth(i).click()
  assert counts()[0]==n
 dlg.locator('.matrix93 button').filter(has_text='사볼').click()
 dlg.locator('select').first.select_option('15')
 dlg.locator('select').last.select_option('done')
 assert dlg.locator('.rows93 article').count()==10
 dlg.locator('.rows93 article div button').first.click()
 q('dialog.sheet49[open]').wait_for()
 page.keyboard.press('Escape')
 dlg.locator('.rows93 article').first.get_by_text('담기',exact=True).click()
 q('dialog.library56[open]').wait_for()
 page.keyboard.press('Escape')
 cells.nth(14).click()
 assert 'SOUND VOLTEX' in dlg.locator('.detail93 strong').inner_text()
 dlg.locator('.raFold summary').first.click()
 assert dlg.locator('.award93').count()==5
 page.keyboard.press('Escape')
 q('#themeToggle').click()
 q('.gameBtn[data-game=maimai]').evaluate('e=>e.click()')
 q('#maimaiApp .more48').click()
 q('#maimaiApp .launch93').click()
 cells.first.wait_for()
 assert 'maimai' in dlg.locator('.detail93 strong').inner_text()
 assert not errors,errors
 print('map passed')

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
 for g,k,lv in [('sdvx','s','15'),('maimai','','=14+'),('chuni','c','=14+'),('taiko','t','10')]:
  q('.gameBtn[data-game="'+g+'"]').evaluate('e=>e.click()')
  q('[data-'+k+'view=constants]').first.evaluate('e=>e.click()')
  panel=q('#'+('viewConstants' if not k else g+'ViewConstants'))
  panel.locator('.constantStats').evaluate('e=>e.parentElement.open=true')
  def export():
   with page.expect_download() as dl:panel.get_by_text('CSV 저장',exact=True).evaluate('e=>e.click()')
   with open(dl.value.path(),encoding='utf-8-sig') as f:return list(csv.DictReader(f))
  data=export()
  import re
  def inspect(records):
   assert records
   num=0
   for prefix in ['','종합 · ','클리어 · ','고득점 · ','풀콤보 · ','퍼펙트 · ','개인 체감 · ']:
    value=prefix+'상수' if prefix else '세부 상수'
    ranked=sorted((r for r in records if r[value]),key=lambda x:int(x[prefix+'전체 순위']))
    levels=collections.Counter()
    previous=float('inf')
    for i,r in enumerate(ranked,1):
     assert re.fullmatch(r'\d+\.\d{3}',r[value])
     assert int(r[prefix+'전체 순위'])==i
     levels[r['레벨']]+=1
     assert int(r[prefix+'레벨 순위'])==levels[r['레벨']]
     assert float(r[value])<=previous
     previous=float(r[value])
    num+=len(ranked)
   print(g,len(records),num)
  inspect(data)
  panel.locator('.filterBtn98').click()
  panel.get_by_label('수록 상태').select_option('all')
  inspect(export())
  if g!='sdvx':
   for area in ['jp','intl']:
    panel.get_by_label('판본',exact=True).select_option(area)
    inspect(export())
 assert not errors,errors

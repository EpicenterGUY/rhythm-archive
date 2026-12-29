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
  def check(data):
   counts=collections.Counter()
   rows=[r for r in data if r['세부 상수']]
   assert all('주관적' in r['순위 안내'] for r in data)
   assert sorted(int(r['전체 순위']) for r in rows)==list(range(1,len(rows)+1))
   last=999
   for r in sorted(rows,key=lambda r:int(r['전체 순위'])):
    for key in ['세부 상수','기준 상수','원상수']:
     if r.get(key):assert re.fullmatch(r'\d+\.\d{3}',r[key])
    counts[r['레벨']]+=1
    assert int(r['레벨 순위'])==counts[r['레벨']]
    assert float(r['세부 상수'])<=last
    last=float(r['세부 상수'])
   print(g,len(rows),sum(bool(x['동점 정렬']) for x in rows),sum(any(w in x['동점 정렬'] for w in ['표시 순서만','ID순']) for x in rows))
  check(data)
  panel.get_by_label('상수표 레벨').select_option(lv)
  root=q('#'+g+'App')
  root.locator('.quick92 button').last.click()
  q('dialog.skill92[open] .routeButton96').first.click()
  dlg=q('dialog.route96[open]')
  dlg.get_by_label('연습 레벨').select_option('prev')
  assert dlg.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
  assert dlg.locator('article').count()==3,dlg.inner_text()
  dlg.get_by_label('집중 요소').select_option('2')
  dlg.locator('input[type=checkbox]').check()
  vals=[float(re.search(r'≈([0-9.]+)',s).group(1)) for s in dlg.locator('article').all_inner_texts()]
  assert len(set(vals))==3 and vals==sorted(vals)
  dlg.get_by_text('목표와 VS',exact=True).first.click()
  assert q('dialog.dna91[open] svg polygon').count()==6
  page.keyboard.press('Escape')
  dlg.locator('.save96').click()
  assert dlg.locator('.save96').is_disabled()
  assert page.evaluate("JSON.parse(localStorage.getItem('rhythm-folders:v57')).folders[0].items.length")==3*(['sdvx','maimai','chuni','taiko'].index(g)+1)
  page.keyboard.press('Escape')
  page.keyboard.press('Escape')
  q('#themeToggle').click()
 assert not errors,errors
 q('.gameBtn[data-game=home]').evaluate('e=>e.click()')
 q('.hubHero .launch93').click()
 dlg=q('dialog.map93[open]')
 dlg.locator('.heat93').first.wait_for()
 with page.expect_download() as dl:dlg.locator('.export96').click()
 with open(dl.value.path(),encoding='utf-8-sig') as f:combo=list(csv.DictReader(f))
 assert len(combo)>25000
 assert [int(r['통합 순위']) for r in combo]==list(range(1,len(combo)+1))
 assert all(re.fullmatch(r'\d+\.\d{3}',r[k]) for r in combo for k in ['세부 상수','통합 상대 상수'])
 assert all(float(x['통합 상대 상수'])>=float(y['통합 상대 상수']) for x,y in zip(combo,combo[1:]))
 assert dlg.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
 print('combined passed',len(combo))
 assert not errors,errors

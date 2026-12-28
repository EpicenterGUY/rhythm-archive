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
 import csv,itertools
 page.set_default_timeout(18000)
 for game in ['chuni','sdvx','taiko','maimai']:
  q('[data-game='+game+']').first.evaluate('e=>e.click()')
  root=q('#'+game+'App')
  root.get_by_text('보관함' if game=='sdvx' else '상수표',exact=True).first.click()
  section=root.locator('section:has(.raList)').last
  def export():
   with page.expect_download() as archive:section.get_by_text('CSV 저장').click()
   with archive.value.path().open(encoding='utf-8-sig') as stream:return list(csv.DictReader(stream))
  rows=export()
  assert rows
  ties=[]
  for v,block in itertools.groupby(rows,key=lambda r:r['세부 상수']):
   group=list(block)
   if not v:continue
   start,end=[int(r['전체 순위']) for r in [group[0],group[-1]]]
   expected=f'{start:,}~{end:,}위' if start!=end else ''
   assert all(r['전체 동점 범위']==expected for r in group)
   if expected:ties.extend(group)
  assert [int(r['전체 순위']) for r in rows if r['세부 상수']]==list(range(1,1+sum(bool(r['세부 상수']) for r in rows)))
  est=[r for r in rows if r['상수 근거']=='중앙값 추정']
  print(game,len(rows),'ties',len(ties),'estimates',len(est),'missing',sum(not r['세부 상수'] for r in rows))
  if game=='chuni':
   if fixtures:assert len(est)==7
   for r in est:
    print(r['곡명'],r['세부 상수'],r['전체 순위'],r['근거'])
    assert r['신뢰도']=='매우 낮음' and not r['기준 상수'] and r['난이도']=='EXP'
  section.get_by_text('필터 · 정렬').first.click()
  section.get_by_label('신뢰도',exact=True).select_option('ties')
  assert export()==ties
  section.locator('.raList summary').first.click()
  assert '동점 내 정렬 기준' in section.locator('.raSong').first.inner_text()
  assert page.evaluate('document.body.scrollWidth')<=380
 assert not errors,errors
 b.close()

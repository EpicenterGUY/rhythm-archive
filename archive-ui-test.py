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
 page.set_default_timeout(20000)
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
 for game in ['maimai','chuni','taiko','sdvx']:
  q('[data-game='+game+']').first.evaluate('e=>e.click()')
  root=q('#'+game+'App')
  for w in [344,780,1200,380]:
   page.set_viewport_size(dict(width=w,height=820))
   assert page.evaluate('document.body.scrollWidth')<=w,(game,w,page.evaluate('document.body.scrollWidth'))
  print(game,'widths OK')
  if game=='sdvx':continue
  root.locator('.raHead button').click()
  root.locator('.raManager[open] .vhead button').click()
  if game=='taiko':continue
  root.get_by_text('상수표',exact=True).first.click()
  section=root.locator('section:has(.raList)').last
  print(section.locator('.raHint').first.inner_text())
  if game=='chuni':assert '미평가' in section.locator('.raList summary').last.inner_text()
  section.locator('.raList summary').first.click()
  row=section.locator('.raSong').first
  assert 'youtube' in row.locator('a').get_attribute('href')
  rank=row.locator('.raNum').inner_text()
  title=row.locator('a').inner_text()
  section.locator('input').fill(title)
  if not section.locator('.raList details[open]').count():section.locator('.raList summary').first.click()
  assert row.locator('.raNum').inner_text()==rank
  row.locator('button').click()
  mai=game=='maimai'
  q('#editAch' if mai else '#chuniEditScore').fill('99.5678' if mai else '1000123')
  q('#saveOne' if mai else '#chuniEditSave').click()
  assert row.locator('.raScore').inner_text().replace(',','')==('99.5678%' if mai else '1000123')
  with page.expect_download() as d:section.get_by_text('CSV 저장').click()
  assert title in d.value.path().read_text(encoding='utf-8')
  section.get_by_text('조건 초기화').click()
  section.locator('.raLine select').select_option('14')
  assert 'Lv.14' in section.locator('.raList summary').first.inner_text()
  root.get_by_text('수록곡',exact=True).first.click()
  assert not section.is_visible()
  print(game,'record, rank, CSV, filters OK')
 assert not errors,errors

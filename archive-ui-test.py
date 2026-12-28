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
 for game in ['maimai','chuni','taiko','sdvx']:
  q('[data-game='+game+']').first.evaluate('e=>e.click()')
  root=q('#'+game+'App')
  for w in [344,780,1200,380]:
   page.set_viewport_size(dict(width=w,height=820))
   assert page.evaluate('document.body.scrollWidth')<=w,(game,w,page.evaluate('document.body.scrollWidth'))
  print(game,'widths OK')
  if game=='sdvx':continue
  root.locator('.raHead button:last-child').click()
  root.locator('.raManager[open] .vhead button').click()
  if game=='taiko':
   root.get_by_text('상수표',exact=True).first.click()
   section=root.locator('section:has(.raList)').last
   import csv
   results=[]
   for mode,label in [('clear','클리어'),('fc','풀콤보'),('dfc','전량')]:
    section.get_by_label('목표',exact=True).select_option(mode)
    with page.expect_download() as dl:section.get_by_text('CSV 저장').click()
    with dl.value.path().open(encoding='utf-8-sig') as stream:rows=list(csv.DictReader(stream))
    assert rows and all(r['목표']==label and int(r['전체 순위'])==i and r['신뢰도'] for i,r in enumerate(rows,1))
    compared=[r for r in rows if '일본 난이도 토론 위키' in r['근거']]
    if mode=='clear':
     assert compared and all(r['난이도'] in ('oni','ura') for r in compared)
     assert all(r['신뢰도']=='낮음' for r in compared if '평가 차이 큼' in r['근거'])
     print('Japanese clear ratings',len(compared))
    else:assert not compared
    tiers=[r for r in rows if '태고위키' in r['근거']]
    assert tiers and (mode=='clear' or all(r['레벨']=='10' for r in tiers))
    checked=[r for r in rows if '일본 위키 별점·콤보 일치' in r['근거']]
    assert {r['난이도'] for r in checked}=={'easy','normal','hard','oni','ura'}
    print(mode,'verified',len(checked))
    print(mode,len(rows),len(tiers))
    results.append([(r['곡명'],r['세부 상수']) for r in rows])
   assert results[0]!=results[1]!=results[2] and results[0]!=results[2]
   section.get_by_text('필터 · 정렬').first.click()
   section.get_by_label('신뢰도',exact=True).select_option('verified')
   assert f'{len(checked):,}채보' in section.locator('.raPanel > .raHint').first.inner_text()
   section.get_by_label('신뢰도',exact=True).select_option('보통')
   assert section.locator('.raList summary').count()
   section.get_by_text('조건 초기화').click()
   assert section.get_by_label('목표',exact=True).input_value()=='clear'
   continue
  root.get_by_text('상수표',exact=True).first.click()
  section=root.locator('section:has(.raList)').last
  print(section.locator('.raPanel > .raHint').first.inner_text())
  if game=='chuni':
   import csv,re
   with page.expect_download() as archive:section.get_by_text('CSV 저장').click()
   with archive.value.path().open(encoding='utf-8-sig') as stream:entries=list(csv.DictReader(stream))
   rated=[r for r in entries if r['세부 상수']]
   assert len(entries)-len(rated)<100
   assert all(re.fullmatch(r'\d+\.\d{3}',r['세부 상수']) and int(r['전체 순위'])==i for i,r in enumerate(rated,1))
   assert all(float(r['기준 상수'])==int(r['레벨'].rstrip('+'))+0.5*r['레벨'].endswith('+') for r in entries if int(r['레벨'].rstrip('+'))<10)
   assert entries[len(rated):]==[r for r in entries if not r['세부 상수']]
   if len(entries)>len(rated):assert '미평가' in section.locator('.raList summary').last.inner_text()
  section.locator('.raList summary').first.click()
  row=section.locator('.raSong').first
  assert 'youtube' in row.locator('a').first.get_attribute('href')
  rank=row.locator('.raNum').inner_text()
  title=row.locator('a').first.inner_text()
  section.locator('input[type=search]').fill(title)
  if not section.locator('.raList details[open]').count():section.locator('.raList summary').first.click()
  assert row.locator('.raNum').inner_text()==rank
  row.get_by_text('기록',exact=True).click()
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
 for game in ['sdvx','taiko','maimai','chuni']:
  q('[data-game='+game+']').first.evaluate('e=>e.click()')
  root=q('#'+game+'App')
  root.get_by_text('프로필',exact=True).first.click()
  section=root.locator('section:has(.raList)').last
  print(game,section.locator('.raPanel > .raHint').first.inner_text(),section.locator('.raProfile article').first.inner_text()[:65])
  assert section.locator('.raProfile').evaluate('d=>d.open')
  panel=section.locator('.profile29')
  assert panel.count()==1
  key='rhythm-profile:v29:'+game
  val={'maimai':'15250','chuni':'16.00','sdvx':'18.500','taiko':'14'}[game]
  if game=='taiko':panel.locator('select').select_option(val)
  else:panel.locator('input').fill(val)
  panel.get_by_text('적용',exact=True).click()
  assert '상위' in panel.locator('.p29top').inner_text()
  if game=='maimai':assert '50%' in panel.locator('.p29top').inner_text()
  print(game,panel.locator('.p29top').inner_text())
  panel.get_by_text('오늘 기록 남기기').click()
  panel.get_by_text('오늘 기록 갱신').click()
  assert panel.locator('.p29graph button').count()==1
  page.set_viewport_size(dict(width=344,height=820))
  comparison=panel.locator('.p30')
  comparison.locator('summary').click()
  assert comparison.locator('.p30grid > *').count()==18
  if game=='sdvx':
   assert '19명 / 100명' in panel.inner_text()
   assert '14,624명' in comparison.inner_text()
   assert '56,136명' in comparison.inner_text()
  if game=='chuni':
   assert '125명 / 260명' in panel.inner_text()
   assert '37명' in comparison.inner_text()
  if game=='taiko':assert '달인' in comparison.inner_text()
  assert panel.evaluate("e=>e.scrollWidth<=e.clientWidth")
  comparison.locator('summary').click()
  assert page.evaluate("document.body.scrollWidth")<=344
  page.set_viewport_size(dict(width=380,height=820))
  panel.locator('details').first.locator('summary').click()
  panel.get_by_text('해제',exact=True).click()
  assert page.evaluate("k=>JSON.parse(localStorage.getItem(k)).manual",key)==0
  section.get_by_text('조건 초기화').click()
  section.locator('.raProfile > summary').click()
  trust=section.get_by_label('신뢰도',exact=True)
  trust.evaluate('e=>e.closest("details").open=true')
  trust.select_option('support')
  print(game,'additional evidence',section.locator('.raPanel > .raHint').first.inner_text())
  assert section.locator('.raList summary').count()
  section.locator('.raList summary').first.evaluate('e=>e.parentNode.open=true')
  assert '신뢰도' in section.locator('.raSong').first.inner_text()
  trust.select_option('')
  trust.evaluate('e=>e.closest("details").open=false')
  scope=section.locator('.raQuick select').last
  region=section.locator('.raQuick select').first
  for opt in region.locator('option').all():
   region.select_option(opt.get_attribute('value'))
   print(opt.inner_text(),section.locator('.raPanel > .raHint').first.inner_text())
  region.select_option('')
  scope.select_option('deleted')
  print('삭제',section.locator('.raPanel > .raHint').first.inner_text())
  section.locator('.raList summary').first.click()
  row=section.locator('.raSong').first
  assert '≈' in row.locator('.raNum').inner_text()
  assert row.locator('.raRemoved').count()
  row.locator('.raStar').click()
  section.locator('.raQuick button').click()
  assert section.locator('.raSong').count()==1
  if game!='sdvx':
   row.get_by_text('기록',exact=True).click()
   root.locator('.raEditor input').fill('98.1' if game=='maimai' else '900000')
   root.locator('.raEditor').get_by_text('저장',exact=True).click()
   print(row.locator('.raScore').inner_text())
  assert page.evaluate('document.body.scrollWidth')<=380
  section.locator('.raProfile > summary').click()
  with page.expect_download() as d:section.get_by_text('보관함 백업').click()
  saved=d.value.path()
  row.locator('.raStar').click()
  assert not row.count()
  section.locator('input[type=file]').set_input_files(saved)
  row.wait_for()
  assert row.locator('.raStar').get_attribute('aria-pressed')=='true'
  root.locator('nav button').first.click()
  assert not section.is_visible()
 assert not errors,errors

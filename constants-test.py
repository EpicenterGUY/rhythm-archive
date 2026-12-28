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
  names=['종합','클리어','고득점','풀콤보','퍼펙트','개인 체감']
  print(g,[sum(bool(r[name+' · 상수']) for r in data) for name in names],flush=True)
  for name in names:
   rows=[r for r in data if r[name+' · 상수']]
   v=sorted(float(r[name+' · 상수']) for r in rows)
   for r in rows:
    assert int(r[name+' · 전체 순위'])==len(v)-bisect.bisect_right(v,float(r[name+' · 상수']))+1
  box=panel.locator('.goal88')
  box.locator('summary').first.click()
  assert box.locator('.six88 button').count()==6
  for j in [1,2,3,4,5,0]:
   box.locator('.six88 button').nth(j).click()
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  if g=='sdvx':
   box.locator('.six88 button').nth(1).click()
   box.get_by_text('외부 등급만',exact=True).click()
   assert '2028개 표시' in box.inner_text()
   box.get_by_text('외부 등급만 ✓ · 해제',exact=True).click()
   assert '2403개 표시' in box.inner_text()
   box.locator('.six88 button').nth(0).click()
  first=box.locator('.goalRow88').first
  first.locator('.strip88 summary').click()
  assert first.locator('.strip88 small').count()>=6
  if g=='chuni':
   first.get_by_text('미확인 목표 직접 평가',exact=True).click()
   first.get_by_label('풀콤보 직접 평가').fill('15.123')
   first.get_by_text('내 평가 저장',exact=True).click()
   box.locator('.six88 button').nth(3).click()
   assert '15.123' in first.inner_text()
   assert '내 평가' in first.inner_text()
   first.locator('.strip88 summary').click()
   first.get_by_text('미확인 목표 직접 평가',exact=True).click()
   first.get_by_label('풀콤보 직접 평가').fill('')
   first.get_by_text('내 평가 저장',exact=True).click()
   assert not box.locator('.goalRow88').count()
  box.locator('summary').first.click()
  if g=='sdvx':
   assert sum(bool(r['평균 점수']) for r in data)==2707
   assert sum(bool(r['메달 출처']) for r in data)==13
   sort=panel.locator('select:has(option[value=vf870])')
   for i,name in enumerate(['Coral','Argento','Eldora','Crimson']):
    sort.evaluate('(e,v)=>{e.value=v;e.dispatchEvent(new Event("change"))}','vf87'+str(i))
    medals=export()
    assert len(medals)==13
    rates=[int(r[name+' 보유자 20261225'])/int(r[name+' 등록자']) for r in medals]
    assert rates==sorted(rates)
    assert panel.locator('.medal87').count()==52
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
   sort.evaluate('e=>{e.value="avg87";e.dispatchEvent(new Event("change"))}')
   means=[int(r['평균 점수']) for r in export()]
   assert len(means)==2707 and means==sorted(means)
   sort.evaluate('e=>{e.selectedIndex=0;e.dispatchEvent(new Event("change"))}')
  levels=collections.defaultdict(list)
  for r in data:
   if r['세부 상수']:levels[r['레벨']].append(round(float(r['세부 상수'])*1000))
  for a in levels.values():a.sort()
  for r in data:
   if not r['세부 상수']:
    assert not r['레벨 공동 순위']
    continue
   a=levels[r['레벨']];x=round(float(r['세부 상수'])*1000)
   assert int(r['레벨 공동 순위'])==len(a)-bisect.bisect_right(a,x)+1
   assert int(r['레벨 동점 끝'])==len(a)-bisect.bisect_left(a,x)
   assert int(r['0.050 상승 시 공동 순위'])==len(a)-bisect.bisect_right(a,x+50)+1
   assert int(r['0.050 하락 시 공동 순위'])==len(a)-bisect.bisect_right(a,x-50)
  panel.get_by_label('상수표 레벨').select_option(lv)
  sub=export()
  print(g,len(data),len(sub),panel.locator('.constantStats').inner_text(),flush=True)
  assert sub and all(r['레벨']==lv.strip('=') for r in sub)
  assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
  if g=='sdvx':
   panel.get_by_label('상수표 검색').fill('キュリオシティ')
   print(panel.locator('.raSong').first.text_content(),flush=True)
   assert export()==[r for r in sub if r['곡명']=='キュリオシティ']
  panel.get_by_label('상수표 검색').fill('')
  panel.get_by_label('수록 상태').select_option('all')
  incl=export()
  assert len(incl)>=len(sub)
  if g!='sdvx':
   for area in ['jp','intl']:
    panel.get_by_label('판본',exact=True).select_option(area)
    assert export()
  print('including removed',g,len(incl))
 assert not errors,errors

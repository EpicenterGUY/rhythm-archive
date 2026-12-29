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
  ordered=sorted((r for r in data if r['세부 상수']),key=lambda r:int(r['전체 순위']))
  weak=[]
  for i,r in enumerate(ordered):
   assert int(r['전체 순위'])==i+1
   expected=[j+1 for j in (i-1,i+1) if 0<=j<len(ordered) and ordered[j]['세부 상수']==r['세부 상수']]
   actual=[int(v) for v in re.findall(r'(\d+)위와 비교',r['동점 정렬'])]
   assert expected==actual
   flags=[int(n) for n in re.findall(r'(\d+)위',r['표시 순서만 구분한 이웃'])]
   if flags:weak.append(r)
   for n in flags:
    assert n in expected and str(i+1)+'위' in ordered[n-1]['표시 순서만 구분한 이웃'].split(' / ')
   for j in expected:
    if str(j)+'위와 비교 · 체인 수 기준' in r['동점 정렬']:
     assert (float(r['DNA · 체인 수'])-float(ordered[j-1]['DNA · 체인 수']))*(j-i-1)>0
  print(g,len(data),len(weak))
  panel.locator('.rank98 > summary').click()
  panel.locator('.filter97').click()
  subset=export()
  assert subset and subset==weak
  panel.locator('.song98 .row98 > summary').first.click()
  panel.locator('.weak97').first.click()
  dlg=q('dialog.peers97[open]')
  assert '표시 순서만' in dlg.inner_text()
  assert dlg.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
  dlg.get_by_text('채보 DNA 비교',exact=True).first.click()
  assert q('dialog.dna91[open] .picks91 button').count()==2
  page.keyboard.press('Escape')
  page.keyboard.press('Escape')
  panel.locator('.filter97').click()
  assert panel.get_by_label('신뢰도',exact=True).input_value()==''
  q('#themeToggle').click()
 assert not errors,errors

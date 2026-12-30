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
  q('.gameBtn[data-game=home]').evaluate('e=>e.click()')
  home=q('.hubCard').filter(has=q('.hubGo[data-go="'+g+'"]')).locator('.actions32')
  home.locator('button').nth(1).click()
  root=q('#'+g+'App')
  bar=root.locator('.quick92 button')
  bar.first.click()
  lab=root.locator('.lab90')
  lab.locator('.level92').select_option(lv)
  lab.locator('.goalRow88').first.wait_for()
  assert lab.evaluate('e=>e.getBoundingClientRect().top')>=55
  assert lab.locator('.tabs90 button').first.evaluate('e=>getComputedStyle(e).backgroundColor')=='rgb(32, 84, 171)'
  bar.nth(1).click()
  root.locator('.goal88 .goalRow88').first.wait_for()
  assert root.locator('.goal88 .level92').input_value()==lv
  bar.nth(2).click()
  q('dialog.dna91[open]').wait_for()
  page.keyboard.press('Escape')
  bar.nth(3).click()
  dlg=q('dialog.skill92[open]')
  assert '표본 부족' in dlg.locator('.chance92').inner_text()
  assert dlg.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
  for i in (0,1,0,0):dlg.locator('.actions92 button').nth(i).click()
  assert '표본 부족' in dlg.locator('.chance92').inner_text()
  dlg.locator('.actions92 button').first.click()
  assert '71%' in dlg.locator('.chance92').inner_text()
  dlg.locator('.actions92 button').last.click()
  assert '표본 부족' in dlg.locator('.chance92').inner_text()
  dlg.locator('.actions92 button').nth(1).click()
  assert '57%' in dlg.locator('.chance92').inner_text()
  page.keyboard.press('Escape')
  bar.nth(3).click()
  assert '57%' in dlg.locator('.chance92').inner_text()
  page.keyboard.press('Escape')
  panel=q('#'+('viewConstants' if not k else g+'ViewConstants'))
  panel.locator('.constantStats').evaluate('e=>e.parentElement.open=true')
  with page.expect_download() as dl:panel.get_by_text('CSV 저장',exact=True).evaluate('e=>e.click()')
  with open(dl.value.path(),encoding='utf-8-sig') as f:data=list(csv.DictReader(f))
  assert [(r['실전 시도'],r['실전 클리어'],r['예상 클리어 (%)']) for r in data if r['실전 시도']]==[('5','3','57')]
  print(g,'passed')
  q('#themeToggle').click()
 assert not errors,errors
 # Synthetic attempts and lamp records stay inside the isolated browser.
 page.evaluate("""()=>{
 const p=archiveProviders.sdvx;
 const rows=p.rows().filter(r=>!r.removed&&+r.level===15);
 localStorage.setItem('archive23:sdvx',JSON.stringify(rows.slice(0,5).map((r,i)=>[JSON.stringify(['',r.key]),{star:true,runs92:i===0?'11':'10'}])))
 }""")
 page.reload()
 page.wait_for_function("window.archiveProviders?.maimai?.catalog().length && window.archiveProviders.chuni.catalog().length && document.querySelector('.taikoSong')")
 page.evaluate("""()=>{
 const p=archiveProviders.sdvx;
 const rows=p.rows().filter(r=>!r.removed&&+r.level===15);
 const m=p.external().records;
 rows.slice(0,80).forEach((r,i)=>m.set(r.key,{score:9500000,lamp:i<50?'COMP':'CRASH'}));
 }""")
 q('.gameBtn[data-game=sdvx]').evaluate('e=>e.click()')
 q('#sdvxApp [data-sview=constants]').first.click()
 q('#sdvxApp .quick92 button').last.click()
 dlg=q('dialog.skill92[open]')
 assert '50/80' in dlg.locator('.levels92').inner_text()
 assert dlg.locator('.tag92').count()
 assert '표본 부족' in dlg.locator('.chance92').inner_text()
 dlg.locator('input').fill('Lv.15')
 dlg.locator('.match92 button').nth(7).click()
 assert '58%' in dlg.locator('.chance92').inner_text()
 assert '다른 5채보' in dlg.locator('.hero92').inner_text()
 assert not errors,errors
 print('peer estimate and tag analysis passed')

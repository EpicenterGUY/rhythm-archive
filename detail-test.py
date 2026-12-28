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
 page.set_default_timeout(15000)
 for game in ['maimai','chuni','taiko','sdvx']:
  q('.games48').select_option(game)
  root=q('#'+game+'App')
  nav=root.locator('nav.moduleTabs')
  print(game,nav.inner_text())
  nav.locator('.more48').click()
  assert nav.locator('.extra48').first.is_visible()
  nav.locator('.more48').click()
  for w in (344,390,780):
   page.set_viewport_size(dict(width=w,height=820))
   assert nav.evaluate("n=>n.scrollWidth<=n.clientWidth+1")
  page.set_viewport_size(dict(width=344,height=820))
  card=root.locator('article:has(.detail49)').first
  card.locator('.detail49').first.click()
  modal=q('.sheet49[open]')
  modal.locator('.chart49 small').first.wait_for()
  print(modal.inner_text()[:180])
  key=modal.locator('select').input_value()
  assert modal.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
  assert modal.locator('a[href*="youtube"]').count()
  modal.get_by_text('닫기',exact=True).click()
  for n in (1,2,2):
   page.evaluate("""([g,k,n])=>{const api=archiveProviders[g];api.external().records.set(k,{score:910000+n,achievements:95+n,lamp:'COMP',crown:'silver'});api.updated()}""",[game,key,n])
  card.locator('.detail49').first.click()
  modal.locator('.chart49 svg').wait_for()
  assert modal.locator('circle').count()==2
  modal.get_by_text('닫기',exact=True).click()
  page.evaluate("([g,k])=>{const a=archiveProviders[g];a.external().records.delete(k);a.updated()}",[game,key])
  card.locator('.detail49').first.click()
  modal.get_by_text('저장된 점수가 없어요.').wait_for()
  modal.get_by_text('닫기',exact=True).click()
  root.locator('.daily48').click()
  q('.arcade41[open]').get_by_text('닫기',exact=True).click()
  nav.locator('[data-view=constants],[data-cview=constants],[data-sview=constants],[data-tview=constants]').click()
  root.locator('.raList:visible > details').first.locator('summary').first.click()
  root.locator('.raList:visible .detail49').first.click()
  assert modal.locator('.facts49').count()
  modal.get_by_text('닫기',exact=True).click()
  print(game,'pass')
 assert not errors,errors
 b.close()

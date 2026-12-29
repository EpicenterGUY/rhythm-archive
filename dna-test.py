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
  complete=sum(all(v for key,v in r.items() if key.startswith('DNA ·')) for r in data)
  print(g,complete,len(data))
  assert complete and any(key.startswith('DNA ·') for key in data[0])
  panel.locator('.launch91').click()
  dlg=q('dialog.dna91[open]')
  picks=dlg.locator('.picks91 button')
  picks.first.click()
  dlg.locator("input").fill("Lv."+lv.lstrip("="))
  dlg.locator('.matches91 button').filter(has_text='DNA 제공').first.click()
  dlg.get_by_text('비슷한 채보',exact=True).click()
  assert dlg.locator('svg polygon').count()==6
  assert 'NaN' not in dlg.inner_html()
  assert dlg.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
  a=picks.first.inner_text()
  dlg.get_by_text('A ↔ B',exact=True).click()
  assert picks.last.inner_text()[5:]==a[5:]
  dlg.get_by_text('대조 채보',exact=True).click()
  dlg.get_by_text('B 해제',exact=True).click()
  assert dlg.locator('svg polygon').count()==5
  picks.last.click()
  dlg.locator('input').fill(picks.first.locator('strong').inner_text())
  assert dlg.locator('.matches91 small').count()
  dlg.locator("input").fill("Lv."+lv.lstrip("="))
  dlg.locator(".matches91 button").filter(has_text="DNA 제공").first.click()
  assert dlg.locator("svg polygon").count()==6
  page.keyboard.press('Escape')
  panel.locator(".raList > details").first.evaluate("e=>e.open=true")
  panel.locator('.compare91').first.click()
  assert dlg.is_visible()
  page.keyboard.press('Escape')
 assert not errors,errors

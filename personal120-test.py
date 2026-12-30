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

 page.set_viewport_size(dict(width=344,height=820))
 q('.games48').select_option('sdvx')
 root=q('#sdvxApp')
 root.locator('.tier103').click()
 board=root.locator('.board103')
 mine=board.locator('.mine120')
 general=board.locator('.axis104 button').first
 entry=board.locator('.entry103').first
 def signature():
  return board.locator('.entry103').evaluate_all('els=>els.map(e=>[e.dataset.chart,e.firstChild.innerText,e.lastChild.innerText])')
 before=signature()
 assert before
 mine.click()
 assert before==signature() and board.locator('.info120').evaluate('e=>e.open')
 general.click()
 # Synthetic skill split, in an isolated context.
 page.evaluate("""()=>{
  const p=archiveProviders.sdvx;
  for(const c of p.catalog()){
   const x=match107('sdvx',c);
   if(!x||x.old108||Math.floor(c.level)!==16)continue;
   p.external().records.set(c.key,{score:pick118(x,'family118_hand')?9300000:9700000})
  }
 }""")
 root.locator('.simple98 .raLine select').first.select_option(label='Lv.16')
 standard=signature()
 mine.click()
 print(board.locator('.info120').inner_text())
 assert board.locator('[data-source120=estimate]').count()
 assert signature()!=standard
 board.locator('.info120 > summary').click()
 jump=board.locator('.jump120').first
 assert jump.count() and '→' in jump.inner_text()
 jump.click()
 assert '→' in q('.sheet49[open] .audit99.detail120').inner_text()
 page.keyboard.press('Escape')
 board.locator('.info120 > summary').click()
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 page.screenshot(path='/tmp/t120.png')
 first=board.locator('[data-source120=estimate]').first
 title=first.locator('strong').first.inner_text()
 original=first.inner_text()
 print(title,original)
 field=root.locator('.simple98 input[type=search]').first
 field.fill(title)
 assert original==first.inner_text()
 first.click()
 dlg=q('.sheet49[open]')
 print(dlg.locator('.audit99.detail120').inner_text())
 dlg.get_by_text('기록 입력',exact=True).first.click()
 q('#sxPersonal').fill('14.321')
 q('#sxMy').select_option('1')
 q('#sdvxEditSave').click()
 direct=board.locator('[data-source120=direct]').first
 direct.wait_for()
 assert '14.321' in direct.inner_text()
 assert '↓' in direct.inner_text() and '#1' not in direct.inner_text()
 direct.click()
 dlg.get_by_text('기록 입력',exact=True).first.click()
 q('#sxPersonal').fill('')
 q('#sdvxEditSave').click()
 feel=board.locator('[data-source120=feel]').first
 assert '-0.200' in feel.inner_text()
 field.fill('')
 general.click()
 assert signature()==standard
 mine.click()
 board.locator('.layout104').click()
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 q('#lang100').click()
 assert mine.inner_text()=='体感'
 assert mine.get_attribute('aria-pressed')=='true'
 board.locator('.axis104 button').nth(1).click()
 assert not board.locator('.info120').count()
 assert not errors,errors
 b.close()

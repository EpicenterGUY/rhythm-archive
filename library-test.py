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
 import json
 def home():q('.gameBtn[data-game=home]').evaluate('e=>e.click()')
 home()
 page.set_viewport_size(dict(width=344,height=820))
 page.get_by_text('통합 검색 · 연습 폴더',exact=True).click()
 lib=q('.library56[open]').first
 click=lambda t:lib.get_by_text(t,exact=True).first.click()
 songs=lib.locator('.song56')
 songs.first.wait_for()
 print(songs.first.inner_text())
 lib.get_by_label('공통 수록 조건').select_option('four')
 print('four',songs.count())
 lib.get_by_label('공통 수록 조건').select_option('multi')
 songs.first.locator('summary').click()
 songs.first.locator('.track56').first.wait_for()
 names=songs.first.locator(':scope > b').all_inner_texts()
 assert len(names)>=2
 assert songs.first.locator('.compare56 button').count()==len(names)
 songs.first.locator('.compare56 button').last.click()
 songs.first.locator('.compare56 button').first.click()
 title=songs.first.locator('summary').evaluate('e=>e.firstChild.textContent')
 print(names,title)
 lib.get_by_label('통합 곡 검색').fill(title)
 assert songs.first.locator('summary').evaluate('e=>e.firstChild.textContent')==title
 songs.first.locator('summary').click()
 click('새 폴더')
 lib.get_by_label('폴더 이름').fill('주말 1')
 click('저장')
 songs.first.locator('summary').click()
 def load():return page.evaluate("JSON.parse(localStorage.getItem('rhythm-folders:v57'))")
 for group in names[:2]:
  songs.first.locator(':scope > b').filter(has_text=group).first.locator('xpath=following-sibling::div[1]').get_by_text('담기',exact=True).click()
 assert len({x['game'] for x in load()['folders'][0]['items']})==2
 for w in (344,780):
  page.set_viewport_size(dict(width=w,height=820))
  assert lib.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
 click('연습 폴더')
 click('이름 변경')
 lib.get_by_label('폴더 이름').fill('집중 연습')
 click('저장')
 before=load()['folders'][0]['items'][0]
 lib.get_by_label('아래로 이동').first.click()
 assert load()['folders'][0]['items'][1]==before
 click('완료')
 assert '1 / 2채보 완료' in lib.inner_text()
 click('상세')
 sheet=q('.sheet49[open]')
 sheet.get_by_text('폴더 담기').click()
 quick=q('.library56[open]').last
 assert quick.get_by_text('이미 담은 채보').is_disabled()
 quick.get_by_text('닫기').click()
 sheet.get_by_text('닫기').click()
 click('닫기')
 saved=load()
 page.get_by_text('통합 백업 · 복원',exact=True).click()
 box=q('.panel50[open]')
 with page.expect_download() as dl:box.get_by_text('4게임 백업 저장').click()
 data=dl.value.path().read_bytes()
 assert json.loads(json.loads(data)['data']['local']['rhythm-folders:v57'])==saved
 page.evaluate("localStorage.removeItem('rhythm-folders:v57')")
 box.locator('input[type=file]').set_input_files(dict(name='backup.json',mimeType='application/json',buffer=data))
 box.locator('input[value=folders]').wait_for()
 assert box.locator('input[value=folders]').is_checked()
 for c in box.locator('input[type=checkbox]:not([value=folders])').all():c.uncheck()
 with page.expect_navigation(timeout=45000):
  box.get_by_text('선택한 게임 복원').click()
 assert load()==saved
 assert not errors,errors
 print('folder restore passed')
 b.close()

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
  if url.startswith("https://cdn.jsdelivr.net/"):
   if not os.getenv('OCR_FIXTURES'):r.continue_();return
   name=url.split("/")[-1];print(name);r.fulfill(path=os.environ["OCR_FIXTURES"]+"/"+name,content_type="application/javascript" if name.endswith("js") else "application/octet-stream",headers={"Access-Control-Allow-Origin":"*"});return
  if url.endswith('index.html'):path='index.html'
  elif url.endswith('score-tools.js'):path='score-tools.js'
  elif url.endswith('sdvx-data.js'):path='sdvx-data.js'
  elif '/otoge-db/' in url:path=fixtures+'/'+('maimai' if '/maimai/' in url else 'chunithm')+'-'+url.split('/')[-1][:-5]
  elif 'meta.salt' in url:path=fixtures+'/meta'
  elif 'taikowiki' in url:path=fixtures+'/taiko'
  if path and not fixtures and path.startswith("/"):r.continue_()
  elif path:r.fulfill(path=path,content_type='text/html' if path.endswith('.html') else 'text/javascript' if path.endswith('.js') else 'application/json')
  else:r.abort()
 page.route('**/*',route)
 page.goto('http://localhost/index.html')
 import base64,re
 page.wait_for_function("window.archiveProviders?.maimai?.catalog().length && window.archiveProviders.chuni.catalog().length && document.querySelector('.taikoSong')")
 page.set_default_timeout(55000)
 for game,value in [('sdvx','9876543'),('maimai','99.5678'),('chuni','1003456'),('taiko','876543')]:
  q('.gameBtn[data-game=home]').first.evaluate('e=>e.click()')
  q('.hubCard:has([data-go='+game+'])').get_by_text('기록 가져오기',exact=True).click()
  m=q('#'+game+'App .extScores')
  title=page.evaluate('g=>archiveProviders[g].rows().find(c=>!c.removed&&!c.extra&&!c.missing).title',game)
  image=page.evaluate("""v=>{const c=document.createElement('canvas');c.width=640;c.height=144;const ctx=c.getContext('2d');ctx.fillStyle='#181820';ctx.fillRect(0,0,640,144);ctx.fillStyle='white';ctx.font='bold 95px sans-serif';ctx.fillText(v,40,108);return c.toDataURL().split(',')[1]}""",value)
  m.locator('input[type=file]').set_input_files(dict(name='score.png',mimeType='image/png',buffer=base64.b64decode(image)))
  m.locator('.ocr38 .raHint').filter(has_text=re.compile('후보|찾지 못|실패|지연')).wait_for()
  print(game,m.locator('.ocr38 .raHint').inner_text(),m.get_by_label('사진 점수').input_value())
  assert m.get_by_label('사진 점수').input_value()==value
  m.get_by_label('사진 곡명 검색').fill(title)
  m.get_by_label('사진 채보 선택').select_option(index=1)
  if game in ('taiko','sdvx'):m.get_by_label('사진 클리어 표시').select_option(index=2)
  m.get_by_text('확인 후 미리보기',exact=True).click()
  print(m.locator('.extResult').inner_text())
  assert page.evaluate('g=>archiveProviders[g].external().records.size',game)==0
  m.get_by_label('사진 점수').fill(value+'99999')
  assert m.locator('.extResult').inner_text()==''
  m.get_by_label('사진 점수').fill(value)
  m.get_by_text('확인 후 미리보기',exact=True).click()
  assert m.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
  m.get_by_text('1건 저장',exact=True).click()
  assert page.evaluate('g=>archiveProviders[g].external().records.size',game)==1
  m.get_by_text('닫기',exact=True).click()
 assert not errors,errors
 b.close()

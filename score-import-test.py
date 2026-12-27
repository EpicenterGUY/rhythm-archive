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
 import csv,io,json
 keys={}
 for g in ['sdvx','chuni','taiko','maimai']:
  print(g,flush=True)
  q('[data-game='+g+']').first.evaluate('e=>e.click()')
  root=q('#'+g+'App')
  root.locator(':scope > .vhead').get_by_text('기록 관리',exact=True).click()
  root.get_by_text('외부 기록 가져오기',exact=True).click()
  dialog=root.locator('.extScores')
  assert dialog.is_visible()
  a=page.evaluate("""g=>{const p=archiveProviders[g];const c=p.rows().find(r=>!r.removed&&!r.missing&&r.title&&r.title.length>1&&!r.title.startsWith('#'));return {...c,store:p.external().key}}""",g)
  keys[g]=a
  title,diff=a['title'],a['diff']
  out=io.StringIO()
  w=csv.writer(out)
  if g=='sdvx':
   w.writerow(['楽曲名','難易度','楽曲レベル','クリアランク','スコアグレード','ハイスコア'])
   w.writerow([title,diff,a['level'],'TRACK COMPLETE','S','9,900,000'])
   w.writerow([title,diff,a['level'],'UC','AAA','9,800,000'])
   w.writerow([title,diff,a['level'],'PUC','S','9,500,000'])
   w.writerow(['없는곡',diff,15,'UC','S','9900000'])
   text=out.getvalue()
  elif g=='maimai':
   text=json.dumps({'records':[dict(title=title,difficulty=diff,type=a['type'],achievements=99.1234,fc='fc')]})
  elif g=='chuni':
   text=title+'\t'+diff+'\t1000345\tAJ'
  else:
   w.writerow(['곡명','코스','점수','왕관'])
   w.writerow([title,diff,'941,223','gold'])
   text=out.getvalue()
  dialog.locator('input').set_input_files({'name':'test.csv','mimeType':'text/csv','buffer':text.encode()})
  save=dialog.locator(':scope > button')
  page.wait_for_timeout(500)
  print(dialog.locator('.extResult').inner_text(),dialog.locator('.extList').inner_text()[:180],flush=True)
  assert save.is_enabled()
  assert page.evaluate("g=>archiveProviders[g].external().records.size",g)==0
  if g=='sdvx':
   assert '제외 2' in dialog.locator('.extResult').inner_text()
   page.screenshot(path='v25/preview.png')
  save.click()
  assert '저장 완료' in dialog.locator('.extResult').inner_text()
  dialog.locator('textarea').fill(text)
  dialog.get_by_text('미리보기',exact=True).click()
  assert save.is_disabled()
  assert '유지 1' in dialog.locator('.extResult').inner_text()
  if g=='sdvx':
   dialog.locator('textarea').fill(json.dumps([dict(title=title,diff=diff,score=9950000,lamp='COMP')]))
   dialog.get_by_text('미리보기',exact=True).click()
   assert '갱신 1' in dialog.locator('.extResult').inner_text()
   assert '9950000 UC' in dialog.locator('.extList').inner_text()
   dialog.locator('textarea').fill('bad')
   assert save.is_disabled()
  if g=='chuni':
   dialog.locator('select').select_option('jp')
   assert save.is_disabled()
   dialog.get_by_text('미리보기',exact=True).click()
   assert '보관 전용 1' in dialog.locator('.extResult').inner_text()
   save.click()
   assert page.evaluate("JSON.parse(localStorage.getItem('archive23:chuni'))[0][1].score")==1000345
  dialog.get_by_text('닫기',exact=True).click()
 page.reload()
 page.wait_for_function("archiveProviders?.maimai?.catalog().length && archiveProviders.chuni.catalog().length && document.querySelector('.taikoSong')")
 for game,c in keys.items():
  r=page.evaluate("x=>archiveProviders[x[0]].external().records.get(x[1])",[game,c['key']])
  print(game,r)
  assert r and r.get('score',r.get('achievements'))=={'sdvx':9900000,'maimai':99.1234,'taiko':941223,'chuni':1000345}[game]
  if game=='sdvx':assert r['lamp']=='UC'
 assert not errors,errors

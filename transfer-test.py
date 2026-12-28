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
 from pathlib import Path
 def home():q('.gameBtn[data-game=home]').evaluate('e=>e.click()')
 def click(s):page.get_by_text(s,exact=True).first.click()
 def seed():
  page.evaluate("""()=>{
   for(const g of ['maimai','chuni','sdvx','taiko']){
    const a=archiveProviders[g],c=a.catalog().find(a.eligible32),s=a.external(),k=g==='maimai'?a.key(c):c.key;
    const r={title:c.title,idx:c.idx,type:c.type,diff:c.diff,achievements:99,score:g==='sdvx'?9710000:980000,lamp:'COMP',crown:'silver',level:c.level};
    s.records.set(k,r);localStorage.setItem(s.key,JSON.stringify([r]));
    localStorage.setItem('archive23:'+g,JSON.stringify([[JSON.stringify(['',k]),{star:true,feel46:0}]]));
    localStorage.setItem('rhythm-profile:v29:'+g,JSON.stringify({manual:10}));
    a.updated();
   }
  }""")
 seed()
 page.reload()
 page.wait_for_function("window.archiveProviders?.maimai?.catalog().length && window.archiveProviders.chuni.catalog().length && document.querySelector('.taikoSong')")
 home()
 click('종합 실력 카드')
 modal=q('.panel50[open]')
 for w in [344,780]:
  page.set_viewport_size(dict(width=w,height=810))
  assert modal.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
 assert 'VOLFORCE' in modal.locator('canvas').get_attribute('aria-label')
 with page.expect_download() as dl:click('카드 이미지 저장')
 assert dl.value.path().read_bytes().startswith(b'\x89PNG')
 modal.get_by_text('닫기').click()
 for g in ['maimai','chuni','sdvx','taiko']:
  q('.gameBtn[data-game='+g+']').evaluate('e=>e.click()')
  q('#'+g+'App .vhead').first.get_by_text('프로필',exact=True).click()
  home()
 click('통합 백업 · 복원')
 def export():
  with page.expect_download(timeout=10000) as dl:click('4게임 백업 저장')
  return json.loads(dl.value.path().read_text())
 pack=export()
 print('backed up',len(pack['data']['local']),[len(s) for s in pack['data']['stores']])
 assert all(len(s)>=4 for s in pack['data']['stores'])
 def upload(p):
  modal.locator('input[type=file]').set_input_files(dict(name='test.json',mimeType='application/json',buffer=json.dumps(p).encode()))
 upload({**pack,'checksum':'bad'})
 modal.get_by_text('내용이 변경',exact=False).wait_for()
 page.evaluate("""async()=>{
  for(const g of ['maimai','chuni','taiko','sdvx']){
   localStorage.removeItem('archive23:'+g);localStorage.removeItem(archiveProviders[g].external().key);
   localStorage.removeItem('rhythm-profile:v29:'+g)
  }
  for(const [db,key] of [['rhythm-scores-v49','scores'],['rhythm-fine-v43','tables']]){
   await new Promise(ok=>{const r=indexedDB.open(db);r.onsuccess=()=>{const tx=r.result.transaction(key,'readwrite');tx.objectStore(key).clear();tx.oncomplete=ok}})
  }
 }""")
 upload(pack)
 modal.locator('.game51').first.wait_for()
 print(modal.inner_text()[:350])
 assert modal.locator('input:checked').count()==4
 page.evaluate("localStorage.setItem('rhythm-profile:v29:chuni','{}')")
 click('선택한 게임 복원')
 modal.get_by_text('미리보기 이후',exact=False).wait_for()
 upload(pack)
 modal.locator('.game51').first.wait_for()
 with page.expect_navigation(timeout=35000):
  with page.expect_download() as dl:click('선택한 게임 복원')
 assert 'Before-Restore' in dl.value.suggested_filename
 page.wait_for_function("window.archiveProviders?.maimai?.catalog().length && window.archiveProviders.chuni.catalog().length && document.querySelector('.taikoSong')")
 home();click('통합 백업 · 복원')
 repack=export()
 assert pack['data']==repack['data'],[k for k,v in pack['data']['local'].items() if repack['data']['local'].get(k)!=v]
 print('roundtrip passed')
 page.evaluate("localStorage.removeItem('archive23:chuni');localStorage.removeItem('archive23:sdvx')")
 upload(pack)
 modal.locator('.game51').first.wait_for()
 for g in ('maimai','chuni','taiko'):
  modal.locator('input[value='+g+']').uncheck()
 with page.expect_navigation(timeout=35000):
  with page.expect_download():click('선택한 게임 복원')
 page.wait_for_function("window.archiveProviders?.maimai?.catalog().length && window.archiveProviders.chuni.catalog().length && document.querySelector('.taikoSong')")
 home();click('통합 백업 · 복원')
 partial=export()
 del pack['data']['local']['archive23:chuni']
 assert partial['data']==pack['data']
 print('selective restore passed')
 assert not errors,errors
 b.close()

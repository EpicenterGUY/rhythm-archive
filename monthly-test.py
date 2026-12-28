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
 def home():q('.gameBtn[data-game=home]').evaluate('e=>e.click()')
 home()
 games=['maimai','sdvx','taiko','chuni']
 page.evaluate("""games=>{
   for(const g of games){
    const api=archiveProviders[g],c=api.catalog().find(api.eligible32);
    window.keys55??={};window.keys55[g]=g==='maimai'?api.key(c):c.key;
    localStorage.setItem('rhythm-profile:v29:'+g,JSON.stringify({days:[['2026-01-26',4,'test'],['2026-02-01',5,'test']]}))
   }
 }""",games)
 page.evaluate("""async games=>{
   const db=await new Promise(ok=>{const r=indexedDB.open('rhythm-scores-v49');r.onsuccess=()=>ok(r.result)});
   await new Promise(ok=>{const tx=db.transaction('scores','readwrite');for(const g of games){
    const score=n=>g==='maimai'?90+n/10000:910000+n;
    const points=[0,5,1,5,7,8,9,10].map((n,i)=>[Date.UTC(2026,0,31,14,59+i),score(n)]);
    tx.objectStore('scores').put(points,[g,'main',keys55[g]]);
   }tx.oncomplete=ok});
   for(const g of games){
    const a=archiveProviders[g],k=keys55[g];
    a.external().records.set(k,{score:910010,achievements:90.001});a.updated()
   }
 }""",games)
 q('.hubHero').get_by_text('월간 결산 · 최고 기록').click()
 modal=q('.report54[open]')
 modal.get_by_label('결산 기간').select_option('2026-02')
 feed=modal.locator('.feed55')
 assert '20건' in feed.inner_text(),feed.inner_text()[:130]
 assert modal.locator('.days54 .won55').count()==1
 modal.locator('.days54 .won55').click()
 assert '1일 저장 28건 · 최고점 갱신 20회' in modal.inner_text()
 assert '1일 · 20건' in feed.inner_text()
 modal.locator('.days54 .won55').click()
 feed.get_by_text('더 보기').click()
 assert feed.locator('article').count()==20
 for game in games:
  modal.get_by_label('결산 게임').select_option(game)
  assert feed.locator('article').count()==5
  print(game,feed.locator('article').last.inner_text())
  assert '2026-01-26 ~ 2026-02-01' in modal.inner_text()
  query=modal.get_by_label('갱신 곡명 검색')
  query.fill('not-a-song-1234')
  assert not feed.locator('article').count()
  query.fill('')
  for w in [344,780]:
   page.set_viewport_size(dict(width=w,height=800))
   assert modal.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
 modal.get_by_label('결산 기간').select_option('2026-01')
 assert not feed.locator('article').count()
 modal.get_by_text('닫기',exact=True).click()
 for game in games:
  home()
  q('.hubCard:has([data-go='+game+'])').get_by_text('내 프로필',exact=True).click()
  t=q('.trophy42:visible')
  t.locator(':scope > summary').click()
  t.get_by_label('대표 칭호').select_option('끈기왕')
  assert t.get_by_label('대표 칭호').input_value()=='끈기왕'
  print(game,'title passed')
 # Preserve an older peak when the graph rolls over its 60 entries.
 prior=page.evaluate('''async()=>{
  const db=await new Promise(ok=>{const r=indexedDB.open('rhythm-scores-v49');r.onsuccess=()=>ok(r.result)});
  const a=archiveProviders.sdvx,k=keys55.sdvx,id=['sdvx','main',k];
  await new Promise(ok=>{const tx=db.transaction('scores','readwrite');
   tx.objectStore('scores').put(Array.from({length:60},(_,i)=>[Date.now()-61000+i*1000,i?9000000+i:9900000]),id);
   tx.oncomplete=ok});
  a.external().records.set(k,{score:9500000});a.updated();
  await new Promise(ok=>setTimeout(ok,50));
  return await new Promise(ok=>{const req=db.transaction('scores').objectStore('scores').get(id);req.onsuccess=()=>ok(req.result[0][2])})
 }''')
 assert prior==9900000
 home()
 q('.hubHero').get_by_text('월간 결산 · 최고 기록').click()
 modal.get_by_label('결산 게임').select_option('sdvx')
 modal.get_by_label('결산 기간').select_option('')
 assert modal.locator('.feed55 article').count()==0
 print('retained peak passed')
 assert not errors,errors
 b.close()

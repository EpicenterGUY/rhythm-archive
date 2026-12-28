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
 page.set_default_timeout(15000)
 def home():
  q('.gameBtn[data-game=home]').first.evaluate('e=>e.click()')
 def read(game):
  return page.evaluate("g=>JSON.parse(localStorage.getItem('rhythm-profile:v29:'+g))",game)
 home()
 save=q('.bar37').get_by_text('오늘 기록 모아 저장')
 save.click()
 assert read('maimai') is None
 page.evaluate("""()=>{
 const day=i=>new Date(Date.now()+32400000-i*86400000).toISOString().slice(0,10);
 for(const [g,v,step] of [['maimai',14000,10],['chuni',14,.05],['sdvx',15,.007],['taiko',5,1]]){
 const days=[91,30,13,7,6,2].map((d,i)=>[day(d),v+i*step,'직접 입력']);
 if(g==='maimai')days.push([day(0),14030,'직접 입력']);
 localStorage.setItem('rhythm-profile:v29:'+g,JSON.stringify({manual:v+6*step,days}));
 }
 }""")
 home()
 def snap(g):return q('.hubCard:has([data-go='+g+']) .snapshot32')
 def period(p):q('.bar37').get_by_text(p,exact=True).click()
 for w in [344,380,780,1200]:
  page.set_viewport_size(dict(width=w,height=860))
  assert page.evaluate('document.body.scrollWidth<=innerWidth')
 page.set_viewport_size(dict(width=380,height=840))
 save.click()
 save.click()
 for game in ['maimai','chuni','sdvx','taiko']:
  assert len(read(game)['days'])==7
 assert read('maimai')['days'][-1][1]==14030
 for p,n in [('전체',7),('90일',6),('30일',5),('7일',3)]:
  period(p)
  assert snap('maimai').locator('.p29graph button').count()==n
 for game,delta in [('maimai','−10'),('sdvx','+0.014'),('chuni','+0.10'),('taiko','+2단계')]:
  assert delta in snap(game).inner_text(),(game,snap(game).inner_text())
  assert snap(game).locator('.gap37').count()==2
 q('.hubCard:has([data-go=sdvx])').get_by_text('내 프로필').click()
 panel=q('#sdvxApp .profile29')
 assert '직전 7일 변화 +0.007' in panel.inner_text()
 panel.locator('.p29graph button').first.click()
 assert '15.028' in panel.locator('.point37').inner_text()
 page.keyboard.press('ArrowRight')
 assert '15.035' in panel.locator('.point37').inner_text()
 panel.get_by_label('다음 저장일').click()
 assert '15.042' in panel.locator('.point37').inner_text()
 panel.get_by_label('이전 저장일').click()
 assert '15.035' in panel.locator('.point37').inner_text()
 panel.get_by_text('30일',exact=True).click()
 home()
 assert snap('sdvx').locator('.p29graph button').count()==5
 page.evaluate('''()=>{
 const days=Array.from({length:90},(_,i)=>[new Date(Date.now()+32400000-(90-i)*86400000).toISOString().slice(0,10),15000,'직접 입력']);
 localStorage.setItem('rhythm-profile:v29:maimai',JSON.stringify({manual:15000,days}))
 }''')
 save.click()
 assert len(read('maimai')['days'])==90
 period('90일')
 assert snap('maimai').locator('.p29graph button').count()==90
 assert '변동 없음' in snap('maimai').inner_text()
 assert not errors,errors
 print('growth OK')
 b.close()

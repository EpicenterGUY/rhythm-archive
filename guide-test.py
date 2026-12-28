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
 for game in ['maimai','chuni','taiko','sdvx']:
  def home():
   q('.gameBtn[data-game=home]').first.evaluate('e=>e.click()')
   return q('.hubCard:has([data-go='+game+'])')
  card=home()
  info=page.evaluate("""g=>{
   const api=archiveProviders[g],groups=new Map(),scores=api.external().records;
   for(const c of api.catalog().filter(api.eligible32)){
    const l=g==='taiko'?c.star:g==='sdvx'?Math.floor(c.level):c.ds;
    const key=l+'|'+(g==='maimai'?c.type:g==='taiko'?c.diff:'');
    if(!groups.has(key))groups.set(key,new Map());
    groups.get(key).set(c.title,c)
   }
   const charts=[...[...groups.values()].sort((a,b)=>b.size-a.size)[0].values()].slice(0,70);
   for(const c of charts)scores.set(g==='maimai'?api.key(c):c.key,{title:c.title,diff:c.diff,score:g==='sdvx'?9500000:980000,achievements:98,crown:'silver',lamp:'COMP'});
   return [charts[0].title,scores.size]
  }""",game)
  page.set_viewport_size(dict(width=344,height=820))
  q('.games48').select_option(game)
  root=q('#'+game+'App')
  def open_guide():
   root.locator('nav .more48').click()
   root.locator('.openGuide52').click()
  open_guide()
  modal=q('.guideDialog52[open]')
  cards=modal.locator('.entry52')
  assert cards.count()==10
  cards.first.get_by_text('상세',exact=True).click()
  q('.sheet49[open]').get_by_text('닫기').click()
  for kind in ['hard','easy']:
   modal.get_by_label('탐색 유형').select_option(kind)
   print(game,kind,cards.count())
   assert cards.count()>0
   for text in cards.locator('small:last-of-type').all_inner_texts():
    val=float(text.split('대비 ')[1].split()[0])
    assert val>=.05 if kind=='hard' else val<=-.05
  cards.first.get_by_text('☆ 북마크').click()
  modal.get_by_label('탐색 상태').select_option('star')
  assert cards.count()==1
  modal.get_by_text('개인 로드맵',exact=True).click()
  assert modal.locator('.stage53').count()==3
  modal.get_by_label('로드맵 목표').select_option('1')
  cards.first.get_by_text('상세',exact=True).click()
  q('.sheet49[open]').get_by_text('닫기').click()
  assert modal.get_by_label('로드맵 목표').input_value()=='1'
  modal.get_by_label('로드맵 목표').select_option('0')
  assert 0<cards.count()<=9
  for w in (344,780):
   page.set_viewport_size(dict(width=w,height=820))
   assert modal.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
  keys=cards.evaluate_all('a=>a.map(n=>n.dataset.key)')
  assert len(set(keys))==len(keys)
  modal.get_by_text('이 로드맵 저장').click()
  assert '저장한 코스' in modal.inner_text()
  modal.get_by_text('닫기',exact=True).click()
  page.evaluate("""([g,k])=>{const api=archiveProviders[g];api.external().records.set(k,{score:g==='sdvx'?9900000:1000000,achievements:100,crown:'gold',lamp:'COMP'});api.updated()}""",[game,keys[0]])
  home().get_by_text('내 프로필',exact=True).click()
  root.get_by_text('개인 로드맵',exact=True).click()
  assert '저장한 코스 · 1/' in modal.inner_text(),modal.inner_text()[:130]
  assert keys==cards.evaluate_all('a=>a.map(n=>n.dataset.key)')
  modal.get_by_text('미달성곡으로 다시 추천').click()
  assert keys[0] not in cards.evaluate_all('a=>a.map(n=>n.dataset.key)')
  modal.get_by_text('닫기',exact=True).click()
  print(game,'ok')
 assert not errors,errors
 b.close()

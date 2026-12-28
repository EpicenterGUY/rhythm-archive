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
  daily=card.get_by_text('오늘의 숙제',exact=True)
  modal=q('.arcade41[open]')
  def press(s):modal.get_by_text(s,exact=True).click()
  daily.click()
  press('예상 · 시뮬')
  assert '예상 보류' in modal.inner_text()
  press('닫기')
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
  home();daily.click()
  modal.get_by_label('숙제 곡 수').select_option('10')
  press('오늘 코스 만들기')
  songs=modal.locator('.song41')
  assert songs.count()==10,(game,songs.count())
  assert '워밍업' in songs.first.inner_text() and '도전' in songs.last.inner_text()
  press('오락실 모드')
  press('완료 ✓')
  assert '1 / 10곡 완료' in modal.inner_text()
  press('기록 입력')
  q('dialog[open]:not(.arcade41)').first.evaluate('e=>e.close()')
  press('닫기')
  home();daily.click()
  assert '1 / 10곡 완료' in modal.inner_text()
  press('예상 · 시뮬')
  modal.get_by_label('예상 곡 검색').fill(info[0])
  opt=page.evaluate("""g=>{
   const api=archiveProviders[g],m=api.external().records;
   return Array.from(document.querySelectorAll('.arcade41[open] select[aria-label="예상 채보"] option')).find(o=>m.has(o.value)).value
  }""",game)
  modal.get_by_label('예상 채보').select_option(opt)
  assert '중간 50%' in modal.inner_text(),modal.inner_text()
  num=modal.locator('input[type=number]')
  num.fill('0')
  assert '점수 범위' in modal.inner_text()
  num.fill({'maimai':'100.5','sdvx':'10000000','taiko':'1000000','chuni':'1009000'}[game])
  print(game,modal.locator('.out41').last.inner_text())
  assert '→' in modal.locator('.out41').last.inner_text()
  if game!='taiko':
   actual=page.evaluate("""([g,k])=>{
    const api=archiveProviders[g],m=api.external().records,old=m.get(k);
    const before=api.measure().value;
    m.set(k,{...old,achievements:100.5,score:g==='sdvx'?10000000:1009000,lamp:'PUC'});
    const after=api.measure().value;m.set(k,old);
    return [before,after]
   }""",[game,opt])
   raw=modal.locator('.out41 strong').last.inner_text().split()
   assert [float(raw[1]),float(raw[3])]==actual,(actual,raw)
  else:assert '풀콤보 이상 0 → 1곡' in modal.locator('.out41').last.inner_text()
  assert page.evaluate("g=>archiveProviders[g].external().records.size",game)==info[1]
  for width in (344,780,380):
   page.set_viewport_size(dict(width=width,height=810))
   assert modal.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
  press('닫기')
 assert not errors,errors
 b.close()

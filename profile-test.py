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
 page.set_default_timeout(6000)
 for game in ['maimai','chuni','taiko','sdvx']:
  def home():
   q('.gameBtn[data-game=home]').first.evaluate('e=>e.click()')
   return q('.hubCard:has([data-go='+game+'])')
  card=home()
  box=q('#'+game+'App .coach32')
  card.get_by_text('연습 추천',exact=True).click()
  box.get_by_text('기록 관리',exact=True).click()
  q('dialog[open]').first.evaluate('e=>e.close()')
  tag=page.evaluate("""g=>{const api=archiveProviders[g],pool=api.catalog().filter(api.eligible32),map=api.external().records;
  const level=c=>g==='taiko'?c.star:g==='sdvx'?Math.floor(c.level):c.ds;
  const groups=new Map();for(const c of pool){const k=[level(c),g==='taiko'?c.diff:g==='maimai'?c.type:''].join('|');if(!groups.has(k))groups.set(k,[]);groups.get(k).push(c)}
  for(const rows of [...groups.values()].sort((a,b)=>b.length-a.length)){const a=[...new Map(rows.map(c=>[c.title,c])).values()];if(a.length<12) continue;
  for(const tag of new Set(a.flatMap(api.tags32))){const t=a.filter(c=>api.tags32(c).includes(tag)),o=a.filter(c=>!api.tags32(c).includes(tag));if(t.length<6||o.length<5)continue;
  for (const [set,weak] of [[t.slice(0,4),true],[o.slice(0,5),false]])for(const c of set){map.set(g==='maimai'?api.key(c):c.key,{title:c.title,diff:c.diff,score:weak?900000:1000000,achievements:weak?94:99,crown:weak?'silver':'gold',lamp:'COMP'})}
  return tag}}}""",game)
  print(game,tag,home().locator('.snapshot32').inner_text())
  assert tag
  card.get_by_text('연습 추천',exact=True).click()
  box.locator('.focus32').wait_for()
  if box.locator('select').count():box.locator('select').select_option(tag)
  assert tag in box.locator('.focus32').inner_text()
  assert box.locator('.rec32 a[href*="youtube"]').count()>=2 and '다시 도전' in box.inner_text()
  for w in [344,780,380]:
   page.set_viewport_size(dict(width=w,height=820))
   assert box.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
  box.locator('.rec32 button[aria-pressed]').first.click()
  box.locator('button[aria-pressed=true]').first.wait_for()
  box.locator('.rec32').first.get_by_text('기록',exact=True).click()
  q('dialog[open]').first.evaluate('e=>e.close()')
  assert '★ 1' in home().locator('.snapshot32').inner_text()
  card.get_by_text('연습 추천',exact=True).click()
  box.locator('.start33').click()
  plan=box.locator('.plan33')
  assert '첫 기록 0 · 향상 0' in plan.inner_text()
  page.evaluate("""g=>{
   const api=archiveProviders[g],m=api.external().records;
   const [a,b]=JSON.parse(localStorage.getItem('rhythm-practice:v33:'+g)).rows;
   const old=m.get(a.key);
   m.set(a.key,{...old,achievements:old.achievements+.125,score:old.score+(g==='taiko'?0:10000),crown:'gold'});
   m.set(b.key,{...old,title:b.title});api.updated()
  }""",game)
  plan.get_by_text('첫 기록 1 · 향상 1',exact=False).first.wait_for()
  assert ('+0.1250%p' if game=='maimai' else '풀콤보' if game=='taiko' else '+10,000점') in plan.inner_text()
  assert '첫 기록 1 · 향상 1' in home().locator('.snapshot32').inner_text()
  card.get_by_text('연습 추천',exact=True).click()
  page.set_viewport_size(dict(width=344,height=820))
  assert plan.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
  plan.get_by_text('연습 목록 비우기',exact=True).click()
  assert not plan.count()
  assert page.evaluate("g=>archiveProviders[g].external().records.size",game)==10
  home()
  print(game,'practice pass')
  page.evaluate("""g=>{const m=archiveProviders[g].external().records;for(const k of [...m.keys()].slice(1))m.delete(k)}""",game)
  card.get_by_text('연습 추천',exact=True).click()
  box.get_by_text('약점 판단을 보류',exact=False).wait_for()
 assert not errors,errors
 b.close()

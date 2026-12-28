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
 page.set_default_timeout(25000)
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
  panel=q('#'+game+'App .radar39')
  panel.locator('summary').first.click()
  panel.locator('.axis39').first.wait_for()
  assert tag in panel.inner_text()
  panel.get_by_text('개인 상수 순위 보기',exact=True).click()
  section=q('#'+game+'App section:has(.raList)').last
  section.locator('.mine39').first.wait_for()
  with page.expect_download() as dl:section.get_by_text('CSV 저장').click()
  import csv
  with dl.value.path().open(encoding='utf-8-sig') as stream:rows=list(csv.DictReader(stream))
  rated=[r for r in rows if r['개인 상수']]
  assert all(int(r['개인 순위'])==i for i,r in enumerate(rated,1))
  assert any(float(r['개인 상수'])>float(r['세부 상수']) and tag in r['보정 유형'] for r in rated)
  assert all(abs(float(r['개인 상수'])-float(r['세부 상수']))<=.20001 for r in rated)
  print(game,'personal rank',len(rated))
  page.evaluate("""g=>{
    const api=archiveProviders[g],map=api.external().records;
    for(const c of api.catalog().filter(api.eligible32).slice(0,800))
     map.set(g==='maimai'?api.key(c):c.key,{title:c.title,diff:c.diff,score:980000,achievements:98,crown:'gold',lamp:'COMP'});
    api.updated()
  }""",game)
  home().get_by_text('내 프로필',exact=True).click()
  if not panel.evaluate('e=>e.open'):panel.locator('summary').first.click()
  panel.locator('svg').wait_for()
  assert panel.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
  print(game,'radar ok')
 assert not errors,errors
 b.close()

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
  def enter():
   home().get_by_text('내 프로필',exact=True).click()
  enter()
  box=q('.active > .raPanel .trophy42:visible')
  box.locator(':scope > summary').click()
  pick=box.get_by_label('대표 칭호')
  pick.select_option('첫 발자국')
  assert pick.input_value()=='첫 발자국'
  box.get_by_label('정복 목표').select_option('2')
  box.locator('details > summary').first.click()
  assert box.locator('.raSong').count()
  for width in (344,780):
   page.set_viewport_size(dict(width=width,height=810))
   assert box.evaluate('e=>e.scrollWidth<=e.clientWidth+2')
  hist=q('.history43:visible')
  hist.locator('summary').click()
  hist.get_by_text('아직 변동',exact=False).wait_for()
  page.evaluate("""game=>new Promise((ok,err)=>{
   const req=indexedDB.open('rhythm-fine-v43');
   req.onsuccess=()=>{
    const t=req.result.transaction('tables','readwrite'),s=t.objectStore('tables'),k=game+'||live|'+(game==='taiko'?'clear':''),a=s.get(k);
    a.onsuccess=()=>{const o=a.result;o.values[0][1]++;s.put(o,k)};
    t.oncomplete=()=>ok(true);t.onabort=err
   }
  })""",game)
  enter()
  assert pick.input_value()=='첫 발자국'
  hist.locator('.change43').first.wait_for()
  assert '-0.001' in hist.inner_text(),hist.inner_text()[:200]
  enter()
  assert hist.locator('.change43').count()==1
  print(game,'OK')
 assert not errors,errors
 b.close()

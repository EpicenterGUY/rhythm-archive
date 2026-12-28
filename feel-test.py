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
  home().get_by_text('내 프로필',exact=True).click()
  panel=q('.ready47:visible')
  panel.locator('summary').click()
  panel.locator('select').wait_for()
  print(game,panel.inner_text()[:240])
  assert '100%' in panel.inner_text()
  panel.locator('select').select_option(index=0)
  assert '판단 보류' in panel.inner_text() or '최고 레벨' in panel.inner_text() or '100%' in panel.inner_text()
  section=q('#'+game+'App section.active:has(.ready47)')
  section.locator('.raProfile > summary').click()
  sort=section.locator('select:has(option[value="personal39"])')
  def select(s,v):s.evaluate('(e,v)=>{e.value=v;e.dispatchEvent(new Event("change"))}',v)
  select(sort,'rank')
  row=section.locator('.raSong').first
  base=row.locator('strong').first.inner_text()
  row.locator('.open46').click()
  modal=q('.feel46[open]')
  modal.locator('select').select_option('2')
  assert '+0.200' in modal.inner_text()
  print(game,modal.locator('.change43').count())
  assert modal.locator('.change43').count()>0
  for w in (344,780):
   page.set_viewport_size(dict(width=w,height=800))
   assert modal.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
  modal.get_by_text('체감 저장').click()
  assert base==row.locator('strong').first.inner_text()
  status=section.locator('select:has(option[value="manual46"])')
  select(status,'manual46')
  assert section.locator('.raSong').count()==1
  select(sort,'personal39')
  assert abs(float(row.locator('strong').first.inner_text()[1:])-float(base[1:])-.2)<1e-6
  row.locator('.open46').click()
  assert modal.locator('select').input_value()=='2'
  modal.locator('select').select_option('0')
  modal.get_by_text('체감 저장').click()
  assert base==row.locator('strong').first.inner_text()
  with page.expect_download() as dl:
   section.get_by_text('보관함 백업',exact=True).evaluate('e=>e.click()')
  import json
  data=json.loads(dl.value.path().read_text())
  assert any(item.get('feel46')==0 for key,item in data['items'])
  row.locator('.open46').click()
  modal.locator('select').select_option('')
  modal.get_by_text('체감 저장').click()
  assert section.locator('.raSong').count()==0
  section.locator('.raProfile input[type=file]').last.set_input_files(dict(name='backup.json',mimeType='application/json',buffer=json.dumps(data).encode()))
  row.wait_for()
  assert '직접 · 적정' in row.inner_text()
  assert page.evaluate('g=>archiveProviders[g].external().records.size',game)==info[1]
  print(game,'passed')
 assert not errors,errors
 b.close()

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

 page.set_viewport_size(dict(width=344,height=820))
 q('.games48').select_option('sdvx')
 root=q('#sdvxApp')
 root.locator('[data-sview=constants]').first.click()
 pat=root.locator('.pattern107')
 print(page.evaluate("""()=>{
  const counts={},groups=[...family118],a=archiveProviders.sdvx.catalog();
  const opts=[...document.querySelector('#sdvxApp .pattern107').options].map(x=>x.value);
  if(new Set(opts).size!==opts.length)throw Error('duplicate options');
  for(const c of a){
   const x=match107('sdvx',c);
   if(!x)continue;
   for(const tag of x.labels)if(!opts.includes(tag)||!jp107[tag])throw Error('missing '+tag);
   for(const [k,tags] of groups){
    if(!opts.includes(k))throw Error(k);
    const m=pick118(x,k);
    if(!!m!==x.labels.some(t=>tags.includes(t)))throw Error(c.title);
    if(m)counts[k]=(counts[k]||0)+1;
   }
  }
  return counts
 }"""))
 field=root.locator('.simple98 input[type=search]').first
 for key,title,tag in [('family118_fx','Vigor','FX 2타→BT'),('한손 AC·BD','Chantilly','한손 AC·BD'),('노브 교대','Innocent','노브 교대'),('family118_keys','take a step forward','이동 트릴')]:
  root.locator('.filterBtn98').click()
  pat.select_option(key)
  root.locator('.filterBtn98').click()
  field.fill(title)
  row=root.locator('.brief98')
  if key=='family118_keys':
   assert row.filter(has_text='HVN').locator('.guide107').first.inner_text().endswith('건반')
   row=row.filter(has_text='EXH')
  assert row.first.locator('.guide107').first.inner_text()==tag
  row.first.locator('.title98').click()
  assert tag in q('.sheet49[open] .match118').inner_text()
  assert q('.sheet49[open] .study109').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
  page.keyboard.press('Escape')
  q('#lang100').click()
  assert pat.input_value()==key
  assert row.first.locator('.guide107').first.inner_text()!=tag
  q('#lang100').click()
  field.fill('')
  print(key,tag)
 root.locator('.filterBtn98').click()
 pat.select_option('')
 root.locator('.filterBtn98').click()
 for word in ['한손처리','fx복합','노브교대','片手着地']:
  field.fill(word)
  root.locator('.brief98 .guide107').first.wait_for()
 assert not errors,errors
 b.close()

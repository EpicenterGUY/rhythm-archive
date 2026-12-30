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
 for g,n in [('chuni',16),('taiko',16),('maimai',40),('sdvx',36)]:
  items=page.evaluate('''g=>archiveProviders[g].catalog().filter(c=>match107(g,c)?.deep).map(c=>{
   const b=match107(g,c).deep;
   if(b.tags.some(t=>!jp107[t])||b.refs.some(t=>!sources107[t])||b.axes.length!==8)throw Error(c.title)
   if(['chuni','taiko'].includes(g)&&match107(g,{...c,notes:0,maxCombo:0})?.deep)throw Error('bad count')
   if(g==='maimai'&&match107(g,{...c,chartNote106:{total:0}})?.deep)throw Error('bad maimai count')
   if(g==='sdvx'&&match107(g,{...c,diff:'NO_CHART'})?.deep)throw Error('bad SDVX chart')
   if(b.sections.length!==2||b.sections.some(s=>!s.includes(' · '))||b.axes.some(x=>x<1||x>5))throw Error('bad guide')
   return c.title
  })''',g)
  print(g,len(items),items)
  assert len(items)==n
  q('.games48').select_option(g)
  root=q('#'+g+'App')
  prefix={'maimai':'','sdvx':'s','chuni':'c','taiko':'t'}[g]
  root.locator('[data-'+prefix+'view=constants]').first.click()
  root.locator('.filterBtn98').click()
  pat=root.locator('.pattern107')
  view=root.locator('.coverage111')
  view.locator('summary').click()
  print(view.locator('summary').inner_text())
  values=view.locator('.grid111 span').all_inner_texts()
  assert sum(map(int,values[3::5]))==n
  assert all(int(values[i+1])==int(values[i+3])+int(values[i+4]) for i in range(0,len(values),5))
  assert view.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
  view.locator('summary').click()
  pat.select_option('todo111')
  assert not root.locator('.flag111').count()
  pat.select_option('deep109')
  assert root.locator('.flag111').count()==n
  root.locator('.filterBtn98').click()
  for lang in ['ko','ja']:
   if lang=='ja':q('#lang100').click()
   assert pat.input_value()=='deep109'
   root.locator('.title98').first.click()
   group=q('.sheet49[open] .study109')
   group.locator('summary').first.click()
   group.locator('summary').last.click()
   if lang=='ja':assert group.locator('input').first.input_value()=='14.125'
   assert ('심층 공략' if lang=='ko' else '詳細攻略') in group.inner_text()
   group.locator('input').first.fill('14.125')
   group.locator('input').last.fill('14.025')
   print(lang,group.inner_text()[:60])
   assert '-0.100' in group.inner_text() and group.locator('.axes109 b').count()==8
   assert group.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
   page.keyboard.press('Escape')
  q('#lang100').click()
 assert not errors,errors
 b.close()

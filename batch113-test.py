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
 import json
 assert page.evaluate("""()=>{
  const tests={maimai:['11+','12','13+','15'],chuni:['11+','12','13+','16'],sdvx:['13','14','15','18','19','20'],taiko:['6','7','9','10']};
  for(const [g,levels] of Object.entries(tests)){
   if(levels.map(level=>scope113(g,{level})).join('')!==(g==='sdvx'?'012211':'0122'))return false;
   if(scope113(g,{level:levels[2],removed:true}))return false
  }
  const tag=drills113.flatMap(x=>x[0]);
  if(new Set(tag).size!==tag.length||tag.some(t=>!jp107[t]))throw Error(tag.filter(t=>!jp107[t]));
  const mixed={level:15,guide107:{parts:[[['old','https://docs.google.com/x'],['직각']],[['new','https://example.org'],['트릴']]]}};
  return plan113('sdvx',mixed).drill==='트릴'&&!plan113('sdvx',{...mixed,level:13})
 }""")
 for g,prefix,minimum in [('maimai','',12),('sdvx','s',14),('chuni','c',12),('taiko','t',7)]:
  q('.games48').select_option(g)
  root=q('#'+g+'App')
  root.locator('[data-'+prefix+'view=constants]').first.click()
  root.locator('.filterBtn98').click()
  view=root.locator('.coverage111')
  view.locator('summary').click()
  values=view.locator('.grid111 span').all_inner_texts()
  sums=[sum(map(int,values[i::5])) for i in range(1,5)]
  print(g,sums)
  assert min(int(v.rstrip('+')) for v in values[::5])>=minimum
  with page.expect_download() as save:view.locator('button').click()
  rows=json.load(open(save.value.path()))['items']
  assert len(rows)==sums[3]==sums[0]-sums[2] and sum(bool(r['practice']) for r in rows)==sums[1]
  assert len(set(x['key'] for x in rows))==len(rows)
  assert all(not {'memo','score','star','uid','goal'}&set(x) for x in rows)
  assert all(not x['practice'] or any(not t['legacy'] for t in x['sources']) for x in rows)
  print('priority',sum(x['priority'] for x in rows))
  view.locator('summary').click()
  pat=root.locator('.pattern107')
  pat.select_option('priority113')
  assert not root.locator('.flag111').count()
  pat.select_option('auto113')
  root.locator('.filterBtn98').click()
  for lang in ['ko','ja']:
   if lang=='ja':q('#lang100').click()
   assert pat.input_value()=='auto113'
   root.locator('.title98').first.click()
   panel=q('.sheet49[open] .auto113')
   assert ('정확도' if lang=='ko' else '精度') in panel.inner_text()
   assert panel.evaluate("e=>e.scrollWidth<=e.clientWidth+1")
   page.keyboard.press('Escape')
  q('#lang100').click()
 assert not errors,errors
 b.close()

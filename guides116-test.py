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
 result=page.evaluate("""()=>{
  const seen=new Set(),counts={};
  for(const g of ['chuni','taiko'])for(const c of archiveProviders[g].catalog()){
   const key=g+'|'+c.title+'|'+c.diff,entry=guide116[key];
   if(!entry)continue;
   if(seen.has(key))throw Error('duplicate '+key);
   seen.add(key);
   const info=match107(g,c);
   if(!info||!(entry.brief?info.brief114===entry.brief:info.deep===entry)||!info.parts.some(([src])=>src[1]===sources107[entry.refs[0]][1]))throw Error(key);
   if(entry.tags.some(t=>!jp107[t])||entry.refs.some(k=>!sources107[k][1].startsWith('https://')))throw Error('invalid '+key);
   for(const wrong of [{...c,title:'?'},{...c,diff:'?'},{...c,notes:0,maxCombo:0},{...c,level:'1',star:1},{...c,removed:true}]){
    const m=match107(g,wrong);
    if(m?.brief114||m?.deep)throw Error('mismatch '+key)
   }
   const label=g+(entry.brief?' note':' deep');
   counts[label]=(counts[label]||0)+1
  }
  if(seen.size!==Object.keys(guide116).length)throw Error('Missing records');
  return counts
 }""")
 print(result)
 assert result=={'chuni note':47,'taiko note':46,'chuni deep':8,'taiko deep':6}
 for g,title in [('chuni','YOUNITHM'),('taiko','Habit')]:
  q('.games48').select_option(g)
  root=q('#'+g+'App')
  root.locator('[data-'+g[0]+'view=constants]').first.click()
  root.locator('.filterBtn98').click()
  pat=root.locator('.pattern107')
  pat.select_option('brief114')
  root.locator('.filterBtn98').click()
  root.locator('.simple98 input[type=search]').first.fill(title)
  for label in ['곡별 연습 포인트','個別練習メモ']:
   assert pat.input_value()=='brief114'
   rows=root.locator('.title98')
   texts=set()
   for i in range(rows.count()):
    rows.nth(i).click()
    panel=q('.sheet49[open] .memo114')
    texts.add(panel.inner_text())
    assert panel.evaluate("e=>e.scrollWidth<=e.clientWidth+1")
    page.keyboard.press('Escape')
   print(texts)
   assert len(texts)==(2 if g=='chuni' else 1) and all(label in s for s in texts)
   q('#lang100').click()
 assert not errors,errors
 b.close()

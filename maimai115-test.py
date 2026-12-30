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
  for(const c of archiveProviders.maimai.catalog()){
   const key=c.title+'|'+c.type+c.idx,entry=mai115[key];
   if(!entry)continue;
   if(seen.has(key))throw Error('duplicate '+key);
   seen.add(key);
   const info=match107('maimai',c);
   if(!info||!(entry.brief?info.brief114:info.deep)||!info.parts.some(([src])=>src[1]===sources107[entry.refs[0]][1]))throw Error(key);
   if(entry.tags.some(t=>!jp107[t])||entry.refs.some(k=>!sources107[k][1].startsWith('https://')))throw Error('invalid '+key);
   for(const wrong of [{...c,title:'?'},{...c,idx:0},{...c,type:'?'},{...c,chartNote106:{total:0}},{...c,level:'1'},{...c,removed:true}]){
    const m=match107('maimai',wrong);
    if(m?.brief114||m?.deep)throw Error('mismatch '+key)
   }
   const label=entry.level+(entry.brief?' note':' deep');
   counts[label]=(counts[label]||0)+1
  }
  if(seen.size!==Object.keys(mai115).length)throw Error('Missing records');
  return [seen.size,counts]
 }""")
 print(result)
 assert result[0]==112
 q('.games48').select_option('maimai')
 root=q('#maimaiApp')
 root.locator('[data-view=constants]').first.click()
 root.locator('.filterBtn98').click()
 pat=root.locator('.pattern107')
 pat.select_option('brief114')
 root.locator('.filterBtn98').click()
 field=root.locator('.simple98 input[type=search]').first
 for title,term in [('Panopticon','7번'),('Last Kingdom','슬라이드'),('系ぎて','트릴')]:
  field.fill(title)
  rows=root.locator('.title98')
  if title=='Panopticon':assert rows.count()==2
  found=[]
  for i in range(rows.count()):
   rows.nth(i).click()
   panel=q('.sheet49[open] .memo114')
   found.append(panel.inner_text())
   assert panel.evaluate("e=>e.scrollWidth<=e.clientWidth+1")
   page.keyboard.press('Escape')
  print(title,found)
  assert len(set(found))==len(found) and any(term in note for note in found)
 q('#lang100').click()
 assert pat.input_value()=='brief114'
 root.locator('.title98').first.click()
 assert '個別練習メモ' in q('.sheet49[open] .memo114').inner_text()
 page.keyboard.press('Escape')
 root.locator('.filterBtn98').click()
 pat.select_option('deep109')
 root.locator('.filterBtn98').click()
 field.fill('Glorious Crown')
 assert root.locator('.title98').count()==2
 for i in range(2):
  root.locator('.title98').nth(i).click()
  print(q('.sheet49[open] .study109').inner_text()[:100])
  page.keyboard.press('Escape')
 assert not errors,errors
 b.close()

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
 results=page.evaluate("""()=>{
  const rows=archiveProviders.sdvx.catalog().filter(c=>sd114[c.sid+c.diff]),count={};
  for(const c of rows){
   const id=c.sid+c.diff,entry=sd114[id],info=match107('sdvx',c);
   if(!info||!(entry.brief?info.brief114:info.deep)||!info.parts.some(([ref])=>ref[1]===sources107[entry.refs[0]][1]))throw Error(id);
   for(const wrong of [{...c,title:'?'},{...c,level:13},{...c,diff:'?'}]){
    const x=match107('sdvx',wrong);if(x?.brief114||x?.deep)throw Error('mismatch '+id)
   }
   if(info.brief114&&plan113('sdvx',{guide107:info,level:entry.level}))throw Error('double count');
   const k=entry.level+(entry.brief?' note':' deep');count[k]=(count[k]||0)+1
  }
  return [rows.length,count]
 }""")
 print(results)
 assert results[0]==108
 q('.games48').select_option('sdvx')
 root=q('#sdvxApp')
 root.locator('[data-sview=constants]').first.click()
 root.locator('.filterBtn98').click()
 pat=root.locator('.pattern107')
 pat.select_option('brief114')
 root.locator('.filterBtn98').click()
 for title,term in [('Two of Us','노브'),('If','출장'),('pique','FX')]:
  root.locator('.simple98 input[type=search]').first.fill(title)
  root.locator('.title98').filter(has_text=title).first.click()
  panel=q('.sheet49[open] .memo114')
  print(panel.inner_text())
  assert term in panel.inner_text() and panel.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
  page.keyboard.press('Escape')
 q('#lang100').click()
 assert pat.input_value()=='brief114'
 root.locator('.title98').first.click()
 assert '個別練習メモ' in q('.sheet49[open] .memo114').inner_text()
 assert not errors,errors
 b.close()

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
 const out={};
 for(const g of ['maimai','sdvx','chuni','taiko']){
  const charts=archiveProviders[g].catalog(),matched=charts.map(c=>[c,match107(g,c)]).filter(x=>x[1]);
  for(const [c,info] of matched){
   if(info.parts.some(([[name,url],tags])=>!url.startsWith('https://')||!tags.length||tags.includes(undefined)))throw Error(c.title);
  }
  out[g]=[matched.length,matched.filter(x=>x[1].old108).length];
 }
 return out
 }""")
 print(results)
 for game,name,tag,expected in [('maimai','Apollo','회전','후렴의 브레이크'),('sdvx','Everlasting Message','FX 트릴','마지막 고밀도')]:
  q('.games48').select_option(game)
  root=q('#'+game+'App')
  root.locator('nav.moduleTabs button').nth(1).click()
  root.locator('.simple98 input[type=search]').first.fill(name)
  root.locator('.filterBtn98').click()
  pat=root.locator('.pattern107')
  pat.select_option(tag)
  root.locator('.filterBtn98').click()
  root.locator('.title98').first.click()
  info=q('.sheet49[open] .sources107')
  print(info.inner_text())
  assert expected in info.inner_text() and tag in info.inner_text()
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.keyboard.press('Escape')
 root.locator('.simple98 input[type=search]').first.fill('')
 root.locator('.filterBtn98').click()
 for mode in ['old','guides']:
  pat.select_option(mode)
  labels=root.locator('.brief98 .guide107').all_inner_texts()
  assert labels and all(v.startswith('구표')==(mode=='old') for v in labels)
  print(mode,len(labels))
 q('#lang100').click()
 assert pat.input_value()=='guides'
 assert not errors,errors
 b.close()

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
 assert page.evaluate('''()=>{
  const g='chuni',c=archiveProviders[g].catalog().find(r=>r.title==='シル・ヴ・プレジデント'&&r.diff==='ULT');
  return c&&match107(g,c)?.labels.includes('손꼬임 주의')&&!match107(g,{...c,diff:'WE'})&&!match107(g,{...c,notes:c.notes+1})
 }''')
 for g,prefix,tag in [('maimai','','인식난'),('sdvx','s','후살'),('chuni','c','교차'),('taiko','t','장복합')]:
  q('.games48').select_option(g)
  root=q('#'+g+'App')
  print(g,page.evaluate("""g=>{const a=archiveProviders[g],all=a.catalog().filter(c=>match107(g,c));return [all.length,all.slice(0,2).map(x=>x.title)]}""",g))
  root.locator('[data-'+prefix+'view=constants]').first.click()
  root.locator('.filterBtn98').click()
  root.locator('.pattern107').select_option(tag)
  assert root.locator('.brief98 .guide107').first.inner_text()==tag
  root.locator('.filterBtn98').click()
  root.locator('.title98').first.click()
  src=q('.sheet49[open] .sources107')
  print(src.inner_text()[:140])
  assert tag in src.inner_text()
  assert src.locator('a').first.get_attribute('href').startswith('https://')
  page.screenshot(path='/tmp/'+g+'W107.png')
  page.keyboard.press('Escape')
  root.locator('.chips98 button').first.click()
  root.locator('.simple98 input[type=search]').first.fill(tag)
  root.locator('.brief98 .guide107').first.wait_for()
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  root.locator('.simple98 input[type=search]').first.fill('')
  root.locator('.tier103').click()
  root.locator('.filterBtn98').click()
  root.locator('.pattern107').select_option('*')
  print('tier guide',g,root.locator('.board103 .entry103').count())
  assert root.locator('.board103 .entry103 .guide107').count()==root.locator('.board103 .entry103').count()>0
  root.locator('.filterBtn98').click()
  q('#lang100').click()
  assert root.locator('.board103 .entry103 .guide107').first.inner_text()
  q('#lang100').click()
  q('#themeToggle').click()
 assert not errors,errors
 b.close()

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
 def launch(title):
  root.locator('.more48').click()
  root.locator('.drawer105').get_by_text(title,exact=True).click()
 tree=q('dialog.tree121[open]')
 launch('패턴 성장 트리')
 tree.wait_for()
 fields=tree.locator('select')
 path,target,goal=[fields.nth(i) for i in range(3)]
 assert target.input_value()=='16'
 assert tree.locator('.step121').count()==4
 assert tree.locator('.step121[open]').count()==1
 assert tree.evaluate("e=>e.scrollWidth<=e.clientWidth+1")
 print(tree.inner_text()[:350])
 page.screenshot(path='/tmp/t121.png')
 for group in ['hand','keys','knob','beat','fx']:
  path.select_option(group)
  for lv in ['14','15','16','17','18','19','20']:
   target.select_option(lv)
   assert tree.locator('.step121').count()==4
   assert tree.locator('.tasks121>small').count()==0,(group,lv)
   assert tree.evaluate("e=>e.scrollWidth<=e.clientWidth+1")
  print(group,'7 goals')
 path.select_option('hand')
 target.select_option('16')
 tree.locator('.step121[open] .more121').click()
 assert tree.locator('.step121[open] .task121').count()>3
 tree.locator('.step121[open] .task121').first.click()
 q('.sheet49[open]').get_by_text('기록 입력',exact=True).first.click()
 q('#sdvxEditScore').fill('9910000')
 q('#sdvxEditLamp').select_option('COMP')
 q('#sdvxEditSave').click()
 tree.locator('.hero121').get_by_text('1 / 8',exact=True).wait_for()
 print('saved',tree.locator('.hero121').inner_text())
 page.evaluate("""()=>{
  const api=archiveProviders.sdvx;
  for(const c of api.catalog()){
   const info=match107('sdvx',c);
   if(!info||info.old108||!pick118(info,'family118_hand'))continue;
   api.external().records.set(c.key,{lamp:'COMP',score:Math.floor(c.level)===15?9700000:9900000})
  }
 }""")
 goal.select_option('s')
 assert '6 / 8' in tree.locator('.hero121').inner_text()
 assert tree.locator('.step121[open]').get_attribute('data-stage')=='2'
 goal.select_option('clear')
 assert '8 / 8' in tree.locator('.hero121').inner_text()
 assert tree.locator('[data-state=done]').count()==4
 tree.locator('.advance121 button').first.click()
 assert target.input_value()=='17'
 page.keyboard.press('Escape')
 launch('패턴 진단')
 q('.diagHead119 select').select_option('17')
 q('.axis119[data-group=knob] summary').click()
 q('.axis119[data-group=knob] .start121').click()
 assert path.input_value()=='knob' and target.input_value()=='17'
 page.keyboard.press('Escape')
 q('#lang100').click()
 launch('配置別トレーニング')
 assert path.input_value()=='knob' and target.input_value()=='17'
 print(tree.inner_text()[:160])
 assert '達成条件' in tree.inner_text()
 assert '全段階達成' in tree.inner_text()
 tree.locator('.advance121 button').last.click()
 assert goal.input_value()=='s' and '次の目標' in tree.inner_text()
 assert tree.locator('[data-stage="1"]').get_attribute('data-state')=='next'
 assert tree.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
 assert not errors,errors
 b.close()

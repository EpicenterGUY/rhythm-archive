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
 import csv, collections, bisect
 page.set_viewport_size(dict(width=344,height=820))
 q('#lang100').click()
 q('.gameBtn[data-game=home]').evaluate('e=>e.click()')
 q('.hubHero .launch94').click()
 d=q('dialog.play94[open]')
 tabs=d.locator('.tabs94 button')
 def pick(label,v):d.get_by_label(label,exact=True).select_option(v)
 def fit():
  import re
  assert d.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
  text=d.evaluate("e=>[e.innerText,...Array.from(e.querySelectorAll('select option'),o=>o.text),...Array.from(e.querySelectorAll('[aria-label]'),n=>n.ariaLabel)].join(' ')")
  assert not re.search('[가-힣]',text),text
 fit()
 for g,lv in [('sdvx','15'),('maimai','14+'),('chuni','14+'),('taiko','10')]:
  pick('ゲーム',g)
  fit()
  pick('レベル',lv)
  tabs.first.click()
  pick('参加譜面数','4')
  d.get_by_text('大会を始める',exact=True).click()
  first=d.locator('.card94 strong').all_text_contents()
  fit()
  d.locator('.vote94').first.click()
  page.keyboard.press('Escape')
  q('.gameBtn[data-game="'+g+'"]').evaluate('e=>e.click()')
  q('#'+g+'App .more48').click()
  q('#'+g+'App .launch94').click()
  assert '2 / 2' in d.locator('h3').inner_text()
  d.get_by_text('直前の選択を取り消す',exact=True).click()
  assert first==d.locator('.card94 strong').all_text_contents()
  for i in (0,1,0):d.locator('.vote94').nth(i).click()
  d.locator('.raFold summary').click()
  fit()
  assert d.locator('.winner94 strong').inner_text()==first[0]
  d.get_by_text('直前の選択を取り消す',exact=True).click()
  assert d.locator('h3').inner_text()=='決勝'
  d.locator('.vote94').last.click()
  tabs.nth(1).click()
  pick('レベル',lv)
  a=d.locator('.explore94').inner_text()
  d.get_by_text('次の譜面',exact=True).click()
  b=d.locator('.explore94').inner_text()
  d.get_by_text('前の譜面',exact=True).click()
  assert a==d.locator('.explore94').inner_text()
  d.get_by_text('次の譜面',exact=True).click()
  assert b==d.locator('.explore94').inner_text()
  fit()
  tabs.last.click()
  pick('集計項目','0')
  fit()
  values=d.locator('.rank94 b').all_inner_texts()
  nums=[int(x.splitlines()[0].replace(',','')) for x in values]
  assert len(nums)==20 and nums==sorted(nums,reverse=True)
  d.locator('.rank94 button').first.click()
  q('dialog.sheet49[open]').wait_for()
  page.keyboard.press('Escape')
  pick('集計項目','gap')
  pick('並び順','-1')
  assert d.locator('.rank94 b').count()==20
  fit()
  pick('記録条件','star')
  assert '該当する譜面がありません' in d.inner_text()
  print(g,'passed')
  page.keyboard.press('Escape')
  q('#themeToggle').click()
  q('#'+g+'App .more48').click()
  q('#'+g+'App .launch94').click()
 assert not errors,errors
 pick('ゲーム','sdvx')
 pick('参加譜面数','32')
 d.get_by_text('新しい大会を開始',exact=True).click()
 for i in range(31):
  d.locator('.vote94').nth(i%2).click()
 fit()
 assert d.locator('.winner94').count()==1
 assert d.locator('.raFold small').count()==31
 assert not errors,errors
 print('32 bracket passed')
 winner=d.locator('.winner94 strong').inner_text()
 for language,expected in [('ko','현재 대회 · 전체 레벨 · 전체 채보 · 32강'),('ja','現在の大会・全レベル · 全譜面 · 32譜面')]:
  page.keyboard.press('Escape')
  q('#lang100').click()
  q('.gameBtn[data-game=sdvx]').evaluate('e=>e.click()')
  q('#sdvxApp .more48').click()
  q('#sdvxApp .launch94').click()
  assert expected in d.inner_text(),d.inner_text()
  assert winner==d.locator('.winner94 strong').inner_text()
 assert not errors,errors
 print('resume passed')

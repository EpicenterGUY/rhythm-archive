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
 page.evaluate("""()=>{
  const rows=archiveProviders.sdvx.rows().filter(r=>!r.removed&&+r.level===15);
  localStorage.setItem('archive23:sdvx',JSON.stringify(rows.slice(0,11).map((r,i)=>[JSON.stringify(['',r.key]),{runs92:i===0?'00000':'11111'}])))
 }""")
 page.reload()
 page.wait_for_function("window.archiveProviders?.maimai?.catalog().length && window.archiveProviders.chuni.catalog().length && document.querySelector('.taikoSong')")
 for game in ['sdvx','taiko','maimai','chuni']:
  print(game,page.evaluate("""game=>{
   const p=archiveProviders[game],m=p.external().records;
   const by=new Map();
   for (const r of p.rows().filter(x=>!x.removed&&!x.missing)){
    const k=(game==='taiko'?r.diff:'')+r.level;
    if(!by.has(k))by.set(k,[]);
    by.get(k).push(r)
   }
   const bands=[...by.values()].filter(a=>a.length>=20).slice(0,3)
   bands.forEach((group,b)=>group.slice(0,b===2?10:11).forEach((r,i)=>{
    const ok=b===0?i>0:b===1?i===0:true
    m.set(r.key,{achievements:ok?98:65,score:ok?990000:780000,lamp:ok?'COMP':'CRASH',crown:ok?'silver':'played'})
   }))
   return bands.map(b=>b[0].level)
  }""",game))
  q('.gameBtn[data-game="'+game+'"]').evaluate('e=>e.click()')
  q("#"+game+"App [data-"+{"sdvx":"s","maimai":"","chuni":"c","taiko":"t"}[game]+"view=constants]").first.click()
  q('#'+game+'App .quick92 button').last.click()
  dlg=q('dialog.skill92[open]')
  tabs=dlg.locator('.tabs95 button')
  tabs.nth(1).click()
  print(dlg.locator('.counts95').inner_text())
  assert dlg.locator('.pick95').count()==1
  assert dlg.evaluate("e=>e.scrollWidth<=e.clientWidth+1")
  dlg.locator('.counts95 button').last.click()
  assert dlg.locator('.pick95').count()==1
  dlg.locator('.pick95 button').first.click()
  assert dlg.locator('.hero92').is_visible()
  tabs.last.click()
  assert dlg.locator('.band95').count()>=3
  assert '100.0%' in dlg.locator('.report95').inner_text()
  assert dlg.evaluate("e=>e.scrollWidth<=e.clientWidth+1")
  dlg.get_by_label('분석 목표',exact=True).select_option('high')
  assert '판단 보류' in dlg.locator('.report95').inner_text()
  dlg.get_by_label('분석 목표',exact=True).select_option('runs')
  if game=='sdvx':
   assert '90.9%' in dlg.locator('.report95').inner_text()
   tabs.nth(1).click()
   dlg.locator('.counts95 button').first.click()
   assert '-100.0%p' in dlg.locator('.pick95').inner_text()
  else:assert '판단 보류' in dlg.locator('.report95').inner_text()
  page.keyboard.press('Escape')
  q('#themeToggle').click()
 assert not errors,errors
 print('profile passed')

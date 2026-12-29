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
 for g,prefix in [('maimai',''),('sdvx','s'),('chuni','c'),('taiko','t')]:
  res=page.evaluate("""g=>{
   const rows=archiveProviders[g].rows(g==='taiko'?'clear':undefined).filter(r=>!r.removed&&!r.missing&&parseInt(r.level)>=(g==='taiko'?6:10));
   profiles110(g,rows);
   const count={};
   for(const r of rows){
    count[r.cover110]=(count[r.cover110]||0)+1;
    if(r.metrics110.some(m=>!Number.isFinite(m.mid)||m.rank>m.n||m.rank<1||m.p<0||m.p>100))throw Error('invalid');
   }
   for(const r of rows.filter((_,i)=>i%101===0)){
    for(const m of r.metrics110){
     const vals=rows.filter(x=>r.level===x.level&&(g!=='taiko'||x.diff===r.diff)&&x.metrics110.some(y=>y.i===m.i)).map(x=>x.dna91[m.i]).sort((a,b)=>a-b);
     if(vals.length!==m.n||vals.filter(v=>v>r.dna91[m.i]).length+1!==m.rank||(vals[(m.n-1)>>1]+vals[m.n>>1])/2!==m.mid)throw Error(r.title)
    }
   }
   return count
  }""",g)
  print(g,res)
  q('.games48').select_option(g)
  root=q('#'+g+'App')
  root.locator('[data-'+prefix+'view=constants]').first.click()
  root.locator('.filterBtn98').click()
  root.locator('.pattern107').select_option('mid110')
  root.locator('.filterBtn98').click()
  root.locator('.title98').first.click()
  panel=q('.sheet49[open] .analysis110')
  panel.locator('summary').first.click()
  if panel.locator('summary').count()>1:
   panel.locator('summary').last.click()
   panel.locator('input').first.wait_for()
  print(panel.inner_text()[:220])
  assert panel.evaluate("e=>e.scrollWidth<=e.clientWidth+1")
  page.keyboard.press('Escape')
 assert not errors,errors
 b.close()

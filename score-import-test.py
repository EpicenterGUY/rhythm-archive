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
  elif url.endswith('score-tools.js'):path='score-tools.js'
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
 import csv,io,json
 keys={}
 for g in ['sdvx','chuni','taiko','maimai']:
  print(g,flush=True)
  q('[data-game='+g+']').first.evaluate('e=>e.click()')
  root=q('#'+g+'App')
  root.locator(':scope > .vhead').get_by_text('기록 관리',exact=True).click()
  root.get_by_text('외부 기록 가져오기',exact=True).click()
  dialog=root.locator('.extScores')
  assert dialog.is_visible()
  a=page.evaluate("""g=>{const p=archiveProviders[g];const c=p.rows().find(r=>!r.removed&&!r.missing&&r.title&&r.title.length>1&&!r.title.startsWith('#'));return {...c,store:p.external().key}}""",g)
  keys[g]=a
  title,diff=a['title'],a['diff']
  guide=dialog.locator('.raGuide')
  href=guide.locator('a').first.get_attribute('href')
  assert href.startswith('javascript:')
  page.evaluate("u=>{new Function(decodeURIComponent(u.slice(11)))}",href)
  if g=='sdvx':
   import html
   def markup(song,score,mark='comp',col='nov'):
    return f"""<select id="search_page"><option value="1">1</option><option value="2">2</option></select>
    <div id="pc-list"><table><tbody><tr class="data_col">
    <td class="music"><div class="title"><a>{html.escape(song)}</a></div><div class="artist">Test</div></td>
    <td class="{col}"><img src="/images/rival_mark_{mark}.png">{score}</td>
    <td class="exh"><img src="/images/rival_mark_no.png"></td></tr></tbody></table></div>"""
   sample=markup(title,'9,800,000','comp_ex',diff.lower())
   dialog.locator('input[type=file]').set_input_files({'name':'score.html','mimeType':'text/html','buffer':sample.encode()})
   dialog.locator('.extResult').get_by_text('신규 1',exact=False).wait_for()
   assert '9800000 EXC' in dialog.locator('.extList').inner_text()
   # Local fixtures only. Never requests the live login or account pages.
   mock=b.new_page(service_workers='block')
   requests=[]
   def fixture(r):
    u=r.request.url
    requests.append(u)
    assert u.startswith('https://p.eagate.573.jp/')
    if r.request.resource_type=='image':r.abort()
    else:r.fulfill(content_type='text/html',body=markup("test special",'9987654','uc','inf') if 'page=2' in u else sample)
   mock.route('**/*',fixture)
   mock.goto('https://p.eagate.573.jp/game/sdvx/vii/playdata/musicdata/index.html')
   mock.evaluate('u=>{location.href=u}',href)
   mock.get_by_text('전체 읽기',exact=True).click(timeout=5000)
   box=mock.locator('#ra-sdvx-export textarea')
   rows=json.loads(box.input_value(timeout=6500))['records']
   assert len(rows)==2 and rows[1]['diff']=='SPECIAL' and rows[1]['lamp']=='UC' and rows[0]['score']==9800000
   mock.close()
   print('SDVX mock page collection and HTML passed')
  entry=dialog.locator('textarea[aria-label="외부 기록 붙여넣기"]')
  files=dialog.locator('input[type=file]')
  def payload(name,obj):
   return dict(name=name,mimeType='application/json',buffer=json.dumps(obj).encode())
  record=dict(title=title,diff=diff,score=96 if g=='maimai' else 888888)
  if g=='maimai':record.update(type=a['type'])
  f1=payload('one.json',[record])
  f2=payload('two.json',[{**record,'score':record['score']+1},{**record,'title':'Unmatched fixture'}])
  files.set_input_files([f1,payload('wrong.json',dict(game='wrong',records=[record]))])
  dialog.locator('.extResult').get_by_text('파일 읽기 실패',exact=False).wait_for()
  assert dialog.locator(':scope > button').is_disabled()
  files.set_input_files([f1,f2])
  dialog.locator('.extResult').get_by_text('파일 2개',exact=False).wait_for()
  assert '중복 1' in dialog.locator('.extResult').inner_text()
  assert 'two.json 2행' in dialog.locator('.extList').inner_text()
  assert str(record['score']+1) in dialog.locator('.extList').inner_text()
  with page.expect_download() as dl:dialog.get_by_text('제외 기록 JSON 저장').click()
  retry=json.loads(dl.value.path().read_text())
  assert retry['game']==g and len(retry['records'])==1 and retry['records'][0]['title']=='Unmatched fixture'
  dialog.get_by_text('파일 선택 해제').click()
  assert not entry.input_value() and dialog.locator(':scope > button').is_disabled()
  print(g,'batch and retry passed')
  entry.fill(json.dumps([dict(title='unmatched test title',difficulty=diff,score=97 if g=='maimai' else 888888)]))
  dialog.get_by_text('미리보기',exact=True).click()
  dialog.locator('.extList > button').first.click()
  dialog.locator('.raManual input').fill(title)
  dialog.locator('.raMatches button').first.click()
  assert '신규 1' in dialog.locator('.extResult').inner_text()
  assert page.evaluate("g=>archiveProviders[g].external().records.size",g)==0
  dialog.locator('.extList > button').first.click()
  dialog.locator('.raManual > button').first.click()
  assert '제외 1' in dialog.locator('.extResult').inner_text()
  assert dialog.locator(':scope > button').is_disabled()

  out=io.StringIO()
  w=csv.writer(out)
  if g=='sdvx':
   w.writerow(['楽曲名','難易度','楽曲レベル','クリアランク','スコアグレード','ハイスコア'])
   w.writerow([title,diff,a['level'],'TRACK COMPLETE','S','9,900,000'])
   w.writerow([title,diff,a['level'],'UC','AAA','9,800,000'])
   w.writerow([title,diff,a['level'],'PUC','S','9,500,000'])
   w.writerow(['없는곡',diff,15,'UC','S','9900000'])
   text=out.getvalue()
  elif g=='maimai':
   text=json.dumps({'data':{'standard':[dict(song_name=title,level_index=0,type='standard',achievements=99.1234,fc='fc')],'dx':[]}}) if diff=='BASIC' and a['type']=='STD' else json.dumps([dict(title=title,difficulty=diff,type=a['type'],achievements=99.1234,fc='fc')])
  elif g=='chuni':
   text=title+'\t'+diff+'\t1000345\tAJ'
  else:
   w.writerow(['곡명','코스','점수','왕관'])
   w.writerow([title,diff,'941,223','gold'])
   text=out.getvalue()
  dialog.locator('input[type=file]').set_input_files({'name':'test.csv','mimeType':'text/csv','buffer':text.encode()})
  save=dialog.locator(':scope > button')
  page.wait_for_timeout(500)
  print(dialog.locator('.extResult').inner_text(),dialog.locator('.extList').inner_text()[:180],flush=True)
  assert save.is_enabled()
  assert page.evaluate("g=>archiveProviders[g].external().records.size",g)==0
  if g=='sdvx':
   assert '제외 2' in dialog.locator('.extResult').inner_text()
   assert page.evaluate('document.body.scrollWidth')<=380
  save.click()
  assert '저장 완료' in dialog.locator('.extResult').inner_text()
  entry.fill(text)
  dialog.get_by_text('미리보기',exact=True).click()
  assert save.is_disabled()
  assert '유지 1' in dialog.locator('.extResult').inner_text()
  if g=='sdvx':
   entry.fill(json.dumps([dict(title=title,diff=diff,score=9950000,lamp='COMP')]))
   dialog.get_by_text('미리보기',exact=True).click()
   assert '갱신 1' in dialog.locator('.extResult').inner_text()
   assert '9950000 UC' in dialog.locator('.extList').inner_text()
   entry.fill('bad')
   assert save.is_disabled()
  if g=='chuni':
   entry.fill(json.dumps({'data':{'bests':[dict(song_name=title,level_index=['BAS','ADV','EXP','MAS','ULT'].index(diff),score=1000345,clear='normal',full_combo='alljusticecritical')],'selections':[],'new_bests':[]}}))
   dialog.get_by_text('미리보기',exact=True).click()
   assert '유지 1' in dialog.locator('.extResult').inner_text()
   dialog.locator('select[aria-label="저장할 판본"]').select_option('jp')
   assert save.is_disabled()
   dialog.get_by_text('미리보기',exact=True).click()
   assert '보관 전용 1' in dialog.locator('.extResult').inner_text()
   save.click()
   assert page.evaluate("JSON.parse(localStorage.getItem('archive23:chuni'))[0][1].score")==1000345
  dialog.get_by_text('닫기',exact=True).click()
 page.reload()
 page.wait_for_function("archiveProviders?.maimai?.catalog().length && archiveProviders.chuni.catalog().length && document.querySelector('.taikoSong')")
 for game,c in keys.items():
  r=page.evaluate("x=>archiveProviders[x[0]].external().records.get(x[1])",[game,c['key']])
  print(game,r)
  assert r and r.get('score',r.get('achievements'))=={'sdvx':9900000,'maimai':99.1234,'taiko':941223,'chuni':1000345}[game]
  if game=='sdvx':assert r['lamp']=='UC'
 assert not errors,errors

from playwright.sync_api import sync_playwright
import json,os
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM'))
 page=b.new_page(viewport={'width':380,'height':840})
 page.set_default_timeout(8000)
 errors=[]
 page.on("pageerror",lambda e: (errors.append(e),print('ERROR',e)))
 page.on('dialog',lambda d:d.accept())
 def route(r):
  if r.request.url.endswith('/index.html'):r.fulfill(path='index.html',content_type='text/html')
  elif r.request.url.endswith('/sdvx-data.js'):r.fulfill(path='sdvx-data.js',content_type='text/javascript')
  elif 'fairyjoke' in r.request.url and os.getenv('SDVX_FIXTURE'):r.fulfill(path=os.environ['SDVX_FIXTURE'],content_type='application/json')
  else:r.abort()
 page.route('**/*',route)
 page.goto('http://localhost/index.html')
 page.locator('[data-game=sdvx]').first.evaluate('el=>el.click()')
 page.wait_for_timeout(400)
 q=page.locator

 def reset(v='all'):
  q('[data-preset=all]').click()
  if v=='fifteen':q('#vLevel').select_option('15')
  elif v!='all':
   q('#sxMore > summary').click()
   q('#advanced > summary').click()
   q('#sxScope').select_option(v)
   q('#vDone').click()
 def count():
  return int(q('#sdvxStatTotal').text_content())
 def search(t):
  q('#sdvxSearch').fill(t)
 assert count()==8741
 levels=[]
 for lv in range(1,21):
  q('#vLevel').select_option(str(lv));levels.append(count())
  assert all(int(float(x.splitlines()[0]))==lv for x in q('.vbadge').all_inner_texts())
 assert sum(levels)==8741 and min(levels)>0,levels
 print('levels',levels)
 q('#vLevel').select_option('')
 q('#sxMore summary').first.click()
 q('#sxGenre').fill('EPIC ORCHESTRA');assert count()>0
 q('#sxGenre').fill('');q('#sxTags').fill('칩 상위');assert count()>0
 q('#vDone').click()
 reset('fifteen')
 assert count()==568,count()
 assert not q('#sdvxViewTable #sxMode,#sdvxViewTable #sxBoard,#advanced [data-preset]').count()
 for t in ['큐리오시티','きゅりおしてぃ','curiosity','キュリオシティ','niwashi 큐리오시티']:
  search(t)
  assert count()==1,(t,count())
 reset()
 assert count()==8741,count()
 reset('deleted')
 assert count()==182,count()
 q('.sdvxSong .recordLink').first.click()
 q('#sdvxEditScore').fill('9950000');q('#sdvxEditSave').click()
 assert q('#sdvxStatVf').text_content() in ['—','0.000']
 reset()
 q('#sxMore').evaluate('el=>el.open=true')
 q('#advanced').evaluate('el=>el.open=true')
 for t,n in [('match',8600),('change',36),('conflict',16),('wiki',839)]:
  q('#sxCheck').select_option(t);assert count()==n,(t,count())
 q('#sxCheck').select_option('')
 q('#sdvxMinLv').fill('15');q('#sdvxMaxLv').fill('17');q('#sxCat').select_option('보카로')
 assert count()==47,count()
 q('[data-sview=bridge]').click()
 q('#bMore > summary').click()
 for t,n in [('s',2459),('p',2649)]:
  q('#sxMode').select_option(t);q('#sxKind').select_option('known')
  assert f'/ {n}개' in q('#bInfo').inner_text(),q('#bInfo').inner_text()
  q('[data-tier=progress]').click()
  assert sum(int(x) for x in q('#sxRows td:nth-child(2)').all_text_contents())==n
  q('[data-tier=about]').click()
  assert q('#tierAbout').is_visible() and not q('#tierWork').is_visible()
  q('[data-tier=list]').click()
 q('[data-bridge=all]').click()
 q('#bMore > summary').click()
 q('[data-sview=table]').click()
 assert count()==47 and not q('#sxMore').evaluate('e=>e.open')
 reset()
 search('Prayer')
 rows=q('.sdvxSong').filter(has_text='Prayer').filter(has_text='EXH')
 assert rows.count()==2,rows.count()
 for i in range(2):
  rows.nth(i).locator('.recordLink').click()
  q('#editExtra > summary').click()
  q('#sxAlias').fill('기도'+str(i));q('#sdvxEditScore').fill(str(9100000+i*100000))
  q('#sdvxEditSave').click()
 page.reload()
 page.locator('[data-game=sdvx]').first.evaluate('el=>el.click()')
 reset()
 for i in range(2):
  search('기도'+str(i));assert count()==1
  assert format(9100000+i*100000,',') in q('.sdvxSong').first.inner_text()
 print('separate records ok')
 page.evaluate('''()=>{localStorage.setItem('rhythm-hub:sdvx:records:v1',JSON.stringify([{title:'Prayer',diff:'EXH',score:9400000,level:15,lamp:'COMP'}]));localStorage.setItem('rhythm-hub:sdvx:notes:v1',JSON.stringify([{key:'prayer|EXH',memo:'legacy'}]))}''')
 page.reload();page.locator('[data-game=sdvx]').first.evaluate('el=>el.click()')
 reset('orphan')
 assert count()==1,count()
 q('.sdvxSong .recordLink').first.click();q('#sxAssign').select_option(index=1);q('#sdvxEditSave').click()
 reset()
 search('Prayer')
 assert 'legacy' in q('#sdvxContent').inner_text()
 assert not errors,errors
 print('V2 PASS')

 reset('fifteen')
 search('큐리오시티')
 q('.sdvxSong .recordLink').first.click()
 q('#editExtra > summary').click()
 q('#sxRadarPanel summary').click()
 for i,v in enumerate([55,21,94,2,3,10]):q('#sxRadar input').nth(i).fill(str(v))
 q('#sdvxEditSave').click()
 q('#sxMore').evaluate('el=>el.open=true')
 q('#manage').click()
 with page.expect_download() as event:q('#sdvxExport').click()
 path=event.value.path()
 q('#sdvxClear').click()
 q('#sdvxBackupFile').set_input_files(path)
 page.wait_for_timeout(300)
 q('#manager form button').click()
 q('.sdvxSong .recordLink').first.click()
 q('[data-edit-view=stats]').click()
 assert '직접 입력' in q('#sdvxEditFeatures').inner_text()
 assert q('#sxRadar input').nth(2).input_value()=='94'
 q('#sdvxEditCancel').click()
 reset()
 assert 'legacy' in page.evaluate("localStorage.getItem('rhythm-hub:sdvx:notes:v1')")
 for w in [360,690,1200]:
  page.set_viewport_size({'width':w,'height':840})
  assert page.evaluate('document.body.scrollWidth')<=w
 assert not errors,errors
 print('Radar and backup PASS')
 q('[data-sview=bridge]').click()
 def bcount(n):
  assert f'/ {n}개' in q('#bInfo').inner_text(),q('#bInfo').inner_text()
 bcount(8741)
 q('#bLv').select_option('7')
 heads=q('#bGroups summary').all_text_contents()
 assert len(heads)==49 and len(set(heads))==49
 h=q('#bGroups summary[data-constant="7.49"]')
 assert h.count()==1 and '/ 4' in h.inner_text()
 assert not q('#bGroups .bRow').count()
 h.click()
 cells=q('#bGroups details[open] .bRow .bLabel:first-child')
 cells.first.wait_for()
 assert cells.count()==4
 assert all(x in y for x,y in zip(['7.497','7.495','7.492','7.491'],cells.all_inner_texts())),cells.all_inner_texts()
 assert page.evaluate('document.body.scrollWidth')<=page.viewport_size['width']
 h.click()
 assert not cells.count()
 print('V20 folded rows PASS')
 for lv in range(1,21):
  q('#bLv').select_option(str(lv));bcount(levels[lv-1])
 q('#sxMode').select_option('clear')
 q('#bLv').select_option('pair');bcount(1335)
 q('#bMore summary').click()
 assert '추정 223개' in q('#bInfo').inner_text()
 q('[data-bridge=step]').click()
 bcount(241)
 q('[data-bridge=new]').click()
 bcount(619)
 q('#bLv').select_option('15')
 bcount(385)
 q('#bSource').select_option('restored')
 bcount(11)
 q('[data-bridge=all]').click();q('#bLv').select_option('pair')
 q('#bSource').select_option('guess')
 bcount(223)
 print(q('#bGroups summary').all_text_contents())
 q('[data-bridge=all]').click();q('#bLv').select_option('pair')
 q('#bCategory').select_option('보카로');bcount(25)
 q('#bCategory').select_option('')
 q('#bQ').fill('큐리오시티');bcount(1)
 q('.bRow .recordLink').first.click()
 q('#editExtra > summary').click()
 q('#sxMyGenre').fill('Artcore')
 q('#sxPersonal').fill('16.2')
 q('#sdvxEditSave').click()
 q('[data-bridge=personal]').click();bcount(1)
 assert '16.2' in q('#bGroups').inner_text()
 q('[data-bridge=all]').click();q('#bLv').select_option('pair')
 q('#bGenre').fill('아트코어');bcount(2)
 q('#bQ').fill('큐리오시티');bcount(1);q('#bQ').fill('')
 q('#bGenre').fill('')
 for v in ('uc','ex','puc','s','clear'):
  q('#bGoal').select_option(v)
  bcount(1335)
 for v in ('chip','laser','hold','total','my','grade'):
  q('#bSort').select_option(v);bcount(1335)
 with page.expect_download() as image:q('#bImage').click()
 assert image.value.path().read_bytes()[:4]==b'\x89PNG'
 for w in [344,360,690,1200]:
  page.set_viewport_size({'width':w,'height':840})
  assert page.evaluate('document.body.scrollWidth')<=w,w
 page.reload()
 q('[data-game=sdvx]').first.evaluate('el=>el.click()')
 q('[data-sview=bridge]').click()
 q('#bMore summary').click()
 q('[data-bridge=personal]').click();bcount(1)
 assert '16.2' in q('#bGroups').inner_text()
 assert not errors,errors
 print('V4 PASS')
 q('[data-sview=table]').click()
 reset('fifteen')
 search('큐리오시티')
 q('.sdvxSong .recordLink').first.click()
 q('[data-edit-view=near]').click()
 assert q('.nearRow').count()==5
 assert '1,724' in q('#nearBase').inner_text()
 assert len(set(q('.nearRow').evaluate_all('rows=>rows.map(x=>x.dataset.near)')))==5
 q('#nearLevel').select_option('prep')
 assert q('.nearRow').count()==3,q('#nearList').inner_text()
 print('선행곡',q('.nearRow .songTube').all_text_contents())
 for row in q('.nearRow').all():
  text=row.inner_text()
  assert '잠정' not in text and 14.68<=float(text.split('실질 ')[1].strip('≈').split(' ')[0])<=16.08,text
 for lv in [-1,1,0]:
  q('#nearLevel').select_option(str(lv))
  assert q('.nearRow em').count()>0
  assert all(int(float(x.split()[-1]))==15+lv for x in q('.nearRow em').all_text_contents())
 for w in [344,390,800]:
  page.set_viewport_size({'width':w,'height':820})
  assert q('#sdvxEditDialog').evaluate('el=>el.scrollWidth<=el.clientWidth')
 q('#nearFresh').check()
 q('.nearRow .recordLink').first.click()
 other=q('#sdvxEditTitle').inner_text()
 q('#nearBack').click()
 assert q('#nearFresh').is_checked()
 q('.nearRow .recordLink').first.click()
 q('#sxPersonal').fill('15.8')
 q('#sdvxEditScore').fill('9550000')
 q('#sdvxEditSave').click()
 q('.sdvxSong .recordLink').first.click();q('[data-edit-view=near]').click()
 assert '(-0.400)' in q('.nearRow').first.inner_text(),q('.nearRow').first.inner_text()
 q('#nearFresh').check()
 assert other not in q('#nearList').inner_text()
 q('#sdvxEditCancel').click()
 reset()
 for lv,opts in [(1,['0','1']),(20,['0','-1'])]:
  q('#vLevel').select_option(str(lv))
  q('.sdvxSong .recordLink').first.click()
  q('[data-edit-view=near]').click()
  if q('#nearOptions').is_visible():
   assert q('#nearLevel option').evaluate_all('els=>els.map(x=>x.value)')==opts+['prep']
  q('#sdvxEditCancel').click()
 assert not errors,errors
 print('V5 PASS')
 reset()
 q('#sxMore > summary').click();q('#advanced > summary').click()
 total=0
 for diff in ['NOV','ADV','EXH','MXM+']:
  q('#sdvxDiff').select_option(diff)
  total+=count()
  if diff!='MXM+':assert all(x==diff for x in q('.vbadge small').all_text_contents())
 assert total==8741
 assert not errors
 print('V6 PASS')
 reset()
 q('#sxMore > summary').click();q('#advanced > summary').click()
 q('#sdvxMinLv').fill('15');q('#sdvxMaxLv').fill('17');q('#sxCat').select_option('보카로')
 q('[data-sview=practice]').click()
 assert q('#sxLevel option').all_text_contents()==['필터 전체','Lv.15','Lv.16','Lv.17']
 q('#sxLevel').select_option('17')
 for goal in ['fresh','clear','s','ex','uc','puc','mix']:
  q('#planGoal').select_option(goal)
  assert all(x.startswith('Lv.17') for x in q('.sxPick strong').all_text_contents())
  assert 0<q('.sxPick').count()<=10
 first=q('.sxPick').first.get_attribute('data-open')
 q('.courseRow input').first.check()
 assert q('#planCount').inner_text().startswith('1 /')
 page.reload();q('[data-game=sdvx]').first.evaluate('e=>e.click()')
 q('[data-sview=practice]').click()
 q('#planResume').click()
 assert q('.courseRow input').first.is_checked()
 assert q('.sxPick').first.get_attribute('data-open')==first
 q('#planAgain').click()
 assert not q('.courseRow input:checked').count()
 q('#planScope').click();assert count()==47
 assert not errors,errors
 print('V7 PASS')
 q('[data-sview=practice]').click();q('#planGoal').select_option('s')
 q('.courseRow .recordLink').first.click()
 q('#sdvxEditScore').fill('9900000');q('#sdvxEditLamp').select_option('COMP');q('#sdvxEditSave').click()
 assert '목표 달성' in q('.sxPick').first.inner_text()
 q('#planAgain').click()
 assert '목표 달성' not in q('#sxPlan').inner_text()
 assert not errors,errors
 print('V7 goal PASS')
 q('#planGoal').select_option('ucNear')
 assert '9,900,000점 · COMP' in q('#sxPlan').inner_text()
 assert all('미플레이' not in x and 'UC' not in x for x in q('.sxPick strong').all_text_contents())
 print('V15 UC PASS')
 import csv
 from urllib.parse import urlparse,parse_qs
 q('[data-sview=table]').click();reset()
 q('#vLevel').select_option('1')
 for sel in ['.songTube','.traitTube']:
  a=q('.sdvxSong '+sel).first
  url=urlparse(a.get_attribute('href'))
  assert url.hostname=='www.youtube.com' and a.get_attribute('target')=='_blank'
  assert 'Heartache' in parse_qs(url.query)['search_query'][0]
  with page.expect_popup() as tab:a.click()
  tab.value.close()
  assert not q('#sdvxEditDialog').is_visible()
 q('[data-sview=practice]').click()
 q('#planGoal').select_option('ladder')
 values=[float(t.split('기록')[0].strip().splitlines()[0].strip('≈')) for t in q('.planRef').evaluate_all('arr=>arr.map(e=>e.firstChild.textContent)')]
 assert values==sorted(values) and min(values)>=1 and max(values)<2
 q('[data-sview=bridge]').click()
 q('[data-bridge=all]').click()
 q('[data-tier=final]').click()
 for w in (344,380,780,1200):
  page.set_viewport_size({'width':w,'height':810})
  assert page.evaluate('document.body.scrollWidth')<=w,w
 with page.expect_download() as dl:q('#finalCSV').click()
 with dl.value.path().open(encoding='utf-8-sig',newline='') as f:data=list(csv.reader(f))
 assert len(data)==8742
 evaluated=[r for r in data[1:] if r[4]]
 lv15={r[0]:r for r in data[1:] if r[10]=='15'}
 assert sum(bool(r[4]) for r in data[1:] if r[10]=='15')==568
 assert sum('첫 클리어표 Lv.15' in r[6] for r in data[1:])==11
 assert lv15['Mind Mapping (hard liquid remix)'][-9]=='15.125'
 assert lv15['KISKIL-LILLA'][-9]=='16.100'
 assert lv15['L (SDVX ver.)'][5]=='잠정'
 inferred=[r for r in evaluated if '시리즈 제외 검증' in r[6]]
 assert len(inferred)==64
 assert all(r[-4]=='모델 추정' and r[11]=='낮음' and int(r[10])<=14 and r[-9].endswith(('.350','.650')) for r in inferred)
 assert sum(r[-4]=='잠정' for r in evaluated)==1248
 assert sum('곡 단위 5분할' in r[6] and r[-4]=='모델 추정' and r[11]=='낮음' for r in evaluated)==281
 assert sum('구작 평가를 중앙 쪽' in r[6] and '구작 참고' in r[6] for r in evaluated)==10
 assert sum(bool(r[-3]) for r in evaluated)==102
 assert sum(r[-4]=='잠정' and r[10]=='15' for r in evaluated)==365
 assert lv15['緋色月下、狂咲ノ絶 (nayuta 2017 ver)'][-9]=='15.800'
 assert '胡椒' in lv15['キュリオシティ'][-3]
 q('#bMore').evaluate('el=>el.open=true')
 assert lv15['New Leaf'][-9]=='15.800' and lv15['The Formula'][-9]=='15.200'
 compared=[r for r in evaluated if r[-1]]
 assert len(compared)==244
 higher=[r for r in evaluated if float(r[4])>=int(r[10])+1]
 lower=[r for r in evaluated if float(r[4])<int(r[10])]
 assert len(higher)==106 and len(lower)==138
 assert all(r[-1] and r[5]!='잠정' for r in higher+lower)
 assert all((float(r[-1].split('Lv.')[1].split('~')[0].split()[0])<int(r[10]))==(float(r[4])<int(r[10])) for r in compared)
 assert lv15['BREAKNECK NY☆N! NY★N!'][-9]=='14.700'
 assert lv15['HP:1'][-9]=='14.900'
 q('#sxKind').select_option('lower')
 assert '138채보' in q('#bInfo').inner_text()
 for w in [344,380,780,1200]:
  page.set_viewport_size({'width':w,'height':810})
  q('#bLv').select_option('15')
  assert '3채보' in q('#bInfo').inner_text()
  assert '공략 Lv.14 하위' in q('#finalBody').inner_text()
  assert page.evaluate('document.body.scrollWidth')<=w,w
 q('#bLv').select_option('16')
 assert '15.90' in q('#finalBody').inner_text()
 q('#bLv').select_option('')
 q('#sxKind').select_option('higher')
 assert '106채보' in q('#bInfo').inner_text()
 for lv,title,label in [(14,'Cross Fire','15 중위'),(16,'VICTIM','17 하위'),(17,'Masterstroke','18.1~18.2'),(19,'Nebula Dysorder','20.0')]:
  q('#bLv').select_option(str(lv))
  q('#bQ').fill(title)
  assert '공략 Lv.'+label in q('#finalBody').inner_text(),q('#finalBody').inner_text()
  assert page.evaluate('document.body.scrollWidth')<=page.viewport_size['width']
 q('#bQ').fill('')
 q('#bLv').select_option('')
 q('#sxKind').select_option('')
 for source,n in [('agree',1237),('gap',198),('history35',184),('single',1673),('tree',670),('aligned',1176),('opposed',132),('external',102),('missing',1248),('documented',3105),('model36',64),('model',4388),('',8741)]:
  q('#bSource').select_option(source)
  assert f'{n:,}채보' in q('#bInfo').inner_text(),q('#bInfo').inner_text()
 for key,n in [('archive',27),('unstable',43),('rawGap',164),('guideGap',17)]:
  q('#bSource').select_option(key)
  assert f'{n}채보' in q('#bInfo').inner_text(),q('#bInfo').inner_text()
  print(key,q('#bInfo').inner_text())
  q('.rankGrid .recordLink').first.click()
  q('[data-edit-view=stats]').click()
  if key=='archive':
   assert q('.archive21').get_attribute('href').startswith('https://bemaniwiki.com/')
   assert '구버전 의견' in q('.refNote').inner_text()
  else:
   assert {'unstable':'판정 변경','rawGap':'첫 클리어 환산이','guideGap':'공략 의견 포함'}[key] in q('.refNote').inner_text()
  q('#sdvxEditCancel').click()
 q('#bSource').select_option('')
 print('V21 audit PASS')
 tree=[r for r in evaluated if '결정 트리' in r[6]]
 assert len(tree)==670 and all(r[11]=='낮음' and r[-4]=='모델 추정' and int(r[10])<=14 and r[-9][-4:] in ['.400','.600'] for r in tree)
 q('#bLv').select_option('15')
 q('#bQ').fill('Spatiotemporal')
 assert q('.rankGrid .recordLink').count()==1
 q('.rankGrid .recordLink').first.click()
 q('[data-edit-view=stats]').click()
 assert '43~330' in q('.guide17').inner_text() and '15.800' in q('.refNote').inner_text()
 q('#sdvxEditCancel').click()
 q('#bQ').fill('')
 q('#bLv').select_option('')
 print('V17 PASS')
 q('#coverage18 summary').click()
 assert q('#coverageBody tr').count()==20
 for width in [344,380,780]:
  page.set_viewport_size({'width':width,'height':810})
  assert page.evaluate('document.body.scrollWidth')<=width
 for kind,n in [('sEasy',238),('sHard',278),('pEasy',341),('pHard',338)]:
  q('#sxKind').select_option(kind)
  print(kind,q('#bInfo').inner_text(),q('#coverageBody tr').all_inner_texts())
  assert q('#coverageBody tr').count()==5 and f'{n}채보' in q('#bInfo').inner_text()
  assert ('쉬운' if kind.endswith('Easy') else '어려운') in q('.rankGrid').first.inner_text()
  q('.rankGrid .recordLink').first.click()
  q('[data-edit-view=stats]').click()
  q('.goalCompare summary').click()
  assert '목표 상위' in q('.goalCompare').inner_text()
  q('#sdvxEditCancel').click()
 q('#sxKind').select_option('')
 q('#coverage18 summary').click()
 assert not errors,errors
 print('V18 PASS')

 assert sum('두 모델' in r[6] for r in evaluated)==384
 assert sum('ID순' in r[14] for r in evaluated)==87
 assert all(r[-4]=='모델 추정' and int(r[10])<=14 for r in evaluated if '두 모델' in r[6])
 assert all(('자료 일치' in r[6])==(r[11]=='보통') for r in evaluated)
 assert sum(r[10]=='15' and r[11]=='보통' for r in evaluated)==10
 assert all(r[11]!='보통' for r in evaluated if r[-4]!='자료 기반')
 assert any('환산 폭 0.30 · 자료 일치' in r[6] for r in evaluated)
 assert any(r[0]=='take a step forward' and '자료 차이' in r[6] and r[11]=='낮음' for r in evaluated)
 print('V15 evidence PASS')
 assert len(evaluated)==8741,len(evaluated)
 assert all(r[5]!='물량 추정' and int(r[10])==int(float(r[3])) for r in data[1:])
 for column in [13,15,16]:
  ranks=[int(r[column]) for r in data[1:] if r[column]]
  assert sorted(ranks)==list(range(1,len(ranks)+1)),column
  print(data[0][column],len(ranks))
 assert all(not r[12] and not r[13] for r in data[1:] if not r[4])
 ordered=sorted(evaluated,key=lambda r:int(r[13]))
 assert all(float(a[4])>=float(b[4]) for a,b in zip(ordered,ordered[1:]))
 assert all(abs(float(r[4])-float(r[-9]))<.04901 and int(float(r[4]))==int(float(r[-9])) for r in evaluated)
 assert all((a[-9]==b[-9] or float(a[4])>float(b[4])) for a,b in zip(ordered,ordered[1:]))
 assert len(set(r[4] for r in evaluated))==5558
 assert len(set(r[4] for r in evaluated if r[-9]=='13.250'))==75
 from collections import Counter
 crowded=Counter(r[4] for r in evaluated if r[-9]=='17.500')
 assert sum(crowded.values())==91 and max(crowded.values())<=5,crowded
 q('#bQ').fill('=13.250')
 assert '232채보' in q('#bInfo').inner_text()
 assert '13.299' in q('.rankGrid').first.inner_text()
 q('.rankGrid .recordLink').first.click()
 q('[data-edit-view=stats]').click()
 q('.fine20 summary').click()
 assert '그룹 1위 / 232' in q('.fine20').inner_text()
 assert q('.fine20 .songTube').count()==1
 assert q('#sdvxEditDialog').evaluate('el=>el.scrollWidth<=el.clientWidth')
 q('#sdvxEditCancel').click()
 q('#bQ').fill('')
 print('V20 PASS')
 for lv in range(1,21):
  rows=[r for r in data[1:] if int(r[10])==lv]
  local=[int(r[12]) for r in rows if r[4]]
  assert local==list(range(1,len(local)+1))
  assert len(rows)==levels[lv-1] and not any(r[4] for r in rows[len(local):])
  print(lv,len(local),len(rows))
  q('#bLv').select_option(str(lv))
  assert str(levels[lv-1])+'채보' in q('#bInfo').inner_text()
  assert len(local)==len(rows)
 q('#bLv').select_option('');q('#bQ').fill('')
 q('#bMore').evaluate('el=>el.open=true')
 for kind,n in [('deltaUp',280),('deltaDown',83)]:
  q('#sxKind').select_option(kind)
  assert f'{n}채보' in q('#bInfo').inner_text(),q('#bInfo').inner_text()
  assert ('∇ 대비 +' if kind=='deltaUp' else '∇ 대비 -') in q('.rankGrid').first.inner_text()
 q('#sxKind').select_option('')
 q('#bLv').select_option('15')
 q('#bQ').fill('큐리오시티')
 q('#sxLo').fill('16.175')
 q('#sxHi').fill('16.175')
 assert '16.175' in q('#finalBody').inner_text()
 q('#sxHi').fill('16.174')
 assert not q('.rankGrid').count()
 q('#sxLo').fill('');q('#sxHi').fill('')
 assert not errors,errors
 print('V19 precision PASS')
 assert all(len(r[4].split('.')[1])==3 for r in evaluated)
 q('#finalSort').select_option('overall')
 assert str(next(r[13] for r in evaluated if r[0]=='キュリオシティ' and r[2]=='EXH'))+'위' in q('#finalBody').inner_text()
 q('#finalBody .recordLink').first.click()
 assert q('.refNote a[href*="note.com"]').count()==1
 assert 'VF 기준 15.0' in q('#sdvxEditMeta').inner_text()
 q('[data-edit-view=stats]').click()
 q('#patternTool summary').click()
 def upload(title):
  buf=('title='+title+'\nlevel=15\ndifficulty=extended\nt=120\n--\n'+('1000|00|0-\n0100|00|:-\n0010|00|o-\n0001|00|--\n--\n'*6)).encode()
  q('#patternFile').set_input_files({'name':'demo.ksh','mimeType':'text/plain','buffer':buf})
 upload('No match')
 q('#patternText').get_by_text('곡명·레벨·채보',exact=False).wait_for()
 upload('キュリオシティ')
 q('#patternText').get_by_text('버튼 시작 24회',exact=False).wait_for()
 assert '계단 0' in q('#patternText').inner_text()
 q('#sdvxEditCancel').click()
 for goal in ['keys','knob','mix','visual','sustain']:
  q('#finalSort').select_option(goal)
  assert '1위' in q('.rankGrid').first.inner_text()
 q('#bQ').fill('')
 for mode in ['level','overall','s','p','my','low']:
  q('#finalSort').select_option(mode)
  assert q('#finalBody details').count()
 q('[data-tier=list]').click()
 assert q('#sxMode').is_visible()
 assert not errors,errors
 print('V14 PASS')
 page.reload()
 q('[data-game=sdvx]').first.evaluate('el=>el.click()')
 q('[data-sview=bridge]').click();q('[data-tier=final]').click()
 q('#finalSort').select_option('keys')
 assert q('.rankGrid').first.locator('td b').first.inner_text()=='1위'
 q('.rankGrid .recordLink').first.click()
 q('[data-edit-view=stats]').click();q('#patternTool summary').click()
 assert '버튼 시작 24회' in q('#patternText').inner_text()
 q('#patternClear').click()
 assert q('#patternClear').is_hidden()
 q('#sdvxEditCancel').click()
 assert '평가 0 ·' in q('#finalHint').inner_text()
 assert not errors,errors
 print('V14 persistence PASS')
 # Personal ranks use only entered constants, including provisional charts.
 page.evaluate("localStorage.clear()")
 page.reload()
 q('[data-game=sdvx]').first.evaluate('el=>el.click()')
 q('[data-sview=bridge]').click();q('[data-tier=final]').click()
 q('#finalSort').select_option('mine')
 assert '입력 0 ·' in q('#finalHint').inner_text()
 def personal_edit(name,x):
  q('#bLv').select_option('15');q('#bQ').fill(name)
  if not q('#finalBody details').first.evaluate('el=>el.open'):
   q('#finalBody summary').first.click()
  q('.rankGrid .recordLink').first.click()
  assert q('#sxPersonal').is_visible()
  q('#sxPersonal').fill(x)
  q('#sdvxEditSave').click()
 personal_edit('MAX 300 takamatt MIN REMIX','15.7')
 assert '공통 상수 잠정' in q('#finalBody').inner_text()
 personal_edit('큐리오시티','16.1')
 assert '실질 대비 -0.075' in q('#finalBody').inner_text()
 q('#bQ').fill('')
 for width in [344,380,780,1200]:
  page.set_viewport_size({'width':width,'height':810})
  assert page.evaluate('document.body.scrollWidth')<=width
 for mode,first in [('mineLevel','1위'),('my','2위'),('mine','1위')]:
  q('#finalSort').select_option(mode)
  assert q('.rankGrid td b').first.inner_text()==first
 q('#bQ').fill('MAX 300 takamatt MIN REMIX')
 assert q('.rankGrid td b').first.inner_text()=='2위'
 with page.expect_download() as dl:q('#finalCSV').click()
 with dl.value.path().open(encoding='utf-8-sig',newline='') as f:sample=list(csv.reader(f))[1]
 assert sample[-7:-4]==['2','2',''] and sample[5]=='잠정' and sample[13],sample
 personal_edit('MAX 300 takamatt MIN REMIX','16.1')
 assert '동점' in q('.rankGrid').first.inner_text()
 personal_edit('MAX 300 takamatt MIN REMIX','16.101')
 assert q('.rankGrid td b').first.inner_text()=='1위'
 page.reload()
 q('[data-game=sdvx]').first.evaluate('el=>el.click()')
 q('[data-sview=bridge]').click();q('[data-tier=final]').click()
 q('#finalSort').select_option('mine')
 assert '16.101' in q('#finalBody').inner_text()
 assert '입력 2 ·' in q('#finalHint').inner_text()
 personal_edit('MAX 300 takamatt MIN REMIX','')
 assert '입력 0 ·' in q('#finalHint').inner_text()
 q('#bQ').fill('큐리오시티')
 assert q('.rankGrid td b').first.inner_text()=='1위'
 q('#finalSort').select_option('overall')
 assert '2701위' in q('#finalBody').inner_text()
 assert not errors,errors
 print('V14 personal PASS')

 # A personal estimate requires three distinct, non-provisional local peers.
 for name,x in [('Belly Flopper','15.7'),('New Leaf','16.1'),('Aragami','15.5')]:
  q('#finalSort').select_option('mine')
  personal_edit(name,x)
 personal_edit('큐리오시티','')
 q('#finalSort').select_option('overall')
 q('.rankGrid .recordLink').first.click();q('[data-edit-view=stats]').click()
 assert '16.305' in q('.personalForecast').inner_text(),q('.refNote').inner_text()
 q('#sdvxEditCancel').click()
 q('#finalSort').select_option('mine')
 personal_edit('New Leaf','')
 q('#bQ').fill('큐리오시티')
 q('#finalSort').select_option('overall')
 q('.rankGrid .recordLink').first.click()
 assert q('.personalForecast').count()==0
 assert not errors,errors
 print('V14 forecast PASS')

 # Synthetic scores test gating, never used in the deployed model.
 page.set_viewport_size({"width":380,"height":840})
 from pathlib import Path
 charts=json.loads(Path('sdvx-data.js').read_text().split(' = ',1)[1].split(';\nwindow.SDVX_META')[0])
 candidates=[r for r in charts if r[2]==15 and r[7] and r[1]=='EXH']
 candidates.sort(key=lambda r:r[7][0]/sum(r[7]))
 fixture=[dict(title=r[0],diff=r[1],sid=r[12],level=15,score=score,lamp='COMP') for rows,score in [(candidates[:30],9200000),(candidates[-30:],9800000)] for r in rows]
 def load_sample(rows):
  page.evaluate("""rows=>{localStorage.clear();localStorage.setItem('rhythm-hub:sdvx:records:v1',JSON.stringify(rows))}""",rows)
  page.reload()
  q('[data-game=sdvx]').first.evaluate('el=>el.click()')
  q('[data-sview=practice]').click()
  q('#planGoal').select_option('localScore')
  assert '선택' in q('.localCheck').inner_text()
  q('#sxLevel').select_option('15')
  print(q('.localCheck').inner_text())
 load_sample(fixture[:11])
 assert '/12곡' in q('.localCheck').inner_text() and not q('.sxPick').count()
 load_sample([dict(r,score=9500000) for r in fixture])
 assert '보류' in q('.localCheck').inner_text() and not q('.sxPick').count()
 load_sample(fixture)
 assert q('.sxPick').count()==10
 assert '9,800,000' in q('.sxPick strong').first.inner_text()
 assert page.evaluate('document.body.scrollWidth')<=380
 q('.courseRow .recordLink').first.click()
 q('[data-edit-view=stats]').click()
 assert '9,800,000' in q('.scoreCheck').inner_text()
 assert not errors,errors
 print('V16 local validation PASS')

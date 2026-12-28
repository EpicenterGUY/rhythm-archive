import json,collections,re
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.model_selection import GroupKFold,LeaveOneGroupOut
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
raw=json.loads(Path('sdvx-data.js').read_text().split(' = ',1)[1].split(';\nwindow.SDVX_META')[0])
import argparse,csv
parser=argparse.ArgumentParser(description='Run with the unfiltered V36 SDVX final table CSV and matching sdvx-data.js.')
parser.add_argument('csv')
args=parser.parse_args()
with open(args.csv,encoding='utf-8-sig',newline='') as stream:
 rows=list(csv.reader(stream))[1:]
assert len(rows)==8741 and all(len(r)==31 for r in rows)
labels={(r[0].lstrip("'"),r[2],int(r[10])):r for r in rows}
songs=collections.defaultdict(list)
for r in raw:
 if r[7] and sum(r[7]) and not r[19]:songs[r[12]].append(r)
A=[];keys=[];L=[];Y=[];G=[];P=[];titles=[]
for sid,rows in songs.items():
 for r in rows:
  t,d,l=r[:3]
  v=labels.get((t,d,l))
  if not v or l>16 or r[13]:continue
  a,b,c=r[7];s=a+b+c
  bpm=[float(x) for x in re.findall(r'\d+(?:\.\d+)?',r[9])] or [150]
  other=[x for x in rows if x!=r]
  h=max(other,key=lambda x:x[2]) if other else r
  z=sum(h[7])
  A.append([a,b,c,s,a/s,b/s,c/s,min(300,max(bpm)),len(bpm)>1,s/z,a/(h[7][0]+10),b/(h[7][1]+10),c/(h[7][2]+10),min(h[2],17)-l,d=='NOV',d=='ADV',d=='EXH',l])
  keys.append(sid+d);G.append(sid);L.append(l);titles.append(t)
  Y.append(float(v[-9])-l if v[5] in ['공략 평가','등급 환산'] else np.nan)
  P.append((v[5]=='잠정' or '시리즈 제외 검증' in v[6]) and '엇갈려' not in v[6] and '출처별 표기' not in v[6])
X=np.array(A);L=np.array(L);Y=np.array(Y);P=np.array(P);G=np.array(G);series=np.array([g[:2] for g in G])
for l in range(1,17):
 ix=L==l
 X[ix,:8]=rankdata(X[ix,:8],axis=0)/(ix.sum()+1)
out={}
for lo,hi in [(1,14),(15,15),(16,16)]:
 sel=(L>=lo)&(L<=hi);D=np.where(sel&np.isfinite(Y))[0];T=np.where(sel&P)[0]
 print(lo,hi,len(D),len(T))
 oof=[];targets=[]
 for kind,cv,groups in [('song',GroupKFold(5),G),('series',LeaveOneGroupOut(),series)]:
  pred=np.zeros((len(D),2));estim=[]
  for train,test in cv.split(D,groups=groups[D]):
   a,b=D[train],D[test];est=[]
   for i,m in enumerate((ExtraTreesRegressor(120,min_samples_leaf=6,max_features=.8,random_state=36),make_pipeline(StandardScaler(),Ridge(40)))):
    m.fit(X[a],np.clip(Y[a],.05,.95));pred[test,i]=m.predict(X[b]);est.append(m.predict(X[T]))
   estim.append(np.array(est).T)
  oof.append(pred);targets.append(np.array(estim))
 def valid(vals):
  return (vals.min(axis=-1)>=.55)|(vals.max(axis=-1)<=.45)
 def score(vals):
  return np.where(vals.mean(axis=-1)>.5,.65,.35)
 O=np.hstack(oof);V=valid(O);accepted=set()
 for l,h in ([(1,6),(7,10),(11,14)] if hi==14 else [(lo,hi)]):
  ix=V&(L[D]>=l)&(L[D]<=h)
  y=Y[D[ix]];p=score(O[ix])
  print('band',l,h,len(y),'base',np.mean(abs(.5-y)),'new',np.mean(abs(p-y)),'dir',np.mean((p-.5)*(y-.5)>0))
  mm=np.zeros(len(D))
  for tr,te in GroupKFold(5).split(D,groups=G[D]):mm[te]=np.median(Y[D[tr]])
  if len(y)>=30 and np.mean(abs(p-y))<=.90*min(np.mean(abs(mm[ix]-y)),np.mean(abs(.5-y))):
   accepted.update(range(l,h+1))
  print('median',np.mean(abs(mm[ix]-y)), 'correct',sum((p-.5)*(y-.5)>0))
 Z=np.hstack([targets[0].transpose(1,0,2).reshape(len(T),-1),np.array([targets[1][list(np.unique(series[D])).index(series[j]),i] if series[j] in series[D] else [0,1] for i,j in enumerate(T)])])
 for j,p in zip(T[valid(Z)],score(Z[valid(Z)])):
  if L[j] in accepted:out[keys[j]]=[int(L[j]),int(round(100*p))]
 print('targets',collections.Counter(L[T[valid(Z)]]))
html=Path('index.html').read_text()
expected=json.loads(html.split('const cohort36=')[1].split(';')[0])
assert out==expected,(len(out),len(expected))
print('V36 verified',len(out))

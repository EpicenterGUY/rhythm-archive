"""Rebuild Lv15 training labels, compare predictions on disjoint song/series folds."""
import json,re
from pathlib import Path
import numpy as np
from sklearn.model_selection import GroupKFold,LeaveOneGroupOut
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge,LogisticRegression
from sklearn.pipeline import make_pipeline
raw=Path('sdvx-data.js').read_text(encoding='utf8')
html=Path('index.html').read_text(encoding='utf8')
def extract(s,marker):return json.JSONDecoder().raw_decode(s.split(marker,1)[1])[0]
meta=extract(raw,'window.SDVX_META = ')
catalog=extract(raw,'window.SDVX_CATALOG = ')
recover=extract(html,'const recovered15=')
rows=[]
for row in catalog:
 if row[2]!=15 or row[19] or meta[row[12]][5] or len(row[7])!=3:continue
 ref=recover.get(row[12]+row[1])
 if not row[3] and ref and row[0]==ref[0]:row[3]=ref[1][0]
 if row[3] in list('EDCBA'):rows.append(row)
assert len(rows)==183
def features(r):
 x,h,l=r[7];n=x+h+l
 return [*np.log1p(r[7]),x/n,h/n,min(300,max(map(int,re.findall('[0-9]+',r[9])) or [160]))]
X=np.asarray(list(map(features,rows)))
y=np.array([.05+.2*'EDCBA'.index(r[3]) for r in rows])
def ridge():return make_pipeline(StandardScaler(),Ridge(alpha=20))
for name,split,group in [('song',GroupKFold(5),[r[0]for r in rows]),('series',LeaveOneGroupOut(),[r[12][:2] for r in rows])]:
 results={k:np.full_like(y,np.nan) for k in ['median','old','ridge','step','shrink','ordinal']}
 for train,test in split.split(X,y,group):
  assert not set(np.array(group)[train])&set(np.array(group)[test])
  orig=[i for i in train if rows[i][12]+rows[i][1] not in recover]
  results['median'][test]=np.median(y[train])
  results['old'][test]=ridge().fit(X[orig],y[orig]).predict(X[test]).clip(.2,.8)
  v=ridge().fit(X[train],y[train]).predict(X[test]).clip(.2,.8)
  results['ridge'][test]=v
  results['step'][test]=np.floor(v*20+.5)/20
  results['shrink'][test]=np.floor((v+np.median(y[train]))*10+.5)/20
  z=np.zeros(len(test))+.05
  for cut in [.15,.35,.55,.75]:
   target=y[train]>cut
   if len(set(target))<2:continue
   m=make_pipeline(StandardScaler(),LogisticRegression(C=.05)).fit(X[train],target)
   z+=.2*(m.predict(X[test]))
  results['ordinal'][test]=z.clip(.2,.8)
 for k,v in results.items():
  assert np.isfinite(v).all()
  err=abs(y-v)
  print(name,k,round(err.mean(),5),round(np.quantile(err,.9),5),sum(err>.300001))
model=ridge().fit(X,y)
w=model[1].coef_/model[0].scale_
print(json.dumps([float(model[1].intercept_-model[0].mean_@w),*w]))
print('median',np.median(y))
assert len(recover)==11 and set(r[12]+r[1]for r in rows)>=set(recover)
assert np.median(y)==.25
np.testing.assert_allclose(extract(html,'const clearFit={\n 15:'),[model[1].intercept_-model[0].mean_@w,*w],atol=1e-10)

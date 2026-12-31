"""Evaluate Lv16 clear estimates on song and series holdouts, never on fitted rows."""
from pathlib import Path
import json,re
import numpy as np
from sklearn.model_selection import GroupKFold,LeaveOneGroupOut
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline

raw=Path('sdvx-data.js').read_text(encoding='utf-8')
meta=json.JSONDecoder().raw_decode(raw.split('window.SDVX_META = ')[1])[0]
catalog=json.JSONDecoder().raw_decode(raw.split('window.SDVX_CATALOG = ')[1])[0]
grades=['F↓','EF','CD','AB','S']
rows=[r for r in catalog if r[2]==16 and r[3] in grades and len(r[7])==3 and not r[19] and not meta[r[12]][5] and re.fullmatch(r'16\.\d+',r[15])]
def features(r):
 x,h,l=r[7];total=x+h+l
 bpm=list(map(float,re.findall(r'\d+(?:\.\d+)?',r[9])))
 return [float(r[15])-16,x,h,l,x/total,l/total,min(260,max(bpm or [170])),int(len(bpm)>1)]
X=np.array(list(map(features,rows)))
y=np.array([.05+.2*grades.index(r[3]) for r in rows])
print(len(rows))
def ridge():return make_pipeline(StandardScaler(),Ridge(alpha=20))
for name,splitter,groups in [('song',GroupKFold(5),[r[0] for r in rows]),('series',LeaveOneGroupOut(),[r[12][:2] for r in rows])]:
 pred=np.full_like(y,np.nan)
 for train,test in splitter.split(X,y,groups):
  assert set(np.array(groups)[train]).isdisjoint(np.array(groups)[test])
  pred[test]=ridge().fit(X[train],y[train]).predict(X[test]).clip(.2,.8)
 assert np.isfinite(pred).all()
 for label,val in [('continuous',pred),('step05',np.floor(pred*20+.5)/20),('threeBands',np.select([pred<.35,pred<.55],[.2,.5],default=.8))]:
  err=abs(val-y)
  print(name,label,round(err.mean(),5),round(np.quantile(err,.9),5),round((err>.3+1e-8).mean(),5))
model=ridge().fit(X,y)
w=model[1].coef_/model[0].scale_
print(json.dumps([float(model[1].intercept_-model[0].mean_@w),*w]))
# The app retains the original linear model. Check its conversion to grade midpoints.
html=Path('index.html').read_text(encoding='utf-8').split('function estimate16(c,step=false){')[1].split('const personalNumber=')[0]
legacy=np.fromstring(html.split('const w=')[1].split(';')[0][1:-1],sep=',')
bias=float(html.split('w[i],')[1].split(')')[0])
assert len(y)==517
np.testing.assert_allclose(legacy*.2,w,atol=1e-10)
np.testing.assert_allclose(.05+.2*bias,model[1].intercept_-model[0].mean_@w,atol=1e-10)

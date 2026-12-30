"""Compare fixed candidates to V127 with identical out-of-group partitions."""
from sklearn.linear_model import QuantileRegressor
from sklearn.ensemble import ExtraTreesRegressor
from pathlib import Path
import json,re
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import GroupKFold,LeaveOneGroupOut
from sklearn.linear_model import Ridge

raw=Path('sdvx-data.js').read_text(encoding='utf-8')
meta=json.JSONDecoder().raw_decode(raw.split('window.SDVX_META = ')[1])[0]
catalog=json.JSONDecoder().raw_decode(raw.split('window.SDVX_CATALOG = ')[1])[0]
for level,grades in [(15,['E','D','C','B','A']),(16,['F↓','EF','CD','AB','S'])]:
 rows=[r for r in catalog if r[2]==level and r[3] in grades and len(r[7])==3 and not r[19] and not meta[r[12]][5]]
 X=[];y=[]
 for r in rows:
  a=r[7]
  X.append([*np.log1p(a),a[0]/sum(a),a[1]/sum(a),min(300,max(map(int,re.findall('[0-9]+',r[9])) or [160]))])
  y.append(.05+.2*grades.index(r[3]))
 X=np.asarray(X);y=np.asarray(y)
 model=make_pipeline(StandardScaler(),Ridge(alpha=20))
 models={'ridge':model,'median-regression':make_pipeline(StandardScaler(),QuantileRegressor(quantile=.5,alpha=.01,solver='highs')),
         'trees':ExtraTreesRegressor(n_estimators=160,min_samples_leaf=8,random_state=128,n_jobs=1)}
 for name,splitter,groups in [('song',GroupKFold(5),[r[0] for r in rows]),('series',LeaveOneGroupOut(),[r[12][:2] for r in rows])]:
  outputs={label:np.full(len(y),np.nan) for label in ['median',*models]}
  for train,test in splitter.split(X,y,groups):
   assert set(np.array(groups)[train]).isdisjoint(np.array(groups)[test])
   outputs['median'][test]=np.median(y[train])
   for label,estimator in models.items():
    outputs[label][test]=estimator.fit(X[train],y[train]).predict(X[test]).clip(.2,.8)
  for label,values in outputs.items():
   assert np.isfinite(values).all()
   err=abs(values-y)
   print(level,name,len(y),label,round(err.mean(),5),round(np.quantile(err,.9),5))

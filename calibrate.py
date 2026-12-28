"""Reproduce SDVX provisional first-clear estimates with numpy and scikit-learn."""
import json,re,numpy as np
from sklearn.model_selection import GroupKFold, LeaveOneGroupOut
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from pathlib import Path
s=Path('sdvx-data.js').read_text()
meta=json.JSONDecoder().raw_decode(s.split('window.SDVX_META = ')[1])[0]
data=[r for r in json.loads(s.split(' = ',1)[1].split('];')[0]+']') if not meta[r[12]][5] and len(r[7])==3 and not r[19]]
def feat(r):
 x,h,l=r[7];total=x+h+l
 return [np.log1p(i) for i in r[7]]+[x/total,h/total,min(300,max(map(float,re.findall(r'[0-9]+',r[9])) or [160]))]
for lv,labels in [(15,'E D C B A'),(16,'F↓ EF CD AB S')]:
 pool=[r for r in data if r[2]==lv]
 rows=[r for r in pool if r[3] in labels.split()]
 X=np.array(list(map(feat,rows)))
 y=np.array([.05+.2*labels.split().index(r[3]) for r in rows])
 chips=np.array([r[7][0] for r in pool])
 old=np.array([.45+np.floor(.5+50*((chips<r[7][0]).mean()+(chips<=r[7][0]).mean()))/1000 for r in rows])
 m=make_pipeline(StandardScaler(),Ridge(20))
 for cv,groups in [(GroupKFold(5),[r[0] for r in rows]),(LeaveOneGroupOut(),[r[12][:2] for r in rows])]:
  p=y.copy()
  for tr,te in cv.split(X,y,groups):p[te]=m.fit(X[tr],y[tr]).predict(X[te])
  print(lv,len(y),np.abs(old-y).mean(),np.abs(np.clip(p,.2,.8)-y).mean())
 m.fit(X,y)
 w=m[1].coef_/m[0].scale_
 print(json.dumps([m[1].intercept_-w@m[0].mean_,*w]))

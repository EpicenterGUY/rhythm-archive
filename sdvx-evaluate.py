import json,re,numpy as np
from sklearn.model_selection import cross_val_predict,LeaveOneGroupOut
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error as mae
from scipy.stats import spearmanr
s=open('sdvx-data.js').read()
data,meta=s.split(';\nwindow.SDVX_META = ')
rows=json.loads(data.split(' = ',1)[1]);meta=json.loads(meta.rstrip(';\n'))
for lv,ranks in [(15,['E','D','C','B','A']),(16,['F↓','EF','CD','AB','S'])]:
 a=[x for x in rows if x[2]==lv and not meta[x[12]][5] and len(x[7])==3 and (lv==15 or re.fullmatch("16[.][0-9]+",x[15]))]
 def features(r):
  bpm=list(map(float,re.findall(r'\d+(?:\.\d+)?',r[9])))
  ch,h,l=r[7]
  return ([float(r[15])-16] if lv==16 else [])+[ch,h,l,ch/(h+l+ch),l/(h+l+ch),min(260,max(bpm or [170])),int(len(bpm)>1)]
 x=np.array([features(r)for r in a]);idx=[i for i,r in enumerate(a) if r[3] in ranks];y=np.array([ranks.index(a[i][3]) for i in idx]);g=np.array([a[i][12][:2] for i in idx]);m=make_pipeline(StandardScaler(),Ridge(alpha=20))
 p=cross_val_predict(m,x[idx],y,groups=g,cv=LeaveOneGroupOut())
 baseline=np.array([np.median(y[g!=t])for t in g])
 print(lv, len(idx),mae(y,p),mae(y,baseline),spearmanr(y,p).statistic,np.mean(np.round(p)==y),np.mean(np.abs(np.round(p)-y)<=1))
 print([(t,round(spearmanr(y[g==t],p[g==t]).statistic,2))for t in sorted(set(g))])
 m.fit(x[idx],y);pred=m.predict(x);print('pred range',np.quantile(pred,[0,.1,.5,.9,1]),np.bincount(y))
 if lv==16:
  weights=m[1].coef_/m[0].scale_
  print('params',m[1].intercept_-weights@m[0].mean_,weights.tolist())
  for i in range(3):
   mask=np.digitize(p,[1.5,2.5])==i
   print('group',i,len(y[mask]),np.bincount(y[mask],minlength=5),np.sum(np.digitize(np.delete(pred,idx),[1.5,2.5])==i))
  print('group accuracy',np.mean(np.digitize(p,[1.5,2.5])==np.digitize(y,[1.5,2.5])))

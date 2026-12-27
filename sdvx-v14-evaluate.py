"""Rebuild the V14 auxiliary score snapshot. Run with scikit-learn 1.8.0."""
import os
os.environ["OMP_NUM_THREADS"]="1"
import json,re,sys
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold,cross_val_predict
from sklearn.metrics import balanced_accuracy_score
html=Path("index.html").read_text()
wiki=json.loads(html.split("const wiki9=",1)[1].split(", [scales,coeff,bias]=",1)[0])
songs,meta=Path("sdvx-data.js").read_text().split(";\nwindow.SDVX_META = ")
meta=json.loads(meta.rstrip(";\n"))
a=[r for r in json.loads(songs.split(" = ",1)[1]) if not meta[r[12]][5] and r[7]]
lv=np.array([r[2]//10 if r[2]>100 else r[2] for r in a])
g=np.array([r[12] for r in a])
def features(r):
 c,h,l=r[7];s=c+h+l
 bpm=[float(x) for x in re.findall(r'\d+(?:\.\d+)?',r[9])] or [170]
 return [c,h,l,s,c/s,h/s,l/s,min(300,max(bpm)),int(len(bpm)>1),int(r[12][:2]),int(r[1]=='NOV'),int(r[1]=='ADV'),int(r[1]=='EXH')]
x=np.array([features(r) for r in a])
# Keep all charts of a song in the same fold, without using guide labels.
pred=cross_val_predict(HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=12,random_state=7),x,lv,groups=g,cv=GroupKFold(5))
for i in range(1,21):
 j=lv==i;pred[j]=(pred[j]-pred[j].mean())/pred[j].std()
y=np.array([{'불렙':1,'물렙':0}.get(wiki.get(r[12]+r[1],[''])[0],-1) for r in a])
ix=(y>=0)&(lv<=14)
v=np.column_stack((np.log1p(x[:,:3]),x[:,[4,5,7,8]]))
for i in range(1,15):
 j=lv==i;v[j]=np.clip((v[j]-v[j].mean(0))/np.maximum(v[j].std(0),.001),-3,3)
p=cross_val_predict(LogisticRegression(C=.15,class_weight='balanced'),v[ix],y[ix],groups=g[ix],cv=GroupKFold(5),method='predict_proba')[:,1]
scores=np.rint(pred*1000).astype(int)
j=(abs(p-.5)<.2)&(abs(scores[ix])>=800)&((scores[ix]>0)==(p>.5))
print('Ambiguous guide subset',j.sum(),np.sum((scores[ix][j]>0)==y[ix][j]),balanced_accuracy_score(y[ix][j],scores[ix][j]>0))
# V15 exploratory strata. The hit is the primary classifier's direction.
z=scores[ix]
signal=np.where(abs(z)>=800,np.sign((p-.5)*z),0)
for flag,label,expected in [(1,'aligned',(105,110)),(-1,'opposed',(9,13)),(0,'weak auxiliary',(94,110))]:
 k=(abs(p-.5)>=.2)&(signal==flag)
 result=(int(np.sum((p[k]>.5)==y[ix][k])),int(k.sum()))
 print('V15',label,*result)
 assert result==expected
for l,grades in [(15,'E D C B A'),(16,'F↓ EF CD AB S'),(17,'F- F E D C B B+ A A+'),(18,'F E D C B A A+ S SS'),(19,'F E D C B A A+ S'),(20,'B A A+ S')]:
 idx=[i for i,r in enumerate(a) if lv[i]==l and r[3] in grades.split()]
 target=np.array([grades.split().index(a[i][3]) for i in idx])
 print('Level',l,len(idx),'rho',round(spearmanr(scores[idx],target).statistic,3))
 if l==15:
  for name,z in [('id',g[idx]),('model',scores[idx])]:
   z=-np.argsort(np.argsort(z)) if name=='id' else z
   left,right=np.where(target[:,None]>target)
   print(name,'pair accuracy',np.mean((z[left]>z[right])+.5*(z[left]==z[right])))
# One quantized score per matched chart, keyed by stable song id and difficulty.
snapshot={r[12]+r[1]:int(z) for r,z,l in zip(a,scores,lv) if l<=15}
if '--export' in sys.argv:
 print(json.dumps(snapshot,separators=(',',':')))
else:
 assert snapshot==json.loads(html.split('const auxiliary14=',1)[1].split(';\n',1)[0])
 print('V14 snapshot verified')

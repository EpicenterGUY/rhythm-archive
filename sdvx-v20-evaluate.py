"""V20 auxiliary order for Lv.16–19. scikit-learn 1.8.0."""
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
scores=np.rint(pred*1000).astype(int)
for level,grades in [(16,'F↓ EF CD AB S'),(17,'F- F E D C B B+ A A+'),(18,'F E D C B A A+ S SS'),(19,'F E D C B A A+ S'),(20,'B A A+ S')]:
 idx=[i for i,r in enumerate(a) if lv[i]==level and r[3] in grades.split()]
 target=np.array([grades.split().index(a[i][3]) for i in idx])
 pairs=[(idx[i],idx[j]) for i,j in zip(*np.where(target[:,None]>target)) if a[idx[i]][14:16]==a[idx[j]][14:16] and a[idx[i]][2]==a[idx[j]][2]]
 print(level,'same source levels and tier labels:',len(pairs),'strictly correct',sum(scores[i]>scores[j] for i,j in pairs))
snapshot={r[12]+r[1]:int(z) for r,z,l in zip(a,scores,lv) if 16<=l<=19}
if '--export' in sys.argv:
 print(json.dumps(snapshot,separators=(',',':')))
else:
 assert snapshot==json.loads(html.split('const secondary20=')[1].split(';\n')[0])
 print('V20 snapshot verified')

"""Reproduce the V21 series-exclusion audit, using scikit-learn 1.8.0."""
import sys
import json,numpy as np,re
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score
from pathlib import Path
# Evaluate the frozen V10 labels and feature snapshot without contacting external services.
html=Path("index.html").read_text()
w=json.loads(html.split("const wiki9=",1)[1].split(", [scales,coeff,bias]=",1)[0])
songs,meta=Path("sdvx-data.js").read_text().split(";\nwindow.SDVX_META = ")
meta=json.loads(meta.rstrip(";\n"))
a=[r for r in json.loads(songs.split(" = ",1)[1]) if not meta[r[12]][5] and r[2]<=16 and r[7]]
def features(r):
 c,h,l=r[7];s=c+h+l
 bpm=[float(x) for x in re.findall(r'\d+(?:\.\d+)?',r[9])] or [170]
 return [np.log(1+c),np.log(1+h),np.log(1+l),c/s,h/s,min(300,max(bpm)),int(len(bpm)>1)]
x=np.array([features(r) for r in a]);lv=np.array([r[2]for r in a])
y=np.array([{'불렙':1,'물렙':0}.get(w.get(r[12]+r[1],[''])[0],-1)for r in a])
g=np.array([r[12] for r in a]);ix=(y>=0)&(lv<=14)
params={}
for i in range(1,17):
 sub=x[lv==i];mu=sub.mean(0);std=sub.std(0);std[std<.001]=1
 params[i]=[mu.tolist(),std.tolist()];x[lv==i]=np.clip((sub-mu)/std,-3,3)
m=LogisticRegression(C=.15,class_weight='balanced')
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
groups=np.array([k[:2] for k in g])
# Withhold all guide labels for the chart's series. Keep the public feature scaling.
out=np.zeros(len(a),dtype=int)
for group in sorted(set(groups)):
 train=ix&(groups!=group)
 test=(groups==group)&(lv<=14)
 out[test]=np.where(m.fit(x[train],y[train]).predict_proba(x[test])[:,1]>.5,1,-1)
for lo,hi in [(1,6),(7,10),(11,14)]:
 test=ix&(lv>=lo)&(lv<=hi)
 print(lo,hi,test.sum(),np.sum((out[test]>0)==y[test]),balanced_accuracy_score(y[test],out[test]>0))
ranks=['F↓','EF','CD','AB','S']
idx=[i for i,r in enumerate(a) if r[2]==16 and re.fullmatch(r'16\.\d+',r[15])]
def features16(r):
 ch,h,l=r[7]
 bpm=list(map(float,re.findall(r'\d+(?:\.\d+)?',r[9])))
 return [float(r[15])-16,ch,h,l,ch/(h+l+ch),l/(h+l+ch),min(260,max(bpm or [170])),int(len(bpm)>1)]
v=np.array([features16(a[i]) for i in idx])
target=np.array([ranks.index(a[i][3]) if a[i][3] in ranks else -1 for i in idx])
series=groups[idx]
for group in sorted(set(series)):
 train=(target>=0)&(series!=group)
 test=series==group
 model=make_pipeline(StandardScaler(),Ridge(alpha=20))
 out[np.array(idx)[test]]=np.digitize(model.fit(v[train],target[train]).predict(v[test]),[1.5,2.5])-1
for i in [-1,0,1]:
 sel=(target>=0)&(out[idx]==i)
 print('16',i,sel.sum(),np.sum(np.digitize(target[sel],[1.5,2.5])-1==i))
snapshot={r[12]+r[1]:int(out[i]) for i,r in enumerate(a) if lv[i]<=14 or i in idx}
if '--export' in sys.argv:
 print(json.dumps(snapshot,separators=(',',':')))
else:
 assert snapshot==json.loads(html.split('const holdout21=')[1].split(';\n')[0])
 print('V21 verified')

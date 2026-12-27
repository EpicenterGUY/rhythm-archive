"""Reproduce the V17 directional model, using scikit-learn 1.8.0."""
import sys
from sklearn.ensemble import ExtraTreesClassifier
import json,numpy as np,re
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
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
aux=json.loads(html.split('const auxiliary14=')[1].split(';\n')[0])
keys=[r[12]+r[1] for r in a]
z=np.array([aux.get(k,10000) for k in keys])
tree=ExtraTreesClassifier(n_estimators=300,min_samples_leaf=3,random_state=1,class_weight='balanced')
# Hold out all charts of each labelled song, even those with no label.
p=np.empty(len(a));q=np.empty(len(a))
def predict(train,test):
 for model,out in [(m,p),(tree,q)]:
  out[test]=model.fit(x[train],y[train]).predict_proba(x[test])[:,1]
idx=np.flatnonzero(ix)
for train,test in GroupKFold(5).split(x[ix],y[ix],g[ix]):
 predict(idx[train],np.isin(g,g[ix][test]))
predict(idx,~np.isin(g,g[ix]))
eligible=(lv<=14)&(abs(z)<800)&(abs(p-.5)<.2)&(abs(q-.5)>=.1)&((q>.5)==(p>.5))
test=eligible&ix
print('Guide cases, correct, balanced accuracy:',test.sum(),(y[test]==(q[test]>.5)).sum(),balanced_accuracy_score(y[test],q[test]>.5))
assert test.sum()==38 and (y[test]==(q[test]>.5)).sum()==29
snapshot={k:(1 if q[i]>.5 else -1) for i,k in enumerate(keys) if eligible[i] and not ix[i]}
if '--export' in sys.argv:
 print(json.dumps(snapshot,separators=(',',':')))
else:
 assert snapshot==json.loads(html.split('const trees17=')[1].split(';\n')[0])
 print('V17 snapshot verified')
bands=json.loads(html.split('const guideBand12=')[1].split(';\n')[0])
extra=[snapshot[k]=={'상위':1,'하위':-1}[label] for k,(level,label) in bands.items() if k in snapshot and label in ('상위','하위')]
print('Existing guide bands, correct:',len(extra),sum(extra))

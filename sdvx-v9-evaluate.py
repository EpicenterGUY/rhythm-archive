import json,numpy as np,re,collections
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold,cross_val_predict
from sklearn.metrics import roc_auc_score,balanced_accuracy_score
from scipy.stats import spearmanr
from pathlib import Path
# Evaluate the frozen V10 labels and feature snapshot without contacting external services.
html=Path("index.html").read_text()
w=json.loads(html.split("const wiki9=",1)[1].split(", [scales,coeff,bias]=",1)[0])
params0,weights,intercept=json.loads(html.split(", [scales,coeff,bias]=",1)[1].split(";\n",1)[0])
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
p=cross_val_predict(m,x[ix],y[ix],groups=g[ix],cv=GroupKFold(5),method='predict_proba')[:,1]
for sl in [(1,14),(1,6),(7,10),(11,14)]:
 j=(lv[ix]>=sl[0])&(lv[ix]<=sl[1]);print(sl,j.sum(),roc_auc_score(y[ix][j],p[j]),balanced_accuracy_score(y[ix][j],p[j]>=.5))
m.fit(x[ix],y[ix]);pred=m.predict_proba(x)[:,1];print(m.coef_,m.intercept_)
for i,l in [(15,'E D C B A'),(16,'F↓ EF CD AB S')]:
 j=[k for k,r in enumerate(a) if r[2]==i and r[3] in l.split()];print(i,len(j),spearmanr(pred[j],[l.split().index(a[k][3]) for k in j]))
for t in [.2,.3,.4]:
 j=abs(p-.5)>=t;print(t,j.sum(),np.mean((p[j]>.5)==y[ix][j]),np.sum(abs(pred-.5)>=t))
assert np.allclose(m.coef_[0],weights,atol=1e-4) and np.isclose(m.intercept_[0],intercept,atol=1e-4)
assert all(np.allclose(params0[str(i)],params[i]) for i in params)
print("V10 reference parameters match.")

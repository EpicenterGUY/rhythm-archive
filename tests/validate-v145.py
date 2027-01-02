import json,numpy as np,re
from sklearn.linear_model import Ridge,LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.metrics import mean_absolute_error as mae
from scipy.stats import spearmanr
import subprocess
rows=json.loads(subprocess.check_output(['node','tests/review-v145.cjs','--data']))
for l in ('15','16'):
 a=[r for r in rows if r['level']==l and not(r.get('gap') or r.get('conflict97') or r.get('gap90')) and all(x!=None for x in r['dna91']) and (r['from127']=='grade' or r['model141'])]
 def feat(r):
  n,x,h,laser,bpm=r['dna91'];p=r['goals88'][2]
  return [np.log1p(n*x/100),np.log1p(n*h/100),np.log1p(n*laser/100),x,h,min(bpm,300)]+([p[0]] if l=='16' and p else [])
 def prior(r):
  if l=='15':return feat(r)
  n,x,h,z,b=r['dna91']
  return [r['goals88'][2][0]-16,n*x/100,n*h/100,n*z/100,x/100,z/100,min(260,b),int(len(re.findall(r'\d+(?:\.\d+)?',str(r['bpm'])))>1)]
 a=[r for r in a if len(feat(r))==(7 if l=='16' else 6)]
 t=[r for r in a if r['from127']=='grade']
 x=np.array(list(map(feat,t)));u=np.array(list(map(prior,t)));y=np.array([r['goals88'][0][0]-int(l) for r in t]);g=np.array([r['sid'][:2] for r in t])
 pred=np.zeros_like(y);base=np.zeros_like(y);old=np.zeros_like(y)
 def fit(i):return make_pipeline(StandardScaler(),Ridge(alpha=20)).fit(x[i],y[i])
 for i,j in LeaveOneGroupOut().split(x,y,g):
  pred[j]=fit(i).predict(x[j]);base[j]=np.median(y[i])
  old[j]=LinearRegression().fit(u[i],y[i]).predict(u[j]).clip(.2,.8)
  if l=='15':old[j]=(old[j]+.25)/2
 def blend(old,new):
  return np.round(old+np.clip(.5*(new-old),-.02,.02),2)
 print(l,len(t),'median,prior,ridge,blend',*[round(mae(y,v),6) for v in (base,old,pred,blend(old,pred))])
 model=fit(np.arange(len(t)));w=model[1].coef_/model[0].scale_;b=model[1].intercept_-w@model[0].mean_
 print(w.tolist(),b)
 fresh=[r for r in a if r['model141']]
 for r,v in zip(fresh,model.predict(list(map(feat,fresh)))):
  expected=r['compare145']['alt']
  assert (expected is None and not 0<=v<1) or (expected is not None and abs(expected-int(l)-round(v,2))<1e-7)
 if l=='16':
  m=[r for r in a if r['model141'] and '판정 유지' in r['reason']]
  cur=np.array([r['model141']['fine']-16 for r in m]);pm=model.predict(list(map(feat,m)))
  print(len(m),'Vaddict rank correlation',*[spearmanr(v,[-r['avg87'][0] for r in m]).statistic for v in (cur,blend(cur,pm))])

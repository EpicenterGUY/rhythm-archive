"""V16 rejected global candidate. Reproduce the Lv.15 series transfer check."""
import json, re
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
from sklearn.model_selection import GroupKFold,cross_val_predict
html=Path('index.html').read_text()
songs,meta=Path('sdvx-data.js').read_text().split(";\nwindow.SDVX_META = ")
meta=json.loads(meta.rstrip(";\n"))
a=[r for r in json.loads(songs.split(" = ",1)[1]) if not meta[r[12]][5] and r[7]]
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
aux=json.loads(html.split('const auxiliary14=')[1].split(';\n')[0])
fix=json.loads(html.split('const recovered15=')[1].split(';\n')[0])
a=[r for r in a if r[2]==15]
def grade(r):
 v=r[3] or fix.get(r[12]+r[1],['',''])[1][:1]
 return 'EDCBA'.find(v) if v else -1
def feat(r):
 c,h,l=r[7];s=c+h+l
 bpm=[float(x) for x in re.findall(r'\d+(?:\.\d+)?',r[9])] or [170]
 return [c,h,l,c/s,h/s,l/s,min(300,max(bpm)),int(len(bpm)>1),int(r[1]=='ADV'),aux[r[12]+r[1]]/1000]
x=np.array([feat(r) for r in a]);y=np.array(list(map(grade,a)));g=np.array([r[12] for r in a])
assert (y>=0).sum()==183
print('Sample size, Spearman rho for chip count / V14 auxiliary / ridge, prediction deciles')
for j in [y>=0,(g>='03000')&(y>=0),(g>='04000')&(y>=0)]:
 m=make_pipeline(StandardScaler(),Ridge(alpha=20))
 if (j==(y>=0)).all():p=cross_val_predict(m,x[j],y[j],groups=g[j],cv=GroupKFold(5))
 else:p=m.fit(x[~j&(y>=0)],y[~j&(y>=0)]).predict(x[j])
 print(len(p),[(round(spearmanr(v,y[j]).statistic,3)) for v in (x[j,0],x[j,-1],p)],np.percentile(p,[10,90]))

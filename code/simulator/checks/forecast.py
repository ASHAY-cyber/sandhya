"""Which forecast does the submitted controller read, and how good is it? Uses saved forecasts only, trains nothing."""
import sys,json;from pathlib import Path;import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'26 Second controller/tests'))
from lib import X
K=X.K
with np.load(R/'22 Indian pilot replay/forecast.npz') if (R/'22 Indian pilot replay/forecast.npz').exists() else np.load(R/'20 Indian evenings test/cache/demand.npz') as z:names=z.files[:12]
print('saved arrays:',names)
for k,name in (('f7','Bareilly'),('f8','Mathura')):
    s=X.ALL[k];print(name,[a for a in s if hasattr(s[a],'shape')][:14])
    Z=s['Z'];late=s['day']>=X.IND
    for tag in ('AI|70','rule|70'):
        if tag in s:
            p=s[tag]*K.LOAD if s[tag].max()<50 else s[tag];e=np.abs(p-Z)[late]
            print(f'  {tag:8} later evenings {late.sum()} | mean error 18:00-24:00 {e.mean():.0f} kW, 19:00-21:00 {e[:,4:12].mean():.0f} kW | average load {Z[late].mean():.0f}, 19:00-21:00 {Z[late][:,4:12].mean():.0f}')
    st=late&((Z[:,4:12]>s['C']).any(1));e=(s['AI|70']*K.LOAD-Z)[st][:,4:12] if s['AI|70'].max()<50 else (s['AI|70']-Z)[st][:,4:12];print(f'  stressed evenings {st.sum()}: AI forecast minus demand, 19:00-21:00, on average {e.mean():.0f} kW')
d=json.load(open(R/'27 Demo/data/evenings.json'))[0];r=d['run']['000'];g=np.array(r['gross']).reshape(24,5).mean(1);f=np.array(r['forecast']);print(d['title'],d['date'],'quarter-hours 19:00 to 21:00');print(' demand  ',g[4:12].round());print(' forecast',f[4:12].round())

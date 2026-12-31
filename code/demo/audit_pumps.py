import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from season_mode import *
full=sim(80,42,1);typ=sim(55,4,1)
def pu(p):
    v={}
    for k in UP:
        for i in full.hot[k]:v.setdefault(int(full.d[k][i]),[]).append((full.Z[k][i][K.W],p*full.c[k][i]))
    return v
_,y=cost(1,0,0,0)
print('PUMP TIMERS against a grid battery for the same yearly money (INR %.0f a year)'%y)
for p in (62,34):
    v=pu(p);z=pool(zero(v))[0];print(f'  pumps {p} kW: help {mean(v):.0f} kW, INR {y/mean(v):,.0f} per kW a year, {z:.1f} to {pool(v)[0]:.1f} | battery with support {pool(zero(v),.25-y/2616/K.LOAD)[0]:.1f}, without {pool(zero(v),.25-y/4644/K.LOAD)[0]:.1f}',flush=True)
for n,m in(('full',full),('typical',typ)):
    for p in (62,34):say(f'{n}, pumps {p}',m(p))
print('ONE LINE, stressed evenings: how much comes from pumps and paused charging alone, before any store or AI acts')
setkit(80,42,1);X.R.D={k:X.ALL[k] for k in X.ALL}
for tag,ks in(('UP',UP),('BD',BD)):
    a=[]
    for k in ks:
        q=X.groups(X.ALL[k],'final')['stressed 19-21'];Z=X.ALL[k]['Z'][q];C=X.ALL[k]['C'];w=[X.R.setup(k,j)['world']['cut'][q]*62/288 for j in range(1000,1012)]
        ex=lambda L:np.maximum(0,L-C).sum(1)/4
        a.append([ex(Z).mean(),np.mean([ex(Z-c).mean() for c in w]),np.mean([ex(Z-c-K.CH).mean() for c in w]),np.mean([((Z-c-K.CH)>C+1e-6).any(1).mean() for c in w])*100])
    print('  ',tag,'without %.0f kWh | pumps rest %.0f | and charging pauses %.0f | evenings still over %.1f%%'%tuple(np.mean(a,0)))

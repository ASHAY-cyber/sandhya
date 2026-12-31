"""python -B long_run.py   Refusals on later dates over 200 new draws. Decided after final.py failed one group; does not replace it. Range: whole draws resampled."""
from packs import *
import packs,morning
packs.CT[:]+=[(morning.OLD,morning.NEW),('extern "C" int simulate(',morning.HELP)];F.update({'line old':LINE,'line new':HERE/'frozen/line'})
use(True);rng=np.random.default_rng(1);P=[('line old',meter()),('line new',meter())]
for tag,ks,q in (('UP',UP,(2,1)),('BD',BD,(0,0))):
    r=run(P,range(2000,2200),ks,*q)
    for g in ('all','stressed 19-21'):
        for j,(n,_) in enumerate(P):
            c=np.stack([np.stack([r[k][j][:,X.groups(X.ALL[k],'final')[g]][...,v].sum(1) for v in (6,7)],1) for k in ks])       # line, draw, (refused, asked)
            f=lambda i:100*(c[:,i,0].sum(1)/c[:,i,1].sum(1));b=[f(rng.integers(0,200,200)).mean() for _ in range(4000)];s=[100*(c[:,i:i+12,0].sum(1)/c[:,i:i+12,1].sum(1)).mean() for i in range(0,192,12)]
            print(f'{tag} {g:15}{n:9}| {f(np.arange(200)).mean():.3f}% ({np.percentile(b,2.5):.2f} to {np.percentile(b,97.5):.2f}) | by line '+' '.join(f'{v:.2f}' for v in f(np.arange(200)))+f' | asked {int(c[...,1].sum())} | a 12-draw run is over 0.5% in {sum(v>.5 for v in s)} of {len(s)}',flush=True)

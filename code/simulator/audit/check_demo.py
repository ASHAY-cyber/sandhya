"""python -B check_demo.py   Reads the numbers out of demo.html and compares them with fresh simulator runs, then counts what random sets of stops do on this evening."""
import sys,re,json;from pathlib import Path
HERE=Path(__file__).resolve().parent;T=(HERE.parent/'27 Demo/demo.html').read_text();G=json.JSONDecoder().raw_decode(T[T.index('GROUP=')+6:])[0]
sys.path.insert(0,str(HERE.parent/'27 Demo'));sys.argv=['x','x']
import numpy as np,group as Q
for n,t in (('typical',True),('full',False)):
    day,z,st=Q.runs(t);g=G[n];kw=np.array([l['kw'] for l in g['lines']]);p=np.array([l['p'] for l in g['lines']]);assert g['day']==day and abs(kw-z[:,:,32:40].transpose(1,0,2)).max()<1e-3 and abs(p-z[0,:,1]).max()<1e-3 and abs(g['promise']-(z[0,:,1].sum()-4*z[0,:,63].max()))<.01
    have=st[:,:4].sum(1)+z[0,:,31]*4.6;raw=(z[:,:,32:40].sum(2)/4-have).max();page=(kw.sum(2)/4-have[:,None]).max();print(f'most any line gives beyond what its stores held: raw runs {raw:.7f} kWh, rounded page {page:.7f} kWh');assert raw<1e-6 and page<8*.0005/4+1e-6    # page figures are rounded to 1 watt
    r=np.random.default_rng(1);out=[]
    for c in (0,1,2,3,4,5,6,8,12):
        m=0
        for _ in range(4000):
            s=np.zeros(64,int);s[r.choice(64,c,False)]=1;m+=kw[np.arange(32),s[:32]+2*s[32:]].sum(0).min()<g['promise']-.1
        out.append(f'{c}: {m/40:.0f}%')
    print(f'{n}: page = fresh runs. Missed with this many random extra stops at 19:30: '+', '.join(out))

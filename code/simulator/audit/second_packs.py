"""python -B second_packs.py   Why does the second program miss 0.8% and the simulator 0.1 to 0.2%? Test: give the second program the packs too. Only two pack numbers per line and evening are taken from the simulator (kW counted on at 17:45, kW really given), drawn at random; all failures and stores are its own."""
import sys;sys.argv=['x','x']
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent/'33 Promise together'))
from pool import *
import second as S2
use(True);W=range(4000,4032)
for tag,ks,q in PL:
    r=run([('group',par())],W,ks,*q);short(r,ks,W,True,0);m=sel(ks,'final');P=[]
    for k in ks:
        y=r[k][0][:,m[k]].reshape(-1,64);st=np.concatenate([X.setup(k,w)[4][m[k]] for w in W]);ok=(st[:,8]>12)&(st[:,11]>12)            # no stop: what is above the stores' own even spending is packs
        u=np.minimum(st[:,4:8],st[:,:4]/2);P.append(np.c_[1.4*y[:,14],y[:,32:40].min(1)-u.sum(1)][ok])
    P=np.concatenate(P);g=np.random.default_rng(3);n=5000;hit=[];no=[]
    for f,o in ((None,no),((1,11),hit)):
        for _ in range(40):
            # same draws as second.group, with packs added
            low,total,m_=None,None,None;z=P[g.integers(0,len(P),(n,32))];o.append(S2.group2(n,32,z,f))
    a,b=np.concatenate(no),np.concatenate(hit);print(f'{tag}: packs counted {P[:,0].mean():.2f} kW, given {P[:,1].mean():.2f} kW a line. Second program with packs: missed {100*a.mean():.3f}% with no extra stop, {100*b.mean():.3f}% (+-{196*b.std()/len(b)**.5:.3f}) with towers and coolers stopped at 20:45',flush=True)

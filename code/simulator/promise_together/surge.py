"""python -B surge.py   An unannounced early need (130 kW, typical line 105, 18:00 to 19:00) on some of 32 lines, line mode, later dates, draws 3700-3731. Real demand after it. One date in 40, five positions, so the learned history stays almost clean."""
import sys;sys.argv=['x','x']
from pool import *
W=range(3700,3732)
for n,t in KITS:
    kw=105 if t else 129.99
    for tag,ks,q in PL:
        use(t);m=sel(ks,'final');base=run([('line',par())],W,ks,*q);acc=[]
        for z in range(0,40,8):
            hit_={k:m[k]&(X.ALL[k]['day']%40==z) for k in ks}
            def f(L,k,C,aux):i=hit_[k];L[i,:4]=C+kw;aux[i,1:21]=C+kw
            s=run([('line',par())],W,ks,*q,loads=f);r={k:np.concatenate([base[k],s[k]]) for k in ks};short(r,ks,W,False,55. if t else 80.)
            acc.append([table(r,ks,hit_,1,32,hit=(1,c)) for c in (0,1,2,4,8,16,32)])
        w=[a[0][3] for a in acc];a=np.mean([[x[0] for x in v] for v in acc],0);print(f'{n}, {tag}: missed % with the surge on 0, 1, 2, 4, 8, 16, 32 of 32 lines: '+', '.join(f'{x:.1f}' for x in a),flush=True)

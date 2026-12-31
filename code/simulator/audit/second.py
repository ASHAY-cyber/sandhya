"""python -B second.py   The typical line again, written from nothing: no simulator, no project code imported. Two machines a line, no packs (so slightly harder than the simulator).
Battery 50 kW, 94 kWh. Towers and coolers 55 kW, 110 kWh. Each is out on 5% of evenings: half known at 17:45, half stop at a random quarter-hour from 18:00 to midnight. One time in five it holds only 50 to 100%."""
import numpy as np
from math import comb
g=np.random.default_rng(20261231);KW=np.array([50.,55.]);KWH=np.array([94.,110.])
def group(n,N,force=None,odds=.05,common=0.,k=4):
    out=g.random((n,N,2))<odds;known=g.random((n,N,2))<.5;full=np.where(g.random((n,N,2))<.2,.5+.5*g.random((n,N,2)),1.);stop=np.where(out&~known,g.integers(0,24,(n,N,2)),99);has=~(out&known)
    if common:                                                         # a shared fault: half of all batteries stop at 19:00
        c=g.random(n)<common;half=g.random((n,N))<.5;stop[...,0]=np.where(c[:,None]&half,np.minimum(stop[...,0],4),stop[...,0])
    e=has*full*KWH;p=np.where(e>0,KW,0);unit=np.minimum(p,e/2)          # what each can hold for two hours: its part of the promise
    if force is not None:
        j,s=force;ok=has[...,j]&(stop[...,j]>12);first=ok.argmax(1);r=np.arange(n);stop[r,first,j]=np.where(ok.any(1),np.minimum(stop[r,first,j],s),stop[r,first,j])
    total=unit.sum((1,2));m=k*unit.max((1,2));low=np.full(n,9e9);left=e.copy()
    for q in range(4,12):                                              # 19:00 to 21:00 in quarters, each store spending evenly
        give=np.where(stop>q,np.minimum(p,left/((12-q)/4)),0);left-=give/4;low=np.minimum(low,give.sum((1,2)))
    return low<total-1e-6,low<total-m-1e-6,(m/total).mean(),(stop<12).sum((1,2))
def group2(n,N,packs,force=None):
    """The same with packs: packs[...,0] kW counted on at 17:45, packs[...,1] kW given."""
    out=g.random((n,N,2))<.05;known=g.random((n,N,2))<.5;full=np.where(g.random((n,N,2))<.2,.5+.5*g.random((n,N,2)),1.);stop=np.where(out&~known,g.integers(0,24,(n,N,2)),99);has=~(out&known);e=has*full*KWH;p=np.where(e>0,KW,0);unit=np.minimum(p,e/2)
    if force is not None:j,s=force;ok=has[...,j]&(stop[...,j]>12);r=np.arange(n);first=ok.argmax(1);stop[r,first,j]=s
    given=(unit*(stop>=12)).sum((1,2))+packs[...,1].sum(1);m=4*np.clip(unit.max(2)-packs[...,0],0,None).max(1);return given<unit.sum((1,2))-m-1e-6
if __name__=='__main__':
    B=40;n=5000;run_=lambda **k:[np.concatenate(x) for x in zip(*[(a,b,d) for a,b,_,d in (group(n,32,**k) for _ in range(B))])]
    se=lambda x:f'{100*x.mean():.3f}% (+-{196*x.std()/len(x)**.5:.3f})'
    a,b,d=run_();m=group(20000,32)[2];print(f'{B*n:,} groups of 32 typical lines, margin {100*m:.1f}%\nno extra stop: summed figures missed {se(a)}, group figure {se(b)}')
    for f,l in (((0,11),'battery stops 20:45'),((1,11),'towers and coolers stop 20:45'),((1,4),'towers and coolers stop 19:00')):
        a,b,d=run_(force=f);print(f'{l}: summed figures missed {se(a)}, group figure {se(b)}, so {a.mean()/b.mean():.0f} times fewer')
    q=.05*.5*.5;t=1-sum(comb(63,i)*q**i*(1-q)**(63-i) for i in range(4));print(f'By counting: chance of 4 or more of the other 63 machines also stopping before 21:00 = {100*t:.3f}%. Fewer than that can never break the figure.')
    print('\nIf the real odds differ from what the margin assumes (one more machine always stopping at 20:45):')
    from math import inf
    def need(odds,N=32):                                                # folder 33's formula with the right odds
        q=odds/4;n_=2*N-1;c=0
        for k in range(n_):
            c+=comb(n_,k)*q**k*(1-q)**(n_-k)
            if 1-c<=.01:return k+1
    for o in (.05,.1,.2,.4):
        x=run_(odds=o,force=(1,11));k=need(o);y=run_(odds=o,force=(1,11),k=k);mm=group(20000,32,odds=o,k=k)[2];print(f'  failures {o/.05:.0f} times as common: missed {se(x[1])} with the margin as it is; {se(y[1])} once the margin is reset ({k} machines, {100*mm:.0f}%)')
    x=run_(common=.01,force=(1,11));print(f'  half of all batteries stop together on 1 evening in 100: missed {se(x[1])}')

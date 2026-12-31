"""python -B audit.py   Part A with the simulator: separate groups, fair comparison, ranges, energy check. Folder 33's rule and formula, imported unchanged."""
import sys;sys.argv=['x','x']
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent/'33 Promise together'))
from pool import *
HERE=Path(__file__).resolve().parent
DR=range(4000,4320);BL=[DR[i:i+20] for i in range(0,320,20)];K1=kbad(32)+1
def collect(ks,q,t):
    """{line: arrays [draw, evening, ...]} of the later evenings: figure, reported shortfall, state of the machines, and power in 8 quarters for old and new rule under 9 cases"""
    o={k:[] for k in ks};m=sel(ks,'final');worst=-9e9
    for W in BL:
        r=run([(p,par(**f)) for p in ('shortage','group') for f in FA],W,ks,*q)
        n={k:r[k][9:].copy() for k in ks};short(n,ks,W,True,0)
        for k in ks:
            st=np.stack([X.setup(k,w)[4][m[k]] for w in W]);assert np.array_equal(r[k][0][:,m[k],1],r[k][9][:,m[k],1])      # both rules give the same figure
            works=np.stack([(st[...,0]>0)&(st[...,8]>12),(st[...,3]>0)&(st[...,11]>12)],-1)
            o[k].append((r[k][0][:,m[k],1].astype('f4'),n[k][0][:,m[k],63].astype('f4'),works,r[k][:,:,m[k],32:40].astype('f4').transpose(1,2,0,3)))
            have=st[...,:4].sum(-1)+r[k][9][:,m[k],31]*4.6;worst=max(worst,float((r[k][9][:,m[k],32:40].sum(-1)/4-have).max()))
    return {k:[np.concatenate(x) for x in zip(*v)] for k,v in o.items()},worst
def evaluate(R,ks,seed=5):
    """One row per group: week, line count of the date, and for each of 9 cases the shortfall test of rules a-d."""
    g=np.random.default_rng(seed);by={};m=sel(ks,'final');out=[]
    for a,k in enumerate(ks):
        for i,d in enumerate(X.ALL[k]['day'][m[k]]):by.setdefault(int(d),[]).append((k,i))
    for d,v in sorted(by.items()):
        P=np.concatenate([R[k][0][:,i] for k,i in v]);S=np.concatenate([R[k][1][:,i] for k,i in v]);Wk=np.concatenate([R[k][2][:,i] for k,i in v]);Y=np.concatenate([R[k][3][:,i] for k,i in v])    # [320*lines, ...]
        j=g.permutation(len(P));G=len(P)//32
        for c in range(G):
            x=j[c*32:c*32+32];p=P[x].astype(float).sum();M=K1*S[x].max();row=[d//7,G]
            for f in range(9):
                y=Y[x].astype(float)
                if f:
                    dev=0 if f<=4 else 1;w=np.flatnonzero(Wk[x][:,dev]);h=w[0]           # the first line of the group whose machine works
                old,new=y[:,0].copy(),y[:,9].copy()
                if f:old[h],new[h]=y[h,f],y[h,9+f]
                a,b=old.sum(0).min(),new.sum(0).min();e=1e-3                             # single precision: 1 watt
                row+=[a<p-e,a<p-M-e,b<p-e,b<p-M-e]
            out.append(row+[M/p])
    return np.array(out,float)
def rate(E,col,B=4000,seed=7):
    """mean over dates (each date the same weight) with a 95% range over weeks"""
    w=1/E[:,1];wk,ix=np.unique(E[:,0],return_inverse=True);num=np.bincount(ix,w*E[:,col]);den=np.bincount(ix,w);g=np.random.default_rng(seed);j=g.integers(0,len(wk),(B,len(wk)));s=num[j].sum(1)/den[j].sum(1);return 100*num.sum()/den.sum(),*(100*np.quantile(s,[.025,.975]))
if __name__=='__main__':
    ok=[];keep={}
    for n,t in KITS:
        use(t)
        for tag,ks,q in PL:
            R,worst=collect(ks,q,t);E=evaluate(R,ks);z=len(E);f=lambda v:f'{v[0]:6.2f}% ({v[1]:.2f} to {v[2]:.2f})';alone=100*np.mean([(R[k][3][:,:,9+5+2].min(-1)<R[k][0]-1e-3)[R[k][2][...,1]].mean() for k in ks])
            print(f'\n{n}, {tag}: {z} separate groups on {len(np.unique(np.round(E[:,0]*1e3)))} weeks, margin {100*E[:,-1].mean():.1f}%. Most any line delivered beyond what its stores held: {worst:.6f} kWh')
            for l,i in (('(a) old rule, figures summed',0),('(b) old rule, new margin',1),('(c) new rule, no margin',2),('(d) new rule and margin',3)):
                w=max(range(1,9),key=lambda f_:rate(E,2+4*f_+i,2)[0]);v=rate(E,2+4*w+i);print(f'  {l:30} no extra stop {f(rate(E,2+i))} | one machine stops {f(v)}  worst case: {FA[w]}')
                if i==0:A=v
            D=v;nmiss=int(E[:,2+4*w+3].sum())
            up=max(D[2],100*(1-.05**(1/len(np.unique(E[:,0]))))) if nmiss==0 else D[2]
            ratio=A[0]/max(D[0],1e-9) if nmiss else float('inf');low=A[1]/up;ok.append(low);print(f'  misses counted in (d): {nmiss} of {z} groups. Fewer than (a) by {ratio:,.0f} times; cautious lower end {low:,.0f} times. One line alone with its towers and coolers stopped at 20:00 misses {alone:.1f}%',flush=True)
            keep[f'{n} {tag}']=dict(E=E)
    print(f'\nCLAIM "100 times fewer": lowest cautious value {min(ok):,.0f}: '+('ALLOWED' if min(ok)>100 else 'NOT ALLOWED'))
    np.savez_compressed(HERE/'audit_groups.npz',**{k.replace(' ','_'):v['E'] for k,v in keep.items()})

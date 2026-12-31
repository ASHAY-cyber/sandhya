"""python -B pool.py dev|final   Part 1: one figure for a group of lines."""
import sys;STG=sys.argv[1];sys.argv=['x']
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent/'32 Ideas tested'))
from base import *
HERE=Path(__file__).resolve().parent
Q=.0125;POOLS=40
FA=[{}]+[dict(trip=a,at=s) for a in (1,4) for s in (3,4,8,11)]
def groups(r,ks,sel_,least,N,g,pools=POOLS):
    """For each date: `pools` random groups of N (line, draw) pairs. Yields indices into a flat table."""
    by={}
    for a,k in enumerate(ks):
        for i in np.flatnonzero(sel_[k]):by.setdefault(int(X.ALL[k]['day'][i]),[]).append((a,i))
    D=r[ks[0]].shape[1]
    for d,v in sorted(by.items()):
        if len(v)<least:continue
        P=len(v)*D;j=np.stack([g.permutation(P)[:N] if P>=N else g.integers(0,P,N) for _ in range(pools)]);v=np.array(v);yield d,v[j//D,0],v[j//D,1],j%D
def table(r,ks,sel_,least,N,seed=1,hit=((),0),pools=POOLS):
    """miss % for runs hit=(run index, number of lines hit): those lines take their result from that run."""
    g=np.random.default_rng(seed);R=[r[k] for k in ks];off=[];o=[];pr=[];dl=[];full=[]
    for d,a,i,w in groups(r,ks,sel_,least,N,g,pools):
        z=np.empty((*a.shape,10))
        for k in np.unique(a):q=a==k;z[q]=np.c_[R[k][0,w[q],i[q],1],R[k][0,w[q],i[q],32:40],R[k][0,w[q],i[q],63]]
        run_,n=hit
        if n:
            for k in np.unique(a[:,:n]):q=a[:,:n]==k;y=z[:,:n];y[q,1:9]=R[k][run_,w[:,:n][q],i[:,:n][q],32:40];z[:,:n]=y
        P=np.maximum(0,z[...,0].sum(1)-(kbad(N)+1)*z[...,9].max(1));G=z[...,1:9].sum(1);full.append(z[...,0].sum(1).mean());o.append((G<P[:,None]-1e-6).any(1).mean());pr.append(P.mean());dl.append(np.minimum(G,P[:,None]).mean())
    return 100*np.mean(o),np.mean(pr)/N,np.mean(dl)/N,np.mean(G.mean(1)) if 0 else 100*(1-np.mean(pr)/np.mean(full))
def kbad(N):
    from math import comb
    n=2*N-1;c=0
    for k in range(n):
        c+=comb(n,k)*Q**k*(1-Q)**(n-k)
        if 1-c<=.01:return k
def short(r,ks,W,part,machines_max):
    """What each line reports: kW it would fall short by if its larger machine stopped (shortage mode), or that machine's full power (line mode). Written over column 63."""
    for k in ks:
        for a,w in enumerate(W):
            st=X.setup(k,w)[4];u=np.minimum(st[:,4:8],st[:,:4]/2);x=r[k][0,a];x[:,63]=np.clip(x[:,1]-(x[:,13]-u.max(1)+1.4*x[:,14]),0,u.max(1)) if part else np.minimum(machines_max,99)
F['group']=HERE/'controller/shortage'
if __name__=='__main__':
    W=range(3000,3032) if STG=='dev' else range(3400,3432);split='dev' if STG=='dev' else 'final';bad=[]
    for n,t in KITS:
        use(t)
        for tag,ks,q in PL:
            for mode in ('shortage','line'):
                pol='group' if mode=='shortage' else 'line';r=run([(pol,par(**f)) for f in FA],W,ks,*q);short(r,ks,W,mode=='shortage',55. if t else 80.);S={'all':sel(ks,split),'stressed':sel(ks,split,'stressed 19-21')};least=1
                own=[each([k for k in ks if s[k].any()],lambda k:100*r[k][0][:,s[k]][...,9].mean()/r[k][0][:,s[k]][...,12].mean()) for s in S.values()];one=max(each(ks,lambda k:100*r[k][j][:,S['all'][k]][...,9].mean()/r[k][j][:,S['all'][k]][...,12].mean()) for j in range(1,9));p=each(ks,lambda k:r[k][0][:,S['all'][k]][...,1].mean())
                given=each(ks,lambda k:r[k][0][:,S['all'][k]][...,32:40].mean());print(f'\n{n}, {tag}, {mode} mode. Delivered {given:.1f} kW. One line alone: promise {p:.1f} kW, missed {own[0]:.2f}% (stressed {own[1]:.2f}), with a machine stopped {one:.1f}%')
                for N in (2,4,8,16,24,32):
                    a=table(r,ks,S['all'],least,N);m=a[3]/100;s=table(r,ks,S['stressed'],least,N);x=[table(r,ks,S['all'],least,N,hit=(j,1))[0] for j in range(1,9)];xs=max(table(r,ks,S['stressed'],least,N,hit=(j,1))[0] for j in (1+int(np.argmax(x)),))
                    print(f'  {N:3} lines: margin {100*m:5.1f}%, {a[1]:6.1f} kW a line | missed {a[0]:5.2f}% (stressed {s[0]:5.2f}) | one more machine stops: {max(x):5.2f}% (stressed {xs:5.2f})',flush=True)
                    if N in (24,32):
                        for l,v,b in (('missed',a[0] if mode=='shortage' else s[0],1 if mode=='shortage' else 5),('one more stop',max(x) if mode=='shortage' else max(max(x),xs),1 if mode=='shortage' else 5),('margin',100*m,10)):
                            if v>b:bad.append(f'{n} {tag} {mode} {N} lines: {l} {v:.2f} (mark {b})')
                w=1+int(np.argmax(x));print('   32 lines, several machines stop at once, missed %: '+', '.join(f'{c} {table(r,ks,S["all"],least,32,hit=(w,c))[0]:.1f}' for c in (2,3,4,6))+f' | every battery at 19:00: {table(r,ks,S["all"],least,32,hit=(2,32))[0]:.0f}',flush=True)
    print('\nMARKS: '+('all passed' if not bad else 'FAILED\n  '+'\n  '.join(bad)))

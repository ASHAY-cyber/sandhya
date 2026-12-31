"""python -B sharing.py   Idea B, with perfect use in both cases (favours sharing, so it is an upper limit).
1 One 50 kW, 94 kWh battery on each of the six Bangladesh lines, on dates all six have. Need = real demand over each line's limit after 34 kW pumps rest, 18:00 to midnight. No other equipment.
2 The state-wide shortage of fair.py in Uttar Pradesh: a battery on a line that is switched off still helps the others."""
from base import *
from scipy.optimize import linprog
from scipy.sparse import lil_matrix
sys.path.insert(0,str(ROOT/'27 Demo'));import fair as Fa
def best(need,link,out=None):
    """need [6,24] kW. Most overload kWh that can be removed. Variables: own, export, import per line and quarter."""
    L,T=need.shape;n=L*T;ix=lambda b,l,t:b*n+l*T+t;c=np.r_[-np.ones(n)/4,np.zeros(n),-np.ones(n)/4];lk=np.full(L,float(link))
    if out is not None:lk[out]=0
    ub=np.r_[need.ravel().clip(0,50),np.repeat(np.minimum(lk,50),T),np.repeat(lk,T)];A=lil_matrix((2*n+L,3*n));b=np.zeros(2*n+L)
    for l in range(L):
        for t in range(T):
            i=l*T+t;A[i,ix(0,l,t)]=A[i,ix(1,l,t)]=1;b[i]=50;A[n+i,ix(0,l,t)]=A[n+i,ix(2,l,t)]=1;b[n+i]=need[l,t];A[2*n+l,ix(0,l,t)]=A[2*n+l,ix(1,l,t)]=.25
        b[2*n+l]=94
    Q=lil_matrix((T,3*n))
    for t in range(T):
        for l in range(L):Q[t,ix(2,l,t)]=1;Q[t,ix(1,l,t)]=-1
    s=linprog(c,A.tocsr(),b,Q.tocsr(),np.zeros(T),list(zip(np.zeros(3*n),ub)),method='highs');assert s.status==0,s.message;return -s.fun
if __name__=='__main__':
    X.R.D={k:X.ALL[k] for k in BD};days=sorted(set.intersection(*[set(X.ALL[k]['day'].tolist()) for k in BD]));N={}
    for k in BD:
        s=X.ALL[k];i=np.searchsorted(s['day'],days);N[k]=np.maximum(0,s['Z'][i]-X.R.setup(k,1600)['world']['cut'][i]*34/288-X.K.CH-s['C'])
    A=np.stack([N[k] for k in BD],1);hot=np.flatnonzero(A.sum((1,2))>1e-6);cnt=(A.max(2)>0).sum(1);final=np.isin(days,sorted(set.union(*[set(X.ALL[k]['day'][X.groups(X.ALL[k],'final')['all']].tolist()) for k in BD])))
    print(f'1. Six Bangladesh lines, {len(days)} shared dates, {len(hot)} with any overload. On those dates the number of lines over their limit together: '+', '.join(f'{j} lines {int((cnt[hot]==j).sum())}' for j in range(1,7)))
    tot=A.sum((1,2))/4;own=np.array([best(A[d],0) for d in hot]);print(f'   overload with no battery: {tot.sum():.0f} kWh in all. Separate batteries remove {own.sum():.0f}, leaving {tot.sum()-own.sum():.0f}')
    for lk in (25,50,100,1e4):
        v=np.array([best(A[d],lk) for d in hot]);o=np.array([best(A[d],lk,int(A[d].sum(1).argmax())) for d in hot]);left=tot.sum()-own.sum()
        print(f'   links {"without limit" if lk>999 else f"{lk} kW":13}: remove {v.sum():.0f} kWh, {100*(v.sum()/own.sum()-1):+.0f}% on separate batteries (later dates {100*(v[final[hot]].sum()/max(1e-9,own[final[hot]].sum())-1):+.0f}%); overload left {100*(tot.sum()-v.sum())/left-100:+.0f}% | link to the worst line lost: {100*(o.sum()/own.sum()-1):+.0f}%',flush=True)
    print('\n2. State-wide shortage, Uttar Pradesh, a quarter of usual load must go. Battery on a cut line: lost, as now, or still usable by the lines that stay on (upper limit)')
    F['shortage']=Z31/'shortage';S_=Fa.season
    def season(o1,o0,keep,seasons=150,need=.25):
        """fair.py's season; o1 rows with the battery, o0 without. With keep=1 the battery's part (o1-o0) of a cut line still counts."""
        days=sorted(o1);want=.98*need*Fa.K.LOAD*32;out=[]
        for s in range(seasons):
            g=np.random.default_rng([5,s]);dark=np.zeros(32)
            for d in g.choice(len(days),50):
                v,u=o1[days[d]],o0[days[d]];j=g.integers(0,len(v),32);Z=np.stack([v[a][1] for a in j]);B=np.stack([v[a][2] for a in j]);W_=np.stack([v[a][3] for a in j]);P=keep*np.maximum(0,B-np.stack([u[a][2] for a in j]));Pk=keep*np.maximum(0,W_-np.stack([u[a][3] for a in j]))
                for b in (0,4):
                    q0=4+b;order=np.lexsort((g.random(32),dark));kn=W_[:,q0:q0+4];pk=Pk[:,q0:q0+4];c=(np.cumsum((Z[:,q0-1:q0]-kn+pk)[order],0)+kn.sum(0)).min(1)
                    n=0 if kn.sum(0).min()>=want else int(np.argmax(c>=want))+1 if (c>=want).any() else 32
                    dark[order[:n]]+=1
                    for q in range(q0,q0+4):
                        while n<32 and Z[order[:n],q].sum()+P[order[:n],q].sum()+B[order[n:],q].sum()<want:dark[order[n]]+=(q0+4-q)/4;n+=1
            out.append(dark.mean())
        return np.mean(out)
    for n,a in (('full kit',(80,42)),('typical line',(55,4))):
        def R(b):
            old=Fa.setkit
            def sk(*z):old(*z);kit.SIZE[0]=34
            Fa.setkit=sk;o=Fa.rows(*a,b);Fa.setkit=old;return o
        o1,o0=R(1),R(0);z=[season(o1,o0,k) for k in (0,1)];print(f'   {n}: dark hours {S_(o1):.2f} from fair.py, {z[0]:.2f} here, {z[1]:.2f} if every battery is always usable ({z[1]-z[0]:+.2f})',flush=True)

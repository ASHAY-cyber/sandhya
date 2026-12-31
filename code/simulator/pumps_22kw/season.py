"""python -B season.py   Parts 3 and 4: dark hours. fair.py's season (50 two-hour shortages, 32 lines, 150 seasons) with 32 different draws a night, and four options:
group: the utility counts one figure for the lines that stay on, less the margin | update: that figure is renewed at 19:00 and 20:00 | bus: the battery sits at the substation, so it still counts when its line is off | streets: the utility cuts single streets, taken in turn, not whole lines."""
import sys;sys.argv=['x','x'];sys.path[:0]=['PROJECT/36 Judges/rerun','PROJECT/33 Promise together']
from pool import *
sys.path.insert(0,str(ROOT/'27 Demo'));import fair as Fa
N=32;W=range(3600,3632);LOAD=Fa.K.LOAD
def setk(t,h,b):Fa.setkit(t,h,b);kit.SIZE[0]=34*36/55
def rows(t,h,b,ks=UP,q=(2,1),least=1,pol='group'):
    setk(t,h,b);r=run([(pol,par())],W,ks,*q);short(r,ks,W,True,0);X.R.D={k:X.ALL[k] for k in ks};o={};win=np.zeros(24,bool);win[4:12]=1;start=X.IND if ks==UP else X.R.START
    for k in ks:
        d=X.ALL[k]['day'];cut=np.stack([X.R.setup(k,w)['world']['cut'] for w in W])*34*36/55/288*win;usual=cut.mean((0,1))
        for i in np.flatnonzero((d>=start)&np.isin(d.astype('datetime64[D]').astype('datetime64[M]').astype(int)%12,[3,4,5])):
            for w in range(len(W)):
                z=r[k][0,w,i];s=np.zeros(24);s[4:12]=z[32:40];up=np.zeros(24);up[4:8]=z[56]+.7*z[57];up[8:12]=z[58]+.7*z[59];o.setdefault(int(d[i]),[]).append((k,X.ALL[k]['Z'][i],s+cut[w,i],usual+win*z[1],usual+np.maximum(up,win*z[1]),z[63]))
    return {d:v for d,v in o.items() if len({x[0] for x in v})>=least}
def season(o,help=1,group=0,update=0,streets=0,bus=None,need=.25,seasons=150,extra=0):
    days=sorted(o);want=.98*need*LOAD*N;out=[]
    for s in range(seasons):
        g=np.random.default_rng([5,s]);dark=np.zeros(N);bad=0
        for d in g.choice(len(days),50):
            v=o[days[d]];j=g.permutation(len(v))[:N];x=[v[a] for a in j];Z=np.stack([a[1] for a in x]);B=help*np.stack([a[2] for a in x])+extra;kn=help*np.stack([a[4 if update else 3] for a in x])+extra;sh=help*np.array([a[5] for a in x])
            if bus:y=[bus[days[d]][a] for a in j];Pb=np.maximum(0,B-np.stack([a[2] for a in y]));Pk=np.maximum(0,kn-np.stack([a[4 if update else 3] for a in y]))
            else:Pb=Pk=np.full_like(B,extra)                       # `extra` sits at the substation: it stays when a line is off
            for b in (0,4):
                q0=4+b;Q4=slice(q0,q0+4);more=0
                if streets:
                    M=group*(kbad(N)+1)*sh.max();lack=want-(kn[:,Q4].sum(0).min()-M);n=int(np.clip(np.ceil(lack/(Z[:,q0-1].sum()/768)),0,768));dark+=n/768
                    for q in range(q0,q0+4):
                        while n<768 and n/768*Z[:,q].sum()+B[:,q].sum()<want:dark+=(q0+4-q)/4/768;n+=1;more=1
                else:
                    o_=np.lexsort((g.random(N),dark));K_=kn[:,Q4];c=(np.cumsum((Z[:,q0-1:q0]-K_+Pk[:,Q4])[o_],0)+K_.sum(0)).min(1)
                    M=np.array([group*(kbad(max(2,N-a-1))+1)*sh.max() for a in range(N)]) if group else 0
                    c=c-M;n=0 if K_.sum(0).min()-(group and (kbad(N)+1)*sh.max())>=want else int(np.argmax(c>=want))+1 if (c>=want).any() else N;dark[o_[:n]]+=1
                    for q in range(q0,q0+4):
                        while n<N and Z[o_[:n],q].sum()+Pb[o_[:n],q].sum()+B[o_[n:],q].sum()<want:dark[o_[n]]+=(q0+4-q)/4;n+=1;more=1
                bad+=more
        out.append((dark.mean(),bad))
    return np.mean(out,0)
if __name__=='__main__':
    KS=(('typical line',(55,4)),('full kit',(80,42)))
    for tag,a in (('Uttar Pradesh',()),('Bangladesh',(BD,(0,0),4))):
        D_={n:(rows(*k,1,*a),rows(*k,0,*a)) for n,k in KS};z=season(D_['typical line'][0],help=0);zs=season(D_['typical line'][0],help=0,streets=1)
        print(f'\n{tag}. Without Sandhya: {z[0]:.2f} dark hours cutting whole lines ({z[1]:.0f} late cuts), {zs[0]:.2f} cutting single streets ({zs[1]:.0f})')
        for n,(o,o0) in D_.items():
            base=season(o)
            for l,kw in (('as now: every line counted in full',{}),('one group figure',dict(group=1)),('group figure, renewed at 19:00 and 20:00',dict(group=1,update=1)),('group figure, battery at the substation',dict(group=1,bus=o0)),('group figure, streets in turn',dict(group=1,streets=1)),('group figure, streets in turn, renewed',dict(group=1,streets=1,update=1))):
                x=season(o,**kw) if kw else base;ref=zs[0] if 'streets' in kw else z[0];print(f'  {n:13}{l:44} {x[0]:6.2f} dark hours ({100*(1-x[0]/z[0]):4.1f}% less than today; {100*(1-x[0]/ref):4.1f}% less than the same cutting without Sandhya) | late cuts {x[1]:5.1f} of 100 hours',flush=True)

"""python -B topup.py dev|final   Idea A, a top-up told to the utility just before 19:00 and 20:00, in a state-wide shortage.
Update for an hour = the larger of the 17:45 promise and a x (what batteries, towers and coolers can hold evenly to 21:00) + b x (the same for packs)."""
import sys;STAGE=sys.argv[1];sys.argv=['x']
from base import *
import runpy
sys.path.insert(0,str(ROOT/'27 Demo'));import fair as Fa
AB=[(a,b) for a in (.8,.9,.95,1.) for b in (0.,.5,.6,.7,.8,.9)]
def update(z,a,b):return np.stack([np.maximum(z[...,1],a*z[...,c]+b*z[...,c+1]) for c in (56,58)],-1)      # hour 1, hour 2
def missed(z,u):h=z[...,32:40].reshape(*z.shape[:-1],2,4).min(-1);return (h<u-1e-6)
def table(W,split,AB):
    o={}
    for n,t in KITS:
        for tag,ks,q in PL:
            use(t);r=run([('shortage',par())],W,ks,*q);m=sel(ks,split);z={k:r[k][0][:,m[k]] for k in ks};st=sel(ks,split,'stressed 19-21');zs={k:r[k][0][:,st[k]] for k in ks}
            for ab in AB:
                f=lambda Z,g:each([k for k in ks if Z[k].size],lambda k:g(Z[k],update(Z[k],*ab)))
                o[n,tag,ab]=(f(z,lambda z,u:u.mean()),100*f(z,lambda z,u:missed(z,u).any(-1).mean()),100*f(z,lambda z,u:missed(z,u)[...,0].mean()),100*f(z,lambda z,u:missed(z,u)[...,1].mean()),100*f(zs,lambda z,u:missed(z,u).any(-1).mean()),f(z,lambda z,u:z[...,1].mean()),f(z,lambda z,u:z[...,32:40].mean()),100*f(z,lambda z,u:(z[...,2]<z[...,1]-1e-6).mean()))
    return o
def season(o,upd,seasons=150,need=.25,s0=4):
    """fair.py's season, copied, with one change: the utility's figure for the coming hour is the update when upd is on. Also counts the hours in which it had to cut more lines late."""
    N=32;K_=Fa.K;days=sorted(o);out=[];want=.98*need*K_.LOAD*N
    for s in range(seasons):
        g=np.random.default_rng([5,s]);dark=np.zeros(N);bad=0
        for d in g.choice(len(days),50):
            v=o[days[d]];x=[v[j] for j in g.integers(0,len(v),N)];Z=np.stack([a[1] for a in x]);B=np.stack([a[2] for a in x]);know=np.stack([a[4] if upd else a[3] for a in x])
            for b in (0,4):
                q0=s0+b;order=np.lexsort((g.random(N),dark));kn=know[:,q0:q0+4];c=(np.cumsum((Z[:,q0-1:q0]-kn)[order],0)+kn.sum(0)).min(1)
                n=0 if kn.sum(0).min()>=want else int(np.argmax(c>=want))+1 if (c>=want).any() else N
                dark[order[:n]]+=1;more=0
                for q in range(q0,q0+4):
                    while n<N and Z[order[:n],q].sum()+B[order[n:],q].sum()<want:dark[order[n]]+=(q0+4-q)/4;n+=1;more=1
                bad+=more
        out.append((dark.mean(),bad))
    return np.mean(out,0)
def rows(t,ab,ks,q,W,least):
    use(t);r=run([('shortage',par())],W,ks,*q);X.R.D={k:X.ALL[k] for k in ks};o={};win=np.zeros(24,bool);win[4:12]=1
    for k in ks:
        d=X.ALL[k]['day'];start=X.IND if ks==UP else X.R.START;cut=np.stack([X.R.setup(k,w)['world']['cut'] for w in W])*34/288*win;usual=cut.mean((0,1));u=update(r[k][0],*ab)
        for i in np.flatnonzero((d>=start)&np.isin(d.astype('datetime64[D]').astype('datetime64[M]').astype(int)%12,[3,4,5])):
            for w in range(len(W)):
                z=r[k][0,w,i];s=np.zeros(24);s[4:12]=z[32:40];v=np.zeros(24);v[4:8]=u[w,i,0];v[8:12]=u[w,i,1]
                o.setdefault(int(d[i]),[]).append((k,X.ALL[k]['Z'][i],s+cut[w,i],usual+win*z[1],usual+v))
    return {d:v for d,v in o.items() if len({x[0] for x in v})>=least}
if __name__=='__main__':
    if STAGE=='dev':
        o=table(range(200,212),'dev',AB);print('Earlier dates. For each a (stationary) and b (packs): average update kW | evenings with an update missed %, for the four cases; worst case')
        best=None
        for ab in AB:
            v=[o[n,tag,ab] for n,_ in KITS for tag,_,_ in PL];w=max(x[1] for x in v);kw=np.mean([x[0] for x in v]);ok=w<=4
            if ok and (best is None or kw>best[0]):best=(kw,ab)
            print(f'a {ab[0]:.2f} b {ab[1]:.1f} | '+' | '.join(f'{x[0]:6.1f} {x[1]:5.2f}%' for x in v)+f' | worst {w:.2f}%'+('  ok' if ok else ''),flush=True)
        x=[o[n,tag,AB[0]] for n,_ in KITS for tag,_,_ in PL];print('17:45 promise kW and missed %: '+' | '.join(f'{v[5]:.1f} {v[7]:.2f}%' for v in x)+'   delivered kW: '+' | '.join(f'{v[6]:.1f}' for v in x));print('CHOICE',best)
        (HERE/'topup_choice.txt').write_text(f'{best[1][0]} {best[1][1]}\n')
    else:
        ab=tuple(map(float,(HERE/'topup_choice.txt').read_text().split()));o=table(range(1600,1612),'final',[ab]);print(f'Later dates, a {ab[0]}, b {ab[1]}, draws 1600-1611')
        for n,_ in KITS:
            for tag,_,_ in PL:v=o[n,tag,ab];print(f'{n} {tag}: promise {v[5]:.1f} kW missed {v[7]:.2f}% | update {v[0]:.1f} kW, any missed {v[1]:.2f}% (first hour {v[2]:.2f}, second {v[3]:.2f}; stressed {v[4]:.2f}) | delivered {v[6]:.1f} kW')
        for n,t in KITS:
            for tag,ks,q in PL:
                R=rows(t,ab,ks,q,range(1600,1612),1 if tag=='UP' else 4);a,b=season(R,0),season(R,1);print(f'{n} {tag}: dark hours {a[0]:.2f} with the 17:45 promise only, {b[0]:.2f} with updates | hours a season with a late extra cut {a[1]:.1f}, {b[1]:.1f}',flush=True)

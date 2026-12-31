"""python -B margin.py dev|final   The cheap cure: promise a little less than the gauges show, still give everything."""
import sys;STAGE=sys.argv[1];sys.argv=['x']
from base import *
import runpy
MS=(1,.97,.95,.93,.9,.85);O='double offer(const Evening& E){'
def small(name,src,m):
    t=(Path(src)/'policy.hpp').read_text();i=t.rfind(O) if 'short' in name else t.find(O);d=VAR/name.replace(' ','_');d.mkdir(exist_ok=True)
    (d/'policy.hpp').write_text(t[:i]+f'double offer(const Evening& E){{return std::min(plain(E),{m}*E.firm+1.4*E.lent);}}\n    double plain(const Evening& E){{'+t[i+len(O):]);F[name]=d;return name
E_=(0,.05,.1)
def table(ms,W,split):
    o={}
    for n,t in KITS:
        use(t)
        for tag,ks,q in PL:
            for mode in ('line','shortage'):
                N=[(m,small(f'{mode} m{int(100*m)}',Z31/mode,m) if m<1 else mode) for m in ms];r=run([(p,par(**({'empty':e} if e else {}))) for _,p in N for e in E_],W,ks,*q);mm=sel(ks,split);ms_=sel(ks,split,'stressed 19-21')
                for a,(m,_) in enumerate(N):
                    for b,e in enumerate(E_):
                        j=a*len(E_)+b;g=lambda c,z=mm:each([k for k in ks if z[k].any()],lambda k:r[k][j][:,z[k]][...,c].mean())
                        o[n,tag,mode,m,e]=dict(miss=100*g(9)/g(12),stressed=100*g(9,ms_)/g(12,ms_),credit=g(0),promise=g(1),given=each(ks,lambda k:r[k][j][:,mm[k]][...,32:40].mean()),over=100*g(3),kwh=g(4))
    return o
def show(o,ms):
    for n,_ in KITS:
        for tag,_,_ in PL:
            for mode in ('line','shortage'):
                print(f'\n{n}, {tag}, {mode} mode')
                for m in ms:
                    v=[o[n,tag,mode,m,e] for e in E_];x=v[0];print(f'  m {m:<4} promise {x["promise"]:6.1f} credited {x["credit"]:6.1f} delivered {x["given"]:6.2f} over {x["over"]:6.3f}% {x["kwh"]:6.1f} kWh | missed (stressed): exact {x["miss"]:5.2f} ({x["stressed"]:5.2f}) | 5% high {v[1]["miss"]:6.2f} ({v[1]["stressed"]:6.2f}) | 10% high {v[2]["miss"]:6.2f} ({v[2]["stressed"]:6.2f})')
if __name__=='__main__':
    if STAGE=='dev':
        o=table(MS,range(200,212),'dev');show(o,MS)
        w=lambda modes,m:max(o[n,t,x,m,.05]['miss'] for n,_ in KITS for t,_,_ in PL for x in modes)
        for modes in (('line','shortage'),('shortage',),('line',)):print('worst missed % with gauges 5% high,',' and '.join(modes),{m:round(w(modes,m),2) for m in MS})
        both=[m for m in MS if w(('line','shortage'),m)<=4];one=[m for m in MS if w(('shortage',),m)<=4];print('CHOICE',both[0] if both else one[0] if one else 'none: no margin meets the mark')
    else:
        c=float((HERE/'margin_choice.txt').read_text());W=range(1700,1712);o=table((1,c),W,'final');show(o,(1,c));print()
        for mode in ('line','shortage'):
            P=[(n,t) for n,_ in KITS for t,_,_ in PL];a=max(o[n,t,mode,c,.05]['miss'] for n,t in P);b=max(100*abs(o[n,t,mode,c,0]['given']/o[n,t,mode,1,0]['given']-1) for n,t in P);d=min(100*(o[n,t,mode,c,0]['credit']/o[n,t,mode,1,0]['credit']-1) for n,t in P);print(f'{mode}: worst missed with gauges 5% high {a:.2f}% (mark under 5) | biggest change in delivered power {b:.2f}% (mark 0.5) | biggest fall in credited power {d:.2f}% (mark -1, line mode only)')

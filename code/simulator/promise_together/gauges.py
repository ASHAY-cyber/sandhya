"""python -B gauges.py dev|final   Part 2: wrong battery gauges in a group of 32 lines, with and without the estimator (controller/gauge.hpp). par[38] size of the error, par[48] 1 = each store its own, 2 = all read high, par[49] estimator on."""
import sys;STG2=sys.argv[1];sys.argv=['x','x']
from pool import *
G='"'+str(HERE/'controller/gauge.hpp')+'"'
packs.CT.extend([('extern "C" int simulate(','}\n#include '+G+'\nnamespace{\nextern "C" int simulate(') if 0 else ('Reader reader; // A','Gauge gauge;double gerr[4]={},merr[4]={};{unsigned long long s=(unsigned long long)(fabs(init[0])*1e9)+(unsigned long long)(cap*1000);for(int j=0;j<4;j++){auto u=[&]{s=s*6364136223846793005ULL+1442695040888963407ULL;return double(s>>33)/2147483648.*2-1;};u();double a=u();gerr[j]=par[48]==1?par[38]*a:par[48]==2?par[38]:0;merr[j]=par[48]>0?.01*u():0;}}\n    Reader reader; // A'),
 ('auto st=stores+i*12;','double st[12],real_[4];copy(stores+i*12,stores+i*12+12,st);const double size_[4]={94,94,94,TOW};auto shown=[&](int j,double x){x/=1-gerr[j];return par[48]>0?std::round(x/(.01*size_[j]))*.01*size_[j]:x;};for(int j=0;j<4;j++){real_[j]=st[j]*(1-gerr[j]);st[j]=shown(j,real_[j])*(par[49]>0?gauge.c[j]:1);}'),
 ('if(z==0)for(int j=0;j<4;j++)e[j]*=1-par[43];','if(z==0)for(int j=0;j<4;j++){e[j]=real_[j];gauge.start(j,shown(j,e[j]));}'),
 ('const double sh=j<4?1-par[43]:1;E.power[j]=min(pow[j],rate/(S-k)*e[j]/sh);E.energy[j]=e[j]/sh;','const double see_=j<4?shown(j,e[j])*(par[49]>0?gauge.c[j]:1):e[j];E.power[j]=min(pow[j],rate/(S-k)*see_);E.energy[j]=see_;'),
 ('for(int j=0;j<4;j++)e[j]-=out[j]*dt/S;','for(int j=0;j<4;j++){e[j]-=out[j]*dt/S;gauge.used(j,out[j]*dt/S*(1+merr[j]));}'),
 ('if(model)reader.finish(i);','for(int j=0;j<4;j++)gauge.night(j,shown(j,e[j]),size_[j],st[8+j]<24||par[40]==j+1);\n        if(model)reader.finish(i);')])
_h0=packs.CT[2][1] if 0 else None
for i,(a,b) in enumerate(packs.CT):
    if a=='extern "C" int simulate(':packs.CT[i]=(a,'#include '+G+'\n'+b)
CASES=[('exact gauges',0,0)]+[('each up to 10% wrong',.1,1),('all 5% high',.05,2),('all 10% high',.1,2)]
if __name__=='__main__':
    W=range(3100,3132) if STG2=='dev' else range(3500,3532);split='dev' if STG2=='dev' else 'final';worst=0
    BASE=list(packs.CT)
    for n,t in KITS:
        use(t);packs.CT[:]=[(a,b.replace('TOW','110.' if t else '160.')) for a,b in BASE]
        for tag,ks,q in PL:
            print(f'\n{n}, {tag}, shortage mode, 32 lines, missed %: normal evenings, and with one more machine stopping at 20:45')
            for l,a,kind in CASES:
                o=[]
                for est in (0,1):
                    P=[]
                    for f in ({},dict(trip=4,at=11)):p=np.r_[par(**f),0,0];p[38]=a;p[48]=kind;p[49]=est;P.append(p)
                    r=run([('group',p) for p in P],W,ks,*q);short(r,ks,W,True,0);S=sel(ks,split)
                    for k in ks:S[k]=S[k]&(np.arange(len(S[k]))>=15)
                    x=table(r,ks,S,1,32,pools=20);y=table(r,ks,S,1,32,hit=(1,1),pools=20);own=each(ks,lambda k:100*r[k][0][:,S[k]][...,9].mean()/r[k][0][:,S[k]][...,12].mean());gv=each(ks,lambda k:r[k][0][:,S[k]][...,32:40].mean())
                    o.append(f'{x[0]:6.2f} {y[0]:6.2f} (a line alone {own:5.1f}, figure {x[1]:5.1f} kW, delivered {gv:5.1f})')
                    if est and kind:worst=max(worst,x[0])
                print(f'  {l:22} as shown {o[0]} | corrected {o[1]}',flush=True)
    print(f'\nWorst with correction, normal evenings: {worst:.2f}% (mark under 1)')

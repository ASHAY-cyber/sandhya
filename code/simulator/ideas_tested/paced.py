"""python -B paced.py dev|final   The revised cure for shortage mode: the margin is in the promise and in the pace."""
import sys;WHICH=sys.argv[1];sys.argv=['x','x']
from margin import *
import margin
packs.CT.append(('E.power[j]=min(pow[j],rate/(S-k)*e[j]/sh);E.energy[j]=e[j]/sh;}','{double add=(par[38]>0&&j<4&&e[j]>0)?par[38]*st[j]/(1-par[38]):0;E.power[j]=min(pow[j],rate/(S-k)*(e[j]/sh+add));E.energy[j]=e[j]/sh+add;}}'))
packs.CT.append(('e[j]*=1-par[43];','e[j]*=(1-par[43])*(1-par[38]);'))
def paced(m):
    t=(Z31/'shortage/policy.hpp').read_text()
    a='double offer(const Evening& E){return std::max(E.refOffer,E.firm);}';assert t.count(a)==1
    t=t.replace(a,f'''static constexpr double M={m};       // share of what the gauges show that is promised, and spent at 19:00: gauges can read high (folder 32)
    int slot=-1,calls=0,last=1;                                              // readings in this quarter-hour and in the one before: tells the time left
    double offer(const Evening& E){{slot=-1;calls=0;last=1;return std::min(std::max(E.refOffer,E.firm),M*E.firm+1.4*E.lent);}}''')
    i=t.index('double want(const Evening& E,double){');j=t.index('double charge(')
    t=t[:i]+'''double want(const Evening& E,double){
        if(E.slot!=slot){if(calls)last=calls;calls=0;slot=E.slot;}
        double left=(12-E.slot-double(calls)/last)/4;calls++;             // hours to 21:00
        if(E.slot<4||E.slot>11)return 0;
        double share=std::min(1.,M+(1-M)*(E.slot-4)/7.),give=0;            // spend carefully first, everything by the last quarter-hour
        for(int j=0;j<5;j++)give+=std::min(E.power[j],(j<4?share:1.)*E.energy[j]/left);
        return std::max(E.pledge,give);}
    '''+t[j:]
    n=f'shortage paced{int(round(100*m))}'.replace('.','');d=VAR/n.replace(' ','_');d.mkdir(exist_ok=True);(d/'policy.hpp').write_text(t);F[n]=d;return n
PARS=[('exact',{}),('5% high',dict(empty=.05)),('5% of full',dict(off=.05)),('10% high',dict(empty=.1))]
def P_(k):
    p=par(**{a:b for a,b in k.items() if a!='off'});p[38]=k.get('off',0);return p
def table(names,W,split):
    o={}
    for n,t in KITS:
        use(t)
        for tag,ks,q in PL:
            r=run([(p,P_(k)) for p in names for _,k in PARS],W,ks,*q);mm=sel(ks,split);ms=sel(ks,split,'stressed 19-21')
            for a,p in enumerate(names):
                for b,(l,_) in enumerate(PARS):
                    j=a*len(PARS)+b;g=lambda c,z=mm:each([k for k in ks if z[k].any()],lambda k:r[k][j][:,z[k]][...,c].mean());o[n,tag,p,l]=dict(miss=100*g(9)/g(12),st=100*g(9,ms)/g(12,ms),promise=g(1),given=each(ks,lambda k:r[k][j][:,mm[k]][...,32:40].mean()),low=g(2),kwh=g(4))
    return o
def show(o,names):
    for n,_ in KITS:
        for tag,_,_ in PL:
            print(f'\n{n}, {tag}')
            for p in names:x=o[n,tag,p,'exact'];print(f'  {p:18} promise {x["promise"]:6.1f} delivered {x["given"]:6.2f} over-limit kWh {x["kwh"]:6.1f} | missed (stressed): '+' | '.join(f'{l} {o[n,tag,p,l]["miss"]:6.2f} ({o[n,tag,p,l]["st"]:6.2f})' for l,_ in PARS))
if __name__=='__main__':
    MS=(1,.97,.95,.93,.9,.87,.85)
    if WHICH=='dev':
        N={m:paced(m) for m in MS};names=['shortage']+list(N.values());o=table(names,range(200,212),'dev');show(o,names);w={m:max(o[n,t,p,'5% high']['miss'] for n,_ in KITS for t,_,_ in PL) for m,p in N.items()};print('\nworst missed % with gauges 5% high',{m:round(v,2) for m,v in w.items()});ok=[m for m in MS if w[m]<=4];print('CHOICE',ok[0] if ok else None)
        if ok:(HERE/'margin_choice.txt').write_text(f'{ok[0]}\n');d=HERE/'controller/shortage';d.mkdir(parents=True,exist_ok=True);(d/'policy.hpp').write_text((F[N[ok[0]]]/'policy.hpp').read_text())
    else:
        F['paced']=HERE/'controller/shortage';names=['shortage','paced'];o=table(names,range(1700,1712),'final');show(o,names);P=[(n,t) for n,_ in KITS for t,_,_ in PL]
        print(f"\nworst missed with gauges 5% high {max(o[n,t,'paced','5% high']['miss'] for n,t in P):.2f}% (mark under 5) | change in delivered power {min(100*(o[n,t,'paced','exact']['given']/o[n,t,'shortage','exact']['given']-1) for n,t in P):+.2f}% to {max(100*(o[n,t,'paced','exact']['given']/o[n,t,'shortage','exact']['given']-1) for n,t in P):+.2f}% (mark: no more than 0.5% lower)")

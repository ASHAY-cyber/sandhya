"""python -B faults.py   Idea D. One fault, then pairs, on every later evening (draws 1600-1611). A promise 'survives' if under 5% are missed and is 'broken' if over 50% are. Meter faults only touch line mode on the lines with a three-minute meter (Uttar Pradesh)."""
from base import *
O='double offer(const Evening& E){'
CURE='{double p=plain(E),big=0;for(int j=0;j<4;j++)big=std::max(big,std::min(E.power[j],E.energy[j]/2));return std::min(p,std::max(0.,E.firm-big)+1.4*E.lent);}'
def cured(name,src):                                            # promise no more than what is left without the largest store, packs counted at 1.4 of 2 kW
    t=(Path(src)/'policy.hpp').read_text();i=t.rfind(O) if name.startswith('short') else t.find(O);d=VAR/name.replace(' ','_');d.mkdir(exist_ok=True)
    (d/'policy.hpp').write_text(t[:i]+'double offer(const Evening& E)'+CURE+'\n    double plain(const Evening& E){'+t[i+len(O):]);F[name]=d
cured('line spare',Z31/'line');cured('shortage spare',Z31/'shortage')
S1=[('nothing',{}),('battery trips 18:45',dict(trip=1,at=3)),('battery trips 19:00',dict(trip=1,at=4)),('battery trips 20:00',dict(trip=1,at=8)),('battery trips 20:45',dict(trip=1,at=11)),
 ('towers+coolers trip 18:45',dict(trip=4,at=3)),('towers+coolers trip 20:00',dict(trip=4,at=8)),('towers+coolers trip 20:45',dict(trip=4,at=11)),('half the packs taken 19:00',dict(packs=.5)),('stores 10% emptier than shown',dict(empty=.1)),
 ('stores 5% emptier than shown',dict(empty=.05))]
S2=[('battery 20:45 + stores 5% emptier',dict(trip=1,at=11,empty=.05)),('half packs + stores 10% emptier',dict(packs=.5,empty=.1)),('half packs + battery 20:45',dict(packs=.5,trip=1,at=11)),('battery + towers 18:45',dict(trip=1,at=3,trip2=4))]
MET=[('meter 3 min late',dict(late=1)),('meter 15 min late',dict(late=5)),('meter frozen from 19:00',dict(frozen=20)),('meter drifts to +5 kW',dict(drift=5)),('meter drifts to -5 kW',dict(drift=-5)),('meter drifts to +20 kW',dict(drift=20)),('meter drifts to -20 kW',dict(drift=-20)),('meter 15 min late + half packs',dict(late=5,packs=.5))]
if __name__=='__main__':
    W=range(1600,1612)
    for n,t in KITS:
        use(t)
        for tag,ks,q in PL:
            for mode in ('line','shortage'):
                T=S1+S2+(MET if mode=='line' and tag=='UP' else []);P=[(p,par(**k)) for p in (mode,mode+' spare') for _,k in T];r=run(P,W,ks,*q);m=sel(ks,'final');ms=sel(ks,'final','stressed 19-21');L=len(T)
                def g(j,c,mm):kk=[k for k in ks if mm[k].any()];return each(kk,lambda k:r[k][j][:,mm[k]][...,c].mean())
                print(f'\n{n}, {tag}, {mode} mode: promise {g(0,1,m):.1f} kW now, {g(L,1,m):.1f} with one store held spare | delivered {g(0,0,m):.1f}, {g(L,0,m):.1f}\n{"":36}   missed %  stressed %   kW kept | over limit %  kWh | spare rule: missed %, stressed %')
                for j,(l,_) in enumerate(T):
                    mi=lambda j,mm:100*g(j,9,mm)/g(j,12,mm);a=mi(j,m);print(f'{l:36} {a:9.2f} {mi(j,ms):10.2f} {g(j,0,m):9.1f} | {100*g(j,3,m):8.2f} {g(j,4,m):8.1f} | {mi(L+j,m):8.2f} {mi(L+j,ms):8.2f}   {"BROKEN" if a>50 else "survives" if a<5 else "weak"}',flush=True)

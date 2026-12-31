"""python -B part1.py   Review 30's main result and energy bound, repeated with our own code. A 129.99 kW need from 18:00 to 19:00 (typical line 105) on one later evening in 40, moved through 10 positions, so the learned history stays almost clean. The meter reads 20 W high on those evenings and all others."""
from base import *
a='double offer(const Evening& E){broken=false;return E.i<10?E.refOffer:std::max(E.refOffer,least*std::min(E.kwMax,E.kwhMax/2));}'
SMALLER='double plainOffer(const Evening& E){return E.i<10?E.refOffer:std::max(E.refOffer,least*std::min(E.kwMax,E.kwhMax/2));}\n    double offer(const Evening& E){broken=false;double w=0;for(int k=4;k<12;k++)w=std::max(w,E.f[k]);double left=0;for(int j=0;j<4;j++)left+=std::max(0.,E.energy[j]-E.power[j])/2;return std::min(plainOffer(E),left+2*std::max(0.,E.lent-(16+9*std::clamp((w/E.cap-.8)/.2,0.,1.))));}'
if __name__=='__main__':
    policy('smaller promise',Z31/'line',(a,SMALLER));N=['folder 22','line','smaller promise'];P=[(n,par()) for n in N];W=range(1600,1612)
    for kn,t in KITS:
        kw=105 if t else 129.99
        for tag,ks,q in PL:
            use(t);o=run(P,W,ks,*q);m=sel(ks,'final');S={k:[] for k in ks}
            for z in range(10):
                hit={k:m[k]&(np.arange(len(m[k]))%40==4*z) for k in ks}
                def f(L,k,C,aux):
                    i=hit[k];L[i,:4]=C+kw;aux[i,1:21]=C+kw
                r=run(P,W,ks,*q,error=.02,loads=f)
                for k in ks:S[k].append(r[k][:,:,hit[k]])
            S={k:np.concatenate(v,2) for k,v in S.items()};s={k:m[k] for k in ks};print(f'\n{kn} {tag}: {kw} kW needed 18:00 to 19:00, {sum(v.shape[2] for v in S.values())} evenings x 12 draws')
            for j,n in enumerate(N):
                g=lambda R,c:each(ks,lambda k:R[k][j][...,c].mean());O={k:o[k][:,:,m[k]] for k in ks};A=100*g(O,9)/g(O,12);B=100*g(S,9)/g(S,12)
                print(f'  {n:16} ordinary: kW {g(O,0):6.1f} promise {g(O,1):6.1f} missed {A:5.2f}% over {100*g(O,3):6.3f}% | surge: kW {g(S,0):6.1f} promise {g(S,1):6.1f} missed {B:5.2f}% over {100*g(S,3):6.2f}% kWh {g(S,4):6.1f} | misses pass 5% if surges come on more than '+(f'{100*(5-A)/(B-A):.1f}% of evenings' if B>5 else '(never)'),flush=True)
            if not t:                              # the bound, from ordinary evenings only: stationary kWh at 18:00 and packs at 19:00 (surges cannot raise either)
                D=kw;st={k:np.stack([X.setup(k,w)[4][m[k]][:,:4].sum(1) for w in W]) for k in ks};G={k:o[k][1][:,m[k],31] for k in ks};base=each(ks,lambda k:((st[k]-D)/2+2*G[k]).mean());ref=each(ks,lambda k:S[k][0][...,4].mean());late=0
                for k in ks:
                    v=[];C=X.ALL[k]['C'];off=np.flatnonzero(m[k])
                    for i,w in enumerate(W):
                        x=X.setup(k,w);net=x[1][0][:,:24][m[k]];rt=x[4][m[k]];M=(rt[:,4:8,None]*(rt[:,8:12,None]>np.arange(24))).sum(1)+2*G[k][i][:,None];v.append(np.maximum(0,net-C-M)[:,4:].sum(1)/4)
                    late+=np.mean(v)/len(ks)
                simple=base+.505*ref+.05*D/2;top=simple-.5*late;need=each(ks,lambda k:o[k][0][:,m[k],0].mean())
                print(f'  bound: at most {top:.1f} kW ({simple:.1f} if the overload nobody can prevent after 19:00 is ignored, {late:.0f} kWh); required (folder 22 on ordinary evenings) {need:.1f} kW: {"confirmed, out of reach" if top<need else "not shown by this simpler bound"}',flush=True)

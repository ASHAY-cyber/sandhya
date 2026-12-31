"""python -B honest_season.py   Two checks of review 28 (folder 28), written independently of its scripts.
1. The 18:45 "final figure" that our documents described on 29 Dec was never in the code. Here it is worked out in the engine at 18:45, without changing what the stores do:
   nominal = max(17:45 promise, fixed stores for two hours + 2 kW for each spare pack), which is what our documents describe;
   careful = only packs already 90% charged, less the drivers' reserve, less 3 more (review 28's rule).
2. The season model behind 28.9, 24.0 and 21.0 chose the cuts with tonight's true demand and true delivery, averaged over four draws. Here the utility knows only:
   each line's load in the quarter-hour just before each hour (live meter), the usual resting-pump and charging figures, and the figure Sandhya sent.
   If a quarter-hour then falls short, more lines are cut for the rest of that hour. Each line-evening uses one draw. "Without Sandhya" follows the same rules.
Still invented: the shortages, pumps, equipment and drivers. Dates already seen. No setting was chosen from these results."""
import season_mode as SM
from season_mode import *
PUMP,CHG=62,1  # pump kW a line; 1 counts paused rickshaw charging as help
DR=range(1000,1012);N=32;NEED=.98*.25*K.LOAD*N;_c0=X.compile_
def comp0(folder,tmp,engine):
    s=Path(engine).read_text();a='if(t==47){';assert s.count(a)==1
    s=s.replace(a,'if(t==51){int full=0;for(double u:hub)full+=u>=.9*Full-1e-9;r[60]=max(offer,E.firm+2*lent);r[61]=max(offer,E.firm+2*max(0,min(lent,full-back[m])-3));}'+a)
    p=Path(tmp)/f"h{S['packs']}_{S['towers']}.cpp";p.write_text(s);return _c0(folder,tmp,p)
X.compile_=comp0
def rows(t,h):
    setkit(t,h,1);r=run([('shortage',[])],DR,UP,2,1);X.R.D={k:X.ALL[k] for k in UP};o={}
    print(f'\n{"FULL KIT" if h==42 else "TYPICAL LINE"}: figure sent, and how often any quarter-hour fell below it (all evenings, two sites weighted equally)')
    for c,n in ((1,'17:45 promise'),(60,'18:45 nominal'),(61,'18:45 careful')):
        q=[r[k][0][:,X.groups(X.ALL[k],'final')['all']].reshape(-1,64) for k in UP];print(f'  {n:15}{np.mean([z[:,c].mean() for z in q]):5.0f} kW, missed {100*np.mean([(z[:,32:40].min(1)<z[:,c]-1e-6).sum()/(z[:,c]>0).sum() for z in q]):5.1f}%',flush=True)
    for k in UP:
        d=X.ALL[k]['day'];cut=np.stack([X.R.setup(k,w)['world']['cut'][:,K.W] for w in DR])*PUMP/288;usual=cut.mean((0,1))+CHG*K.CH[K.W]
        for i in np.flatnonzero((d>=X.IND)&np.isin(d.astype('datetime64[D]').astype('datetime64[M]').astype(int)%12,[3,4,5])):
            for w in range(len(DR)):z=r[k][0,w,i];o.setdefault(int(d[i]),[]).append((X.ALL[k]['Z'][i][K.W],X.ALL[k]['Z'][i][[3,7]],z[32:40]+cut[w,i]+CHG*K.CH[K.W],usual,z[1],z[60],z[61]))
    return o
def season(o,rule,seasons=150):
    """rule: none, hindsight, exact, 1745, nominal, careful"""
    days=sorted(o);out=[]
    for s in range(seasons):
        g=np.random.default_rng([5,s]);dark=np.zeros(N);short=hrs=0;gap=0.
        for d in g.choice(len(days),50):
            x=[o[days[d]][j] for j in g.integers(0,len(o[days[d]]),N)];Z=np.stack([a[0] for a in x]);live=np.stack([a[1] for a in x]);B=np.stack([a[2] for a in x]);us=np.stack([a[3] for a in x])
            if rule=='none':B=B*0;know=B
            elif rule in('hindsight','exact'):know=B
            else:know=us+np.array([a[{'1745':4,'nominal':5,'careful':6}[rule]] for a in x])[:,None]
            for b in (0,1):
                h=slice(4*b,4*b+4);order=np.lexsort((g.random(N),dark));L=Z[:,h] if rule=='hindsight' else np.repeat(live[:,b:b+1],4,1)
                c=(np.cumsum((L-know[:,h])[order],0)+know[:,h].sum(0)).min(1);n=0 if know[:,h].sum(0).min()>=NEED else int(np.argmax(c>=NEED))+1 if (c>=NEED).any() else N
                dark[order[:n]]+=1;hrs+=1;bad=0
                for q in range(4*b,4*b+4):
                    relief=lambda n:Z[order[:n],q].sum()+B[order[n:],q].sum()
                    gap+=max(0,NEED-relief(n))/4
                    while relief(n)<NEED and n<N:dark[order[n]]+=(4*b+4-q)/4;n+=1;bad=1
                short+=bad
        out.append((dark.mean(),100*short/hrs))
    return np.mean(out,0)
if __name__=='__main__':
    for t,h in ((80,42),(55,4)):
        o=rows(t,h);print('  Season, a quarter of the load must go')
        for r,n in (('hindsight','as we published it: true demand and delivery known in advance'),('exact','live load; delivery known exactly in advance'),('1745','live load; counts on the 17:45 promise'),('nominal','live load; counts on the nominal 18:45 figure'),('careful','live load; counts on the careful 18:45 figure')):
            base=season({d:[(a[0],a[1],a[2]*0,a[3]*0,0,0,0) for a in v] for d,v in o.items()},'hindsight' if r=='hindsight' else 'none');v=season(o,r)
            print(f'  {n:62} {base[0]:.1f} to {v[0]:.1f} dark hours ({100*(1-v[0]/base[0]):.0f}% less) | hours needing extra cuts: {base[1]:.0f}% without, {v[1]:.0f}% with',flush=True)

"""python -B fair.py   Every state-wide shortage and cost figure in the write-up, slides, demo and video. Replaces season_mode.py after review 28 and our self-audit (critique/SELF-AUDIT.md).
Main case, on purpose the cautious one:
- the utility knows only each line's live load just before each hour, the usual relief from resting pumps, and the figure Sandhya promised at 17:45. If a quarter-hour falls short it cuts more lines for the rest of that hour. "Without Sandhya" follows the same rules;
- pumps: 22 kW a line. Bareilly's 2017 audit gives 34 kW of average use for all municipal pumps on a line's share of the city, but the design rests only pumps that fill tanks: 36 of the 55 tube wells in the city's own plan. 34 x 36/55 = 22, taking every well as equal. Until 31 December 2026 this file used all 34 kW, which the design itself rules out; a jury review found it (36 Judges). That case and full rated power are shown beside it;
- pausing rickshaw charging in the evening is not counted as help;
- each line-evening is one simulated draw (1000 to 1011), not an average of draws.
Still invented: shortages, equipment, drivers, when pumps run. On 123 of 142 evenings all 32 lines carry the same Bareilly record. Dates already seen; no setting was chosen from these results."""
from season_mode import *
DR=range(1000,1012);N=32;ALLP=34;TANK=36/55;MAINP=ALLP*TANK;RATED=62*TANK
def rows(t,h,b,pump=MAINP,chg=0,ks=UP,part='main',pol='shortage',least=1,stores=1):
    setkit(t,h,b);r=run([(pol,[])],DR,ks,*((2,1) if ks==UP else (0,0)),part=part);X.R.D={k:X.ALL[k] for k in ks};o={};start=X.IND if ks==UP else X.R.START;win=np.zeros(24,bool);win[4:12]=1
    for k in ks:
        d=X.ALL[k]['day'];cut=np.stack([X.R.setup(k,w)['world']['cut'] for w in DR])*pump/288*win;ch=chg*K.CH*win;usual=cut.mean((0,1))+ch
        for i in np.flatnonzero((d>=start)&np.isin(d.astype('datetime64[D]').astype('datetime64[M]').astype(int)%12,[3,4,5])):
            for w in range(len(DR)):
                z=r[k][0,w,i];s=np.zeros(24);s[4:12]=z[32:40]*stores;o.setdefault(int(d[i]),[]).append((k,X.ALL[k]['Z'][i],s+cut[w,i]+ch,usual+win*z[1]*stores))
    return {d:v for d,v in o.items() if len({x[0] for x in v})>=least}
def season(o,need=.25,help=1,share=1.,s0=4,seasons=150,keep=False):
    days=sorted(o);out=[];want=.98*need*K.LOAD*N;has=(np.arange(N)<round(share*N))[:,None]*help
    for s in range(seasons):
        g=np.random.default_rng([5,s]);dark=np.zeros(N);bad=0;mask=[];cum=[]
        for d in g.choice(len(days),50):
            v=o[days[d]];x=[v[j] for j in g.integers(0,len(v),N)];Z=np.stack([a[1] for a in x]);B=np.stack([a[2] for a in x])*has;know=np.stack([a[3] for a in x])*has
            for b in (0,4):
                q0=s0+b;order=np.lexsort((g.random(N),dark));kn=know[:,q0:q0+4];c=(np.cumsum((Z[:,q0-1:q0]-kn)[order],0)+kn.sum(0)).min(1)
                n=0 if kn.sum(0).min()>=want else int(np.argmax(c>=want))+1 if (c>=want).any() else N
                dark[order[:n]]+=1;more=0
                for q in range(q0,q0+4):
                    while n<N and Z[order[:n],q].sum()+B[order[n:],q].sum()<want:dark[order[n]]+=(q0+4-q)/4;n+=1;more=1
                bad+=more
                if keep:mask.append(sum(1<<int(a) for a in order[:n]));cum.append(round(float(dark.mean()),3))
        out.append((dark.mean(),bad))
    a=np.mean(out,0);return (a[0],mask,cum) if keep else a[0]
out={}
def say(tag,o,**kw):
    a=season(o,help=0,**{k:v for k,v in kw.items() if k!='share'});b=season(o,**kw);h=np.mean([x[2][4:12].mean() for v in o.values() for x in v]);out[tag]=dict(help=h,without=a,dark=b,less=100*(1-b/a));print(f'{tag:46} help {h:3.0f} kW | {a:.1f} to {b:.1f} dark hours ({100*(1-b/a):.0f}% less)',flush=True);return a,b
if __name__=='__main__':
    full=rows(80,42,1);typ=rows(55,4,1);bare=rows(55,4,0);mid=rows(80,42,0);pumps=rows(80,42,1,stores=0)
    print('MAIN, a quarter of the usual load, tank-filling pumps at average use, 22 kW');say('typical line',typ);say('full kit',full);say('typical line, no battery',bare);say('step 1, pump timers',pumps);say('step 2, no battery',mid);say('low end',rows(30,4,1,MAINP/2));say('high end',rows(75,42,1,62));say('no pumps in the evening, typical line',rows(55,4,1,0));say('no pumps in the evening, full kit',rows(80,42,1,0))
    print('\nTANK-FILLING PUMPS AT FULL RATED POWER, 41 kW');t62=rows(55,4,1,RATED);f62=rows(80,42,1,RATED);p62=rows(80,42,1,RATED,stores=0);say('typical line, rated',t62);say('full kit, rated',f62);say('pump timers, rated',p62);say('full kit, rated, paused charging counted',rows(80,42,1,RATED,1))
    print('\nIF EVERY PUMP COULD REST, 34 kW (our figure until 31 December)');tA=rows(55,4,1,ALLP);say('typical line, all pumps',tA);say('full kit, all pumps',rows(80,42,1,ALLP));pA=rows(80,42,1,ALLP,stores=0);say('pump timers, all pumps',pA);pAR=rows(80,42,1,62,stores=0);say('pump timers, all pumps, rated',pAR)
    print('\nPLAIN SCHEDULE, NO AI');say('typical line, plain',rows(55,0,1,pol='plain'));say('full kit without packs, plain',rows(80,0,1,pol='plain'))
    print('\nDEPTH')
    for n in (.06,.1,.15,.35,.5):say(f'typical line, {n:.0%} must go',typ,need=n);say(f'full kit, {n:.0%} must go',full,need=n)
    print('\nLINES THAT JOIN')
    for n in (1,8,16):say(f'{n} of 32 lines, typical',typ,share=n/32);say(f'{n} of 32 lines, full',full,share=n/32)
    print('\nSTART OF THE SHORTAGE, machines act 19:00 to 21:00 as before')
    for s0,l in ((2,'18:30'),(6,'19:30'),(8,'20:00')):say(f'typical line from {l}',typ,s0=s0);say(f'full kit from {l}',full,s0=s0)
    print('\nOTHER DEMAND');say('Bangladesh, typical line',rows(55,4,1,ks=BD,least=4));say('Bangladesh, full kit',rows(80,42,1,ks=BD,least=4))
    with np.load(ROOT/'20 Indian evenings test/cache/demand.npz') as z,np.load(H/'tests/fixed.npz') as v:
        for k in UP:s={n.split('|',2)[2]:z[n] for n in z.files if n.startswith(f'fixed|{k}|')};s.update({'AI|70':v[k+'fixed'],'Z':s['truth']*K.LOAD,'cut':X.IND,'set':'india'});s['C']=np.quantile(s['Z'][s['day']<X.IND].max(1),.8);X.ALL[k]=s
    for n,a in (('typical line',(55,4,1)),('full kit',(80,42,1))):
        o=rows(*a,part='fixed');m=np.mean([x[1][4:12].mean() for v in o.values() for x in v]);say(f'one fixed scale, {n}',o,need=.25*m/K.LOAD)
    X.ALL.update(MAIN)
    print('\nCOST, 60 evenings a year. Battery: the same yearly money, always available, no charging or losses counted')
    base=lambda y,p,n=.25:season(typ,need=n-y/p/K.LOAD,help=0) if n>y/p/K.LOAD else 0.
    for n,a,o in (('step 1, pump timers',(1,0,0,0),pumps),('step 2, no battery',(1,80,42,0),mid),('step 3, full kit',(1,80,42,1),full),('typical line, no battery',(1,55,4,0),bare),('typical line',(1,55,4,1),typ),('pump timers, rated',(1,0,0,0),p62),('pump timers, all pumps',(1,0,0,0),pA),('pump timers, all pumps, rated',(1,0,0,0),pAR)):
        buy,y=cost(*a);h=np.mean([x[2][4:12].mean() for v in o.values() for x in v]);e=out['cost '+n]=dict(buy=buy/L,month=y/4800/12,perkW=y/h,unsub=base(y,4644),sub=base(y,2616),year=y/4800);e['perHour']=e['year']/(out['typical line']['without']-season(o));print(f"{n:30} buy INR {buy/L:.1f} lakh | INR {y/4800/12:.1f} a home a month, {y/4800:.0f} a year, {e['perHour']:.0f} for each dark hour avoided | INR {y/h:,.0f} per kW a year | battery without support {e['unsub']:.1f}, with {e['sub']:.1f}",flush=True)
    for n in (.06,.1):
        for t,a in (('step 1, pump timers',(1,0,0,0)),('typical line',(1,55,4,1)),('full kit',(1,80,42,1))):y=cost(*a)[1];e=out[f'cost {t}, {n:.0%}']=dict(unsub=base(y,4644,n),sub=base(y,2616,n));print(f"at {n:.0%}: {t}'s money on a battery leaves {e['unsub']:.1f} without support, {e['sub']:.1f} with",flush=True)
    for n,a in (('full kit',(1,80,42,1)),('typical line',(1,55,4,1))):out['month365 '+n]=cost(*a,365)[1]/4800/12;print(f"{n}, 365 evenings: INR {out['month365 '+n]:.0f} a home a month")
    y1=cost(1,0,0,0)[1]+ann(3e5,8)+.6e5;out['timers with meters']=dict(month=y1/57600,perkW=y1/out['step 1, pump timers']['help']);print(f"timers with a controller and meters: INR {y1/57600:.0f} a home, INR {out['timers with meters']['perkW']:,.0f} per kW")
    S1={}
    for n,o,h in (('today',typ,0),('typical',typ,1),('sandhya',full,1)):
        one,m,c=season(o,help=h,seasons=1,keep=True);S1[n]=dict(dark=m,cum=c,hours=one,mean=season(o,help=h));print(f"season 1, {n}: {one:.1f}, average of 150: {S1[n]['mean']:.1f}")
    (D/'data/season.json').write_text(json.dumps(S1,separators=(',',':')));(D/'data/fair.json').write_text(json.dumps(out,indent=1,default=float))

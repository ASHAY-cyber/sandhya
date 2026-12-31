"""python -B warning.py   Idea C. (i) does the 17:45 forecast already warn of a real early need? (ii) what would a warning system have to achieve? Real demand, no invented surge in (i)."""
from base import *
from part1 import SMALLER,a
import re
policy('smaller promise',Z31/'line',(a,SMALLER))
def need(k,W,q):return np.stack([(X.ALL[k]['Z'][q]-X.R.setup(k,w)['world']['cut'][q]*34/288-X.K.CH)[:,:4].mean(1)-X.ALL[k]['C'] for w in W])
def told(k,W,q):                                                 # the same hour as forecast at 17:45, net of the same resting pumps and chargers
    return np.stack([X.ALL[k]['AI|70'][q][:,:4].mean(1)*LOADK-(X.R.setup(k,w)['world']['cut'][q][:,:4].mean(1)*34/288+X.K.CH[:4].mean())-X.ALL[k]['C'] for w in W])
LOADK=X.K.LOAD;W=range(1600,1612);WD=range(200,212)
print('(i) REAL early need of 20 kW or more, averaged over 18:00 to 19:00. The warning: the 17:45 forecast for that hour, net, is above a cut-off (kW over the limit).')
print('Cut-off chosen on earlier dates: the most hits with false alarms on at most 5% of the other evenings')
for tag,ks,_ in PL:
    X.R.D={k:X.ALL[k] for k in ks};z={s:[(need(k,w,X.groups(X.ALL[k],s)['all'])>=20,told(k,w,X.groups(X.ALL[k],s)['all'])) for k in ks] for s,w in (('dev',WD),('final',W))}
    def rate(s,c):
        h=[t[n]>=c for n,t in z[s] if n.any()];return 100*np.mean([x.mean() for x in h]),100*np.mean([(t[~n]>=c).mean() for n,t in z[s]]),sum(int(n[0].sum()) for n,_ in z[s])
    best=max(((rate('dev',c)[0],c) for c in range(-600,601,20) if rate('dev',c)[1]<=5),default=None);c=best[1]
    for s in ('dev','final'):h,f,n=rate(s,c);print(f'  {tag} {"earlier" if s=="dev" else "later":8} cut-off {c:5d} kW: catches {h:5.1f}% of early needs ({n} line-evenings), false alarms {f:.2f}%')
    globals()['CUT_'+tag]=c
print('\nUsing that warning on real later evenings: smaller promise when warned, today\'s rule otherwise')
for n,t in KITS:
    use(t)
    for tag,ks,q in PL:
        r=run([('folder 22',par()),('line',par()),('smaller promise',par())],W,ks,*q);X.R.D={k:X.ALL[k] for k in ks};m=sel(ks,'final');c=globals()['CUT_'+tag];o=[]
        for g in ('all','stressed 19-21'):
            mm=sel(ks,'final',g);kk=[k for k in ks if mm[k].any()]
            def v(k,i):
                w=(told(k,W,mm[k])>=c)[...,None];A=r[k][1][:,mm[k]];B=r[k][2][:,mm[k]];return {0:r[k][0][:,mm[k]],1:A,2:np.where(w,B,A)}[i]
            for i,l in enumerate(('folder 22','today','with warning')):o.append(f'{l}: {each(kk,lambda k:v(k,i)[...,0].mean()):.2f} kW, missed {100*each(kk,lambda k:v(k,i)[...,9].mean())/each(kk,lambda k:v(k,i)[...,12].mean()):.2f}%')
        print(f'  {n} {tag} all: '+' | '.join(o[:3])+f'\n  {"":{len(n)+len(tag)+1}} stressed: '+' | '.join(o[3:]),flush=True)
print('\n(ii) An outside warning before 17:45 with hit rate s and false alarms f, when invented surges come on a share p of evenings. Figures from part1.txt.')
B={};cur=None
for l in open('part1.txt'):
    if re.match(r'(full kit|typical line) (UP|BD):',l):cur=l.split(':')[0];B[cur]={}
    elif 'ordinary: kW' in l:
        x=[float(i) for i in re.findall(r'kW\s+([\d.]+) promise\s+[\d.]+ missed\s+([\d.]+)%',l) for i in i];B[cur][l[2:18].strip()]=x        # ordinary kW, miss, surge kW, miss
for c,v in B.items():
    A,S,R=v['line'],v['smaller promise'],v['folder 22']
    print(f'  {c}: smallest hit rate s that keeps misses under 5% and power no lower than folder 22 on the same evenings')
    for p in (.02,.05,.1,.2):
        o=[]
        for f in (0,.02,.05,.1):
            ok=[s for s in np.arange(0,1.001,.05) if p*(s*S[3]+(1-s)*A[3])+(1-p)*(f*S[1]+(1-f)*A[1])<5 and p*(s*S[2]+(1-s)*A[2])+(1-p)*(f*S[0]+(1-f)*A[0])>=p*R[2]+(1-p)*R[0]]
            o.append(f'f {f:.0%}: '+(f'{min(ok):.0%}' if ok else 'none'))
        print(f'     surges on {p:.0%} of evenings | '+' | '.join(o))

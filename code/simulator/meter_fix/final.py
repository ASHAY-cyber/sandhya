"""python -B final.py PART   Run once, with the frozen controller (frozen/policy.hpp), on later dates. See PLAN.md.
PART 0-7: fault marks, invented surges on later evenings, draws 1400-1403. PART 8, 9: ordinary marks, full kit; 10, 11: typical line; draws 1400-1411. PART 12: the evening folder 28 found. 'sum' writes the table."""
import sys;_p=sys.argv[1];sys.argv=['x','0']
import practise3 as Q
from practise3 import *
PART=_p                                                      # practise3 has its own PART
F['third']=D/'frozen';NM=['folder 22','folder 26','new controller']
def three(s=0,t=0):return [(n,meter((),s,t)) for n in ('folder 22','ours','third')]
def part(p):
    if p<8:
        Q.M.update({k:np.isin(np.arange(len(X.ALL[k]['day'])),np.where(X.groups(X.ALL[k],'final')['all'])[0][3::10]) for k in UP});return Q.fault(p,three,range(1400,1404))
    if p<12:
        use(p>9);ks,q=((UP,(2,1)),(BD,(0,0)))[p%2];r=run(three(),range(1400,1412),ks,*q);return score(r,ks,'final'),score(r,ks,'final','all'),[[]]+failed(r,ks,'final')
    use();o={};i=int(np.where(X.ALL['f7']['day']==int(np.datetime64('2020-04-29','D').astype(int)))[0][0]);Q.M['f7'][:]=False;Q.M['f7'][i]=True
    for e in (0,.02,.1,1,5):
        for s,t in PAT if e else ((0,0),):
            r=run(three(s,t),range(200,212),['f7'],2,1,error=e,loads=Q.at(129.99,0,4));o[e,s,t]=[(r['f7'][j][:,i,4].max(),r['f7'][j][:,i,4].mean(),r['f7'][j][:,i,9].mean()) for j in range(3)]
    return o
if __name__=='__main__':
    if PART!='sum':pickle.dump(part(int(PART)),open(TMP/f'final{PART}.pkl','wb'));sys.exit()
    get=lambda p:pickle.load(open(TMP/f'final{p}.pkl','rb'));print('Later dates, frozen controller, run once. These dates were studied before: a check, not a blind test.\nTHE EVENING FOLDER 28 FOUND: Bareilly record, 29 April 2020, 129.99 kW needed from 18:00 to 19:00, 12 draws. kWh over the limit: worst run, average | promises missed')
    for (e,s,t),v in get(12).items():print(f'meter wrong by {e*1000:.0f} W, {("one way","low then high","random")[s]}{", running total too" if t else ""}'.ljust(60)+' | '.join(f'{n} {a:.2f} {b:.2f} {100*c:.0f}%' for n,(a,b,c) in zip(NM,v)))
    ok=True
    for p in range(8):
        w,l=get(p);a,b=WIN[p%4];print(f'\n{"TYPICAL LINE" if p>3 else "FULL KIT"}, surge {18+a//4}:00 to {18+b//4}:00, extra kWh over the limit | 20 W: worst run, worst average | 5 kW: worst average, worst run | perfect meter, above folder 22')
        for j,n in enumerate(NM):g=w[0,j]<=1 and w[2,j]<=5;ok&=g or j<2;print(f'{n:18}{w[0,j]:8.2f}{w[1,j]:8.2f} |{w[2,j]:8.2f}{w[3,j]:8.2f} |{w[4,j]:8.2f}  {"passes" if g else "FAILS"}  {l[j]}')
    for p in range(8,12):
        s,al,bad=get(p);print(f'\nORDINARY {("UP","BD")[p%2]}, {"typical line" if p>9 else "full kit"}, draws 1400-1411 | stressed: missed% kW over% kWh owed +10kWh% | all: missed% over%')
        for j,(n,x,y,b) in enumerate(zip(NM,s,al,bad)):ok&=j<2 or not b;print(f'{n:18}{x[2]:7.2f}{x[0]:8.2f}{x[3]:8.2f}{x[4]:9.2f}{x[5]:7.2f}{x[7]:7.2f} |{y[2]:7.2f}{y[3]:9.3f}  {"; ".join(b) or "passes"}')
    print('\nEVERY MARK PASSED' if ok else '\nNOT EVERY MARK PASSED')

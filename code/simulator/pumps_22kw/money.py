"""python -B money.py   Part 4: the same money. Arithmetic on assumed prices, with season.py's shortages. Prices as in fair.py and 21 Project plan/cost.py; those marked * are new guesses."""
import sys;sys.argv=['x','x'];sys.path[:0]=['PROJECT/36 Judges/rerun','PROJECT/33 Promise together']
from season import *
L_=1e5;H_=4800*12
ann=lambda c,y,r=.1:c*r/(1-(1+r)**-y)
CTRL=ann(3e5,8)+.6e5                                     # one controller, meters and link
SW=ann(24*25000,10)                                      # * a remote switch on each of 24 streets, INR 25,000 each, the same guess as the pump controls
A=Fa.cost
def share(kw,avail=1-.05*(.5+.25)):return kw*avail       # a battery is out on 5% of evenings; half known, half stop at a random time
def mix(o,add,streets,help=1):                           # add: grid battery kW a line at the substation, dispatched by us, counted less one spare 1-in-32 unit
    return season(o,help=help,group=1,streets=streets,extra=share(add)*31/32)[0]
if __name__=='__main__':
    T,F_,P0=rows(55,4,1),rows(80,42,1),rows(80,42,1)
    pumps={d:[(k,Z,None,None,None,0) for k,Z,*_ in v] for d,v in P0.items()}
    # pump timers only: help is the pumps' own part
    setk(80,42,1);X.R.D={k:X.ALL[k] for k in UP};win=np.zeros(24,bool);win[4:12]=1;cut={k:np.stack([X.R.setup(k,w)['world']['cut'] for w in W])*34*36/55/288*win for k in UP};ix={k:{int(d):i for i,d in enumerate(X.ALL[k]['day'])} for k in UP}
    for d,v in pumps.items():
        c={k:0 for k in UP};nv=[]
        for k,Z,*_ in v:w=c[k];c[k]+=1;s=cut[k][w,ix[k][d]];u=cut[k].mean((0,1));nv.append((k,Z,s,u,u,0.))
        pumps[d]=nv
    y={n:A(*a)[1] for n,a in (('timers',(1,0,0,0)),('typical',(1,55,4,1)),('full',(1,80,42,1)))};y['typical8']=y['typical']-CTRL*7/8;B=y['typical']
    def line(l,yr,dark,cap=''):print(f'{l:74} INR {yr/H_:5.1f} a home a month | {dark:5.2f} dark hours, {100*(1-dark/Z0):3.0f}% less | INR {yr/4800/max(Z0-dark,1e-9):4.0f} a year per dark hour avoided a year {cap}',flush=True)
    Z0=season(T,help=0)[0];print(f'Uttar Pradesh, a quarter of the load, 60 evenings a year paid for. Nothing: {Z0:.2f} dark hours. Grid battery INR 2,616 per kW a year with support, 4,644 without; 12% charging loss at INR 6.42 a unit, 60 evenings\n')
    loss=lambda kw:kw*2*60*6.42*.12/.88                  # energy lost in charging
    line('Typical line, whole lines cut (the submission)',y['typical'],season(T)[0]);line('Full kit, whole lines cut (the submission)',y['full'],season(F_)[0]);line('Pump timers alone',y['timers'],season(pumps)[0])
    line('Street switches alone, no Sandhya *',SW+CTRL,season(T,help=0,streets=1)[0]);line('Pump timers + street switches *',y['timers']+SW+CTRL,season(pumps,streets=1)[0])
    line('Typical line + street switches *',y['typical']+SW,mix(T,0,1));line('Full kit + street switches *',y['full']+SW,mix(F_,0,1))
    for tag,pr in (('with support',2616),('without support',4644)):
        print(f'\nThe typical line\'s money, INR {B/H_:.1f}, on a battery at the substation, {tag}')
        for l,o,help,st,fixed in (('all of it on the battery',T,0,0,CTRL/8),('switches, rest on the battery *',T,0,1,SW+CTRL/8),('timers + switches, rest on the battery *',pumps,1,1,y['timers']+SW+CTRL/8)):
            kw=(B-fixed)/(pr+loss(1));line(f'  {l}: {kw:.0f} kW a line',B,mix(o,kw,st,help))
        for goal in (.5,.9):                             # what would it cost to halve, or nearly end, the dark hours
            lo,hi=0,900
            for _ in range(9):
                x=(lo+hi)/2;lo,hi=(lo,x) if mix(pumps,x,1)<=(1-goal)*Z0 else (x,hi)
            line(f'  to remove {goal:.0%}: timers + switches + {hi:.0f} kW a line *',y['timers']+SW+CTRL/8+hi*(pr+loss(1)),mix(pumps,hi,1),f'| {hi*32/1000:.1f} MW for 32 lines')

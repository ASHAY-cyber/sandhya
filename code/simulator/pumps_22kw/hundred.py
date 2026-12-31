"""python -B hundred.py   Part B: 29.3 dark hours to 0.29. Grid batteries in 1 MW, 2 MWh blocks at the substations of 32 lines, each block with the same failure odds as our battery. Demand and shortages as in season.py and fair.py. Blocks chosen on seasons 0-149, checked on 150-299 and on harder shortages."""
import sys;sys.argv=['x','x']
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE),str(HERE.parents[1]/'33 Promise together')]
from money import *
HERE=Path(__file__).resolve().parent
def blocks(g,B):
    """kW known at 17:45, and kW in each of `h` hours' quarters. Out 5%: half known; half stop at a random quarter from 18:00 to midnight."""
    out=g.random(B)<.05;kn=g.random(B)<.5;st=np.where(out&~kn,g.integers(0,24,B),99);has=~(out&kn);return 1000.*has.sum(),1000.*np.array([(has&(st>q)).sum() for q in range(24)])
def play(o,B,help=1,streets=0,hours=2,need=lambda g:.25,ss=range(150),known_margin=True,timers_only=False):
    """dark hours a home. The utility plans on every block known to work less k spare ones, cuts more if that falls short."""
    days=sorted(o);out=[];tot=[]
    q_=.0125;k=0;c=0
    for i in range(B+1):
        c+=comb(B,i)*q_**i*(1-q_)**(B-i)
        if 1-c<=.01:k=i;break
    for s in ss:
        g=np.random.default_rng([5,s]);u=np.random.default_rng([77,s]);dark=np.zeros(32)
        for d in g.choice(len(days),50):
            v=o[days[d]];j=g.permutation(len(v))[:32];x=[v[a] for a in j];Z=np.stack([a[1] for a in x]);H=help*np.stack([a[2] for a in x]);K_=help*np.stack([a[3] for a in x]);want=.98*need(u)*LOAD*32;pl,real=blocks(u,B);pl=max(0,pl-1000*k)
            for b in range(0,4*hours,4):
                # a two-hour battery spread over a longer shortage gives proportionally less
                q0=4+b;f=min(1,2/hours);share_=1/24 if streets else 1.;n=0.;tops=int(32/share_)
                H2=H.copy();K2=K_.copy()
                if b>=8:H2[:,12:]=0;K2[:,12:]=0                          # our own stores are empty after two hours
                def cover(n,q,plan):
                    if streets:return n/tops*Z[:,q-(q-q0+1 if plan else 0)].sum()+(K2 if plan else H2)[:,q].sum()+f*(pl if plan else real[q])
                    m=int(n);return Z[od[:m],q-(q-q0+1 if plan else 0)].sum()+(K2 if plan else H2)[od[m:],q].sum()+f*(pl if plan else real[q])
                od=np.lexsort((g.random(32),dark));n=0
                while n<tops and min(cover(n,q,1) for q in range(q0,q0+4))<want:n+=1
                if streets:dark+=n/tops
                else:dark[od[:n]]+=1
                for q in range(q0,q0+4):
                    while n<tops and cover(n,q,0)<want:
                        if streets:dark+=(q0+4-q)/4/tops
                        else:dark[od[n]]+=(q0+4-q)/4
                        n+=1
        out.append(dark.mean())
    return np.array(out)
from math import comb
if __name__=='__main__':
    P=lambda x:f'{x.mean():6.3f}';setk(80,42,1);T=rows(55,4,1);P0=rows(80,42,1);X.R.D={k:X.ALL[k] for k in UP};win=np.zeros(24,bool);win[4:12]=1
    # pump timers alone: the pumps' own part, as in money.py
    cut={k:np.stack([X.R.setup(k,w)['world']['cut'] for w in W])*34*36/55/288*win for k in UP};ix={k:{int(d):i for i,d in enumerate(X.ALL[k]['day'])} for k in UP};tim={}
    for d,v in P0.items():
        c={k:0 for k in UP};nv=[]
        for k,Z,*_ in v:w=c[k];c[k]+=1;nv.append((k,Z,cut[k][w,ix[k][d]],cut[k][:,ix[k][d]].mean(0)*0+cut[k].mean((0,1))))
        tim[d]=nv
    z=play(T,0,help=0);z2=play(T,0,help=0,ss=range(150,300));print(f'Uttar Pradesh, 32 lines, 50 two-hour shortages. Nothing: {z.mean():.2f} dark hours (check seasons {z2.mean():.2f}; season.py gives 29.25)',flush=True)
    base={'nothing else':(T,0),'pump timers':(tim,1),'typical line kit':(T,1)};extra={'nothing else':0,'pump timers':A(1,0,0,0)[1],'typical line kit':A(1,55,4,1)[1]};loss=2*60*6.42*.12/.88
    hard=(('need 10 to 40%, average 25%',dict(need=lambda u:u.uniform(.1,.4))),('need 35% every time',dict(need=lambda u:.35)),('three-hour shortages',dict(hours=3)))
    for n,(o,h) in base.items():
        for st in (0,1):
            goal=z.mean()/100;B=next(b for b in range(8,41) if play(o,b,h,st,ss=range(0,150,10)).mean()<=4*goal and play(o,b,h,st).mean()<=goal)
            y=play(o,B,h,st);t=play(o,B,h,st,ss=range(150,300));yr=[extra[n]+st*(SW+CTRL)+CTRL/8+B*1000/32*(pr+loss) for pr in (2616,4644)]
            print(f'\n{n}, cutting {"streets" if st else "whole lines"}: {B} blocks ({B} MW, {2*B} MWh). Choice {P(y)}, check {P(t)} dark hours: {z2.mean()/max(t.mean(),1e-9):.0f} times fewer. INR {yr[0]/H_:.0f} a home a month with support, {yr[1]/H_:.0f} without',flush=True)
            for l,kw in hard:a=play(o,0,0,st*0,ss=range(150,300),**kw);b=play(o,B,h,st,ss=range(150,300),**kw);print(f'   {l:30} {a.mean():6.2f} to {b.mean():6.2f}: {a.mean()/max(b.mean(),1e-9):.0f} times fewer',flush=True)
    print('\nTOUGH DESIGN: 100 times on all three harder cases at once, check seasons',flush=True)
    Z_={l:play(T,0,0,0,ss=range(150,300),**kw).mean() for l,kw in hard}
    for n,st in (('pump timers',0),('pump timers',1),('typical line kit',1)):
        o,h=base[n];B=20
        for l,kw in hard:
            while play(o,B,h,st,ss=range(150,300,10),**kw).mean()>2*Z_[l]/100 or play(o,B,h,st,ss=range(150,300),**kw).mean()>Z_[l]/100:B+=1
            print(f'   {n}, {"streets" if st else "whole lines"}: {l} needs {B} MW',flush=True)
        yr=[extra[n]+st*(SW+CTRL)+CTRL/8+B*1000/32*(pr+loss) for pr in (2616,4644)];print(f'   -> {B} MW, {2*B} MWh for 32 lines, {1.536e5:.0f} homes. INR {yr[0]/H_:.0f} a home a month with support, {yr[1]/H_:.0f} without. Dark hours: '+', '.join(f'{Z_[l]:.1f} to {play(o,B,h,st,ss=range(150,300),**kw).mean():.2f}' for l,kw in hard),flush=True)

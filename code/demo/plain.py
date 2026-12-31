"""python -B plain.py   Our controller against a plain schedule with no AI (idea and first run: critique/round-3/rival.md).
The controller takes a safety margin of 45 kW off its AI promise. That was chosen for the full kit, whose stores are rated 214 kW (battery 50, towers and coolers 80, packs 84).
ONE repair, fixed before this run and not tuned: margin = 45 kW x rated stores / 214. Everything else in the frozen controller is unchanged. Help is power delivered, also above the promise. Dates already seen; no locked test.
Shortage mode (shortage/policy.hpp) has no settings: on an evening when the whole state is short, spend all spare stored energy evenly over the two hours."""
import ctypes;ctypes.CDLL(None).prctl(4,0,0,0,0)
import sys,json,runpy;from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'26 Second controller/tests'))
from lib import *
import kit
F['plain']=D/'plain';F['shortage']=D.parent/'31 Refused swaps fix/frozen/shortage';MO=runpy.run_path(str(D.parent/'31 Refused swaps fix/morning.py'));K=X.K;CH0=K.CH.copy();REF0=X.REF;pool=runpy.run_path(str(D.parent/'21 Project plan/impact.py'))['pool'];_s=X.setup;_c=X.compile_;S={};o={}
def setup(k,w,change=None):
    def c(s,k,w):
        a=s['world']['a'].astype(float);a[:,3]*=S['towers']/80;a[:,0]*=S['battery'];s['world']['a']=a
        if S['packs']<42:off=np.array(s['drivers'].off);off[...,round(64*S['packs']/42):]=True;s['drivers'].off=off
        if change:change(s,k,w)
    return _s(k,w,c)
def comp(folder,tmp,engine):
    t=Path(engine).read_text();t=MO['edit'](t) if MO['OLD'] in t else t;p=Path(tmp)/f"e{S['packs']}_{S['towers']}_{folder.name.replace(' ','')}.cpp";p.write_text(t.replace('H=42;',f"H={max(S['packs'],1)};").replace('{50,50,50,80,0}','{50,50,50,%d,0}'%S['towers']));return _c(folder,tmp,p)
X.setup=setup;X.compile_=comp;hot={}
for k in UP:d=X.ALL[k]['day'];hot[k]=np.flatnonzero((d>=X.IND)&np.isin(d.astype('datetime64[D]').astype('datetime64[M]').astype(int)%12,[3,4,5]))
def case(name,pol,p,t,h,b,margin):
    S.update(towers=t,packs=h,battery=b);K.CH[...]=CH0*h/42;kit.SIZE[0]=p;X.REF=(REF0[0],margin,*REF0[2:]);W=range(300,304);r=run([(pol,[])],W,UP,2,1);v={};a=[]
    for k in UP:
        X.R.D={j:X.ALL[j] for j in UP};c=np.mean([X.R.setup(k,w)['world']['cut'][:,K.W].mean(1) for w in W],0)*p/288
        for i in hot[k]:x=c[i]+K.CH[K.W].mean()+r[k][0,:,i,32:40].mean();a.append(x);v.setdefault(int(X.ALL[k]['day'][i]),[]).append((X.ALL[k]['Z'][i][K.W],x))
    z=pool({d:[(q,0.) for q,_ in x] for d,x in v.items()})[0];m=pool(v)[0];e=dict(help=np.mean(a),dark=m,less=100*(1-m/z));line=f'{name:34} margin {margin:2.0f} | help {np.mean(a):3.0f} kW, {m:.1f} dark hours ({100*(1-m/z):.0f}% less)'
    for tag,ks,q in (('UP',UP,(2,1)),('BD',BD,(0,0))):
        r=run([(pol,[])],range(1000,1012),ks,*q);sc=score(r,ks,'final')[0];al=score(r,ks,'final','all')[0];pr=np.mean([r[k][0][:,X.groups(X.ALL[k],'final')['all'],1].mean() for k in ks]);e[tag]=dict(promise=pr,missed=sc[2],missedAll=al[2],over=sc[3],energy=sc[4],owed=sc[5]);line+=f' | {tag} promise {pr:3.0f} kW, missed {al[2]:4.1f}% (stressed {sc[2]:4.1f}%), stressed over {sc[3]:3.0f}% by {sc[4]:3.0f} kWh'
    e['rows']={d:[[np.round(q,3).tolist(),float(x)] for q,x in y] for d,y in v.items()} if 'shortage mode' in name else None;o[name]=e;print(line);sys.stdout.flush();return v
if __name__=='__main__':
    for n,t,h,b in (('typical line',55,4,1),('typical line, no battery',55,4,0),('low end',30,4,1),('full kit',80,42,1)):
        p=32 if n=='low end' else 62
        case(n+', our controller','ours',p,t,h,b,45)
        if h<42:case(n+', margin to size','ours',p,t,h,b,45*(50*b+t+2*h)/214)
        case(n+', plain schedule','plain',p,t,0,b,45)
        case(n+', shortage mode','shortage',p,t,h,b,45)
    case('pumps only, plain schedule','plain',62,0,0,0,45);case('full kit, no battery, shortage mode','shortage',62,80,42,0,45);case('swapping at 5%, shortage mode','shortage',62,80,4,1,45)
    case('high end, our controller','ours',130,75,42,1,45);case('high end, shortage mode','shortage',130,75,42,1,45)
    (D/'data/plain.json').write_text(json.dumps(o,indent=1,default=float))

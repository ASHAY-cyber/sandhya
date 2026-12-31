"""python -B season_mode.py   Every state-wide shortage figure in the write-up, slides and demo.
On these evenings Sandhya runs in shortage mode (shortage/policy.hpp): all spare stored energy, spent evenly from 19:00 to 21:00. It has no settings. It was added after critic round 3 showed that the line controller, which saves energy for its own line, helped less in a state-wide shortage (plain.py). Dates already seen; no locked test.
Help is the power delivered in each quarter-hour (columns 32 to 39), not column 0, which stops counting at the promise.
Evenings, draws (300 to 303), shortage model (21 Project plan/impact.py) and costs (cost.py) are the same as in size.py, more.py and sizes.py."""
import plain as Pn
from plain import *
CO=runpy.run_path(str(D.parent/'21 Project plan/cost.py'));P=CO['P'];ann=CO['ann'];names=list(P);MAIN=dict(X.ALL);W=range(300,304);L=1e5;out={}
def setkit(t,h,b):S.update(towers=t,packs=h,battery=b);K.CH[...]=CH0*h/42;kit.SIZE[0]=62;X.REF=REF0
def sim(t,h,b,ks=UP,q=(2,1),part='main',pol='shortage'):
    """rows(pump kW, share) -> {day: [(load, help)]} for the hot months"""
    setkit(t,h,b);r=run([(pol,[])],W,ks,*q,part=part);X.R.D={k:X.ALL[k] for k in ks};c={};hot={};ch=K.CH.copy();Zs={k:X.ALL[k]['Z'].copy() for k in ks};ds={k:X.ALL[k]['day'].copy() for k in ks}
    for k in ks:
        d=ds[k];hot[k]=np.flatnonzero((d>=(X.IND if ks==UP else X.R.START))&np.isin(d.astype('datetime64[D]').astype('datetime64[M]').astype(int)%12,[3,4,5]));c[k]=np.mean([X.R.setup(k,w)['world']['cut'][:,K.W].mean(1) for w in W],0)/288
    def rows(p,least=1):
        v={}
        for k in ks:
            for i in hot[k]:v.setdefault(int(ds[k][i]),[]).append((Zs[k][i][K.W],r[k][0,:,i,32:40].mean()+p*c[k][i]+ch[K.W].mean()))
        return {d:x for d,x in v.items() if len(x)>=least}
    rows.r,rows.c,rows.ch,rows.hot,rows.Z,rows.d=r,c,ch,hot,Zs,ds;return rows
zero=lambda v:{d:[(z,0.) for z,_ in x] for d,x in v.items()};mean=lambda v:np.mean([h for x in v.values() for _,h in x])
def say(tag,v,need=.25,share=1.):
    a,b=pool(zero(v),need)[0],pool(v,need,share)[0];out[tag]=dict(help=mean(v),today=a,dark=b,less=100*(1-b/a));print(f'{tag:42} help {mean(v):3.0f} kW | {a:.1f} to {b:.1f} dark hours ({100*(1-b/a):.0f}% less)',flush=True);return b
def cost(pumps,t,h,b,n=60):
    hub=42*2*8000*h/42+1.5e5 if h else 0;s=bool(t or h or b);y=(ann(6e5,10) if pumps else 0)+(ann(4e5,8)+.2e5+2*t*n*12 if t else 0)+(ann(hub,8)+.05*hub+22*h/42*4.4*n*(12000/2500+6.42/.85) if h else 0)+(ann(3e5,8)+.6e5 if s else 0)+(P[names[4]][2] if b else 0)
    return 6e5*bool(pumps)+4e5*(t>0)+hub+3e5*s+13.31e5*b,y
if __name__=='__main__':
    full=sim(80,42,1);typ=sim(55,4,1);V=full(62);T=typ(62)
    print('SIZES, a quarter of the load');say('full kit',V);say('typical line',T);say('typical line, no battery',sim(55,4,0)(62));say('low end',sim(30,4,1)(32));say('high end',sim(75,42,1)(130));say('full kit, swapping at 5%',sim(80,4,1)(62));say('pump timers only',{d:[(z,62*0+0) for z,_ in x] for d,x in V.items()}) if 0 else None
    pu={d:[] for d in V}
    for k in UP:
        for i in full.hot[k]:pu[int(full.d[k][i])].append((full.Z[k][i][K.W],62*full.c[k][i]))
    mid=sim(80,42,0)(62);say('step 1, pump timers',pu);say('step 2, no battery',mid);say('step 3, full kit',V)
    print('\nPUMP SIZE, full kit')
    for p,n in ((288,'288 kW'),(144,'144 kW'),(62*36/55,'only pumps that fill tanks'),(34,'34 kW, yearly average'),(0,'no pumps run in the evening')):say(n,full(p))
    print('\nDEPTH')
    for n in (.06,.1,.15,.25,.35,.5):say(f'full kit, {n:.0%} must go',V,n);say(f'typical line, {n:.0%} must go',T,n)
    print('\nLINES THAT JOIN')
    for n in (1,8,16):say(f'{n} of 32 lines',V,.25,n/32)
    print('\nSTART OF THE SHORTAGE, stores from 19:00 to 21:00 as before, met in every quarter-hour')
    src=(D/'more.py').read_text();ns=dict(np=np,K=K);exec(src[src.index('def poolq'):src.index('def rowsq')],ns);poolq=ns['poolq']
    def rowsq(m,win,ours):
        v={}
        for k in UP:
            for i in m.hot[k]:
                h=np.zeros(8)
                for q in range(8):
                    j=win.start+q
                    if ours and 4<=j<12:h[q]=62*m.c[k][i]+m.ch[j]+m.r[k][0,:,i,32+j-4].mean()
                v.setdefault(int(m.d[k][i]),[]).append((m.Z[k][i][win],h))
        return v
    for s0,lab in ((4,'19:00'),(2,'18:30'),(6,'19:30'),(8,'20:00')):
        w=slice(s0,s0+8)
        for m,nm in ((full,'full kit'),(typ,'typical line')):a,b=poolq(rowsq(m,w,0)),poolq(rowsq(m,w,1));out[f'{nm} from {lab}']=[a,b];print(f'{nm} from {lab}: {a:.1f} to {b:.1f} ({100*(1-b/a):.0f}% less)',flush=True)
    print('\nOTHER DEMAND, full kit')
    with np.load(ROOT/'20 Indian evenings test/cache/demand.npz') as z,np.load(H/'tests/fixed.npz') as v:
        for k in UP:s={n.split('|',2)[2]:z[n] for n in z.files if n.startswith(f'fixed|{k}|')};s.update({'AI|70':v[k+'fixed'],'Z':s['truth']*K.LOAD,'cut':X.IND,'set':'india'});s['C']=np.quantile(s['Z'][s['day']<X.IND].max(1),.8);X.ALL[k]=s
    say('Uttar Pradesh, one fixed scale',sim(80,42,1,part='fixed')(62));X.ALL.update(MAIN)
    say('Bangladesh, full kit',sim(80,42,1,BD,(0,0))(62,4));say('Bangladesh, typical line',sim(55,4,1,BD,(0,0))(62,4))
    print('\nCOST, 60 evenings a year')
    for n,(p,t,h,b),v in (('step 1, pump timers',(1,0,0,0),pu),('step 2, no battery',(1,80,42,0),mid),('step 3, full kit',(1,80,42,1),V),('typical line',(1,55,4,1),T)):
        buy,y=cost(p,t,h,b);k=y/mean(v);out['cost '+n]=dict(buy=buy,yearly=y,perkW=k);print(f'{n:22} buy INR {buy/L:.1f} lakh | INR {y/L:.2f} lakh a year | INR {y/4800/12:.0f} a home a month | INR {k:,.0f} per kW a year')
        g=lambda price:pool({d:[(z,0.) for z,_ in x] for d,x in v.items()},.25-y/price/K.LOAD)[0]
        out['grid '+n]=[g(4644),g(2616)];print(f'     same yearly money on a grid battery: {g(4644):.1f} dark hours without support, {g(2616):.1f} with (no charging or line losses counted)',flush=True)
    for n in (60,365):y=cost(1,80,42,1,n)[1];print(f'full kit, {n} evenings: INR {y/4800/12:.0f} a home a month, INR {y/mean(V):,.0f} per kW')
    y1=cost(1,0,0,0)[1]+ann(3e5,8)+.6e5;print(f'step 1 with a controller and meters: INR {y1/4800/12:.0f} a home a month, INR {y1/mean(pu):,.0f} per kW')
    J=lambda v:{d:[[np.round(z,3).tolist(),float(h)] for z,h in x] for d,x in v.items()}
    (D/'data/season_rows.json').write_text(json.dumps(dict(sandhya=J(V),typical=J(T),large=J(full(288)))));(D/'data/season_mode.json').write_text(json.dumps(out,indent=1,default=float))

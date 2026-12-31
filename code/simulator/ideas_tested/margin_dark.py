"""python -B margin_dark.py   Dark hours with fair.py's own season, 17:45 promise with and without the chosen margin, new draws 1700-1711, exact gauges and gauges 5% high."""
import sys;sys.argv=['x','x']
from margin import *
sys.path.insert(0,str(ROOT/'27 Demo'));import fair as Fa,season_mode as SM
c=float((HERE/'margin_choice.txt').read_text());Fa.DR=range(1700,1712)
def rows(pol,t,ks,q,least,e):
    use(t);W=Fa.DR;r=run([(pol,par(**({'empty':e} if e else {})))],W,ks,*q);X.R.D={k:X.ALL[k] for k in ks};o={};win=np.zeros(24,bool);win[4:12]=1;start=X.IND if ks==UP else X.R.START
    for k in ks:
        d=X.ALL[k]['day'];cut=np.stack([X.R.setup(k,w)['world']['cut'] for w in W])*34/288*win;usual=cut.mean((0,1))
        for i in np.flatnonzero((d>=start)&np.isin(d.astype('datetime64[D]').astype('datetime64[M]').astype(int)%12,[3,4,5])):
            for w in range(len(W)):z=r[k][0,w,i];s=np.zeros(24);s[4:12]=z[32:40];o.setdefault(int(d[i]),[]).append((k,X.ALL[k]['Z'][i],s+cut[w,i],usual+win*z[1]))
    return {d:v for d,v in o.items() if len({x[0] for x in v})>=least}
if __name__=='__main__':
    F['shortage new']=HERE/'controller/shortage'
    for n,t in KITS:
        for tag,ks,q in PL:
            v=[]
            for e in (0,.05):
                for p in ('shortage','shortage new'):v.append(Fa.season(rows(p,t,ks,q,1 if tag=='UP' else 4,e)))
            print(f'{n} {tag}: dark hours {v[0]:.2f} now, {v[1]:.2f} with the margin ({v[1]-v[0]:+.2f}) | gauges 5% high: {v[2]:.2f}, {v[3]:.2f}',flush=True)

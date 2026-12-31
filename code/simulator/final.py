"""python -B final.py   The one run on later dates (PLAN.md). Refuses to run twice."""
import sys,hashlib;from pathlib import Path
H=Path(__file__).resolve().parent;OUT=H/'final.txt'
if OUT.exists():sys.exit('Already run.')
for l in (H/'FROZEN.sha256').read_text().splitlines():
    a,n=l.split('  ',1);assert hashlib.sha256((H/n).read_bytes()).hexdigest()==a,n
sys.path.insert(0,str(H/'tests'))
from lib import *
import lib,contextlib,io
T=io.StringIO();pol=[(n,[]) for n in ('folder 22','folder 24','folder 25','ours')];N=['folder 22','folder 24','folder 25','OURS'];W=range(1000,1012);keep={}
class Tee:
    def write(s,x):sys.__stdout__.write(x);T.write(x)
    def flush(s):sys.__stdout__.flush()
def table(t,r,ks):
    s=score(r,ks,'final');a=score(r,ks,'final','all');n=[sum(X.groups(X.ALL[k],'final')[g].sum() for k in ks) for g in ('stressed 19-21','all')]
    print(f'\n{t} | {n[0]} stressed of {n[1]}\n{"":12}{"stressed: miss%":>16}{"offer%":>8}{"kW":>8}{"over%":>9}{"exc":>9}{"owed":>7}{"zero%":>7}{"+10kWh%":>8}{"+50kW%":>8}{"ref%":>6} | {"all: miss%":>10}{"kW":>8}{"over%":>8}{"exc":>8}{"owed":>7}')
    for m,x,y in zip(N,s,a):print(f'{m:12}{x[2]:16.2f}{x[1]:8.2f}{x[0]:8.2f}{x[3]:9.2f}{x[4]:9.2f}{x[5]:7.2f}{x[6]:7.2f}{x[7]:8.2f}{x[8]:8.2f}{x[9]:6.2f} | {y[2]:10.2f}{y[0]:8.2f}{y[3]:8.3f}{y[4]:8.2f}{y[5]:7.2f}')
    if len(ks)>1:[print(f'   {m}: {"; ".join(b) or "passes everything"}') for m,b in zip(N[1:],failed(r,ks,'final'))]
def intervals(r,ks,g,B=10000):
    day=np.concatenate([X.ALL[k]['day'][X.groups(X.ALL[k],'final')[g]] for k in ks]);wk=np.unique((day+3)//7);c=np.vstack([np.ones(len(wk)),np.random.default_rng(791).multinomial(len(wk),np.ones(len(wk))/len(wk),B)]);z=0
    ok=np.ones(B+1,bool)
    for k in ks:
        q=X.groups(X.ALL[k],'final')[g]
        if not q.any():continue
        m=np.zeros((len(wk),4,5));n=np.zeros(len(wk));i=np.searchsorted(wk,(X.ALL[k]['day'][q]+3)//7);np.add.at(m,i,r[k][:,:,q].mean(1)[...,[9,12,3,4,46]].transpose(1,0,2));np.add.at(n,i,1);d=c@n;ok&=d>0;z=z+np.einsum('bw,wpm->bpm',c,m)/np.maximum(d,1)[:,None,None]
    z=z[ok]/len(ks);f=lambda x:'%.2f [%.2f, %.2f]'%(x[0],*np.percentile(x[1:],[2.5,97.5]))
    for j,n in enumerate(N):print(f'   {n:10} missed {f(100*z[:,j,0]/z[:,j,1])}'+('' if j==0 else f' | against folder 22: missed {f(100*z[:,j,0]/z[:,j,1]-100*z[:,0,0]/z[:,0,1])}, over {f(100*(z[:,j,2]-z[:,0,2]))}, excess kWh {f(z[:,j,3]-z[:,0,3])}, owed kWh {f(z[:,j,4]-z[:,0,4])}'))
with contextlib.redirect_stdout(Tee()):
    for t,ks,kn,st,er in (('MAIN VIEW, Uttar Pradesh, live 3-minute loop',UP,2,1,0),('MAIN VIEW, Bangladesh, true quarter mean',BD,0,0,0),('UP, true quarter mean',UP,0,0,0),('UP, frozen reading',UP,1,0,0),('UP, live loop without steering',UP,2,0,0),('UP, meter 1% high',UP,2,1,26),('UP, meter 1% low',UP,2,1,-26),('BD, reading a quarter-hour old',BD,1,0,0)):
        r=run(pol,W,ks,kn,st,error=er);table(t,r,ks)
        if t.startswith('MAIN'):
            for k in ks:table({'f7':'   Bareilly','f8':'   Mathura'}.get(k,'   line '+k),{k:r[k]},[k])
            for g in ('stressed 19-21','all'):print('\n95% intervals, whole weeks resampled,',g);intervals(r,ks,g)
            keep.update({k:v.astype('float32') for k,v in r.items()})
            if ks is UP:
                bad=[int(np.datetime64(f'2021-01-{d}','D').astype(int)) for d in (13,17,19,21,28)];M={k:X.groups(X.ALL[k],'final')['stressed 19-21']&~(np.isin(X.ALL[k]['day'],bad) if k=='f8' else False) for k in UP};s=score(r,UP,'final',mask=M);print('\nWithout the five known Mathura evenings, stressed missed %:',dict(zip(N,s[:,2].round(2))))
    with np.load(ROOT/'20 Indian evenings test/cache/demand.npz') as z,np.load(H/'tests/fixed.npz') as v:
        for k in UP:
            s={n.split('|',2)[2]:z[n] for n in z.files if n.startswith(f'fixed|{k}|')};assert (s['day']==v[k+'fixedday']).all();s.update({'AI|70':v[k+'fixed'],'Z':s['truth']*X.K.LOAD,'cut':X.IND,'set':'india'});s['C']=np.quantile(s['Z'][s['day']<X.IND].max(1),.8);X.ALL[k]=s
    for t,kn,st in (('UP, fixed-scale demand, live loop',2,1),('UP, fixed-scale demand, true quarter mean',0,0)):r=run(pol,W,UP,kn,st,part='fixed');table(t,r,UP)
OUT.write_text(T.getvalue());np.savez_compressed(H/'final.npz',**keep);OUT.chmod(0o444)

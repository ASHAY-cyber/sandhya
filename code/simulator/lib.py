"""Shared by every test here. Runs folder 22's AI, folder 24's controller, folder 25's prototype and ours on the same evenings, in our simulator (engine.cpp)."""
import ctypes;ctypes.CDLL(None).prctl(4,0,0,0,0)
import sys,os,tempfile;from pathlib import Path
H=Path(__file__).resolve().parents[1];ROOT=H.parent;P=ROOT/'24 Swarm on stressed evenings';_a=sys.argv[1:];sys.argv=['b'];sys.path.insert(0,str(P/'bench'));os.environ.setdefault('JOBS','4')
import numpy as np,bench as X
from concurrent.futures import ProcessPoolExecutor
READ=H/'tests/readings.npz'
F={'folder 22':P/'policies/reference','folder 24':P/'policies/final','folder 25':ROOT/'25 Controller fault audit/candidate','ours':H/'controller','variants':H/'tests/variants'};UP=['f7','f8'];BD=['f%d'%i for i in range(1,7)];SITES=(('UP',UP),('BD',BD))
def _job(t):
    k,w=t;s,(paths,m,reserve,late),drv,init,stores=X.setup(k,w);n=len(s['day']);v,mar,stop,dial,ceil=X.REF;out=[]
    if k in RD:
        x=RD[k]*X.K.LOAD;x=x-np.c_[(s['world']['cut']+X.K.CH)[:,:1],np.repeat(s['world']['cut']+X.K.CH,5,1)];q=x[:,1:].reshape(n,24,5);q+=(paths[:,:24]-q.mean(2))[...,None];aux=np.ascontiguousarray(x)
    else:                                       # Bangladesh has no 3-minute data: 'last reading' is the whole previous quarter-hour, which is harsher
        aux=np.zeros((n,121));aux[:,0]=paths[:,0];aux[:,1:]=np.repeat(paths[:,:24],5,1)
    if LOADS:paths=np.array(paths);LOADS(paths,k,s['C'],aux)
    for so,par in RUNS:
        r=np.zeros((n,64));e=X.lib(so)(v,mar,stop,reserve,1,n,2,dial,ceil,s['C'],np.ascontiguousarray(paths),drv,init,stores,m,late,np.ascontiguousarray(aux),121,par,r);assert not e and np.isfinite(r).all(),(e,k,w);out.append(r)
    return np.stack(out)
def run(pols,worlds,ks=UP+BD,know=0,steer=0,cushion=0,error=0,step=0,loads=None,part='main'):
    """pols: [(name, params)]. Returns {line: [policy, draw, evening, 64]}"""
    global RD,LOADS,RUNS;LOADS=loads
    with np.load(READ) as z:RD={k:z[k+part] for k in UP}
    X.R.D={k:X.ALL[k] for k in ks}
    with tempfile.TemporaryDirectory() as tmp:
        so={};RUNS=[]
        for n,p in pols:
            if n not in so:d=Path(tmp)/n.replace(' ','');d.mkdir();(d/'policy.hpp').write_bytes((F[n]/'policy.hpp').read_bytes());so[n]=str(X.compile_(d,tmp,H/'tests/engine.cpp'))
            q=np.zeros(50);q[:len(p)]=p;q[30:35]=know,steer,cushion,error,step;RUNS.append((so[n],q))
        J=[(k,w) for k in ks for w in worlds]
        with ProcessPoolExecutor(int(os.environ['JOBS'])) as x:res=list(x.map(_job,J))
    W=len(worlds);return {k:np.stack(res[j*W:j*W+W],1) for j,k in enumerate(ks)}
HEAD=['kW','offer%','miss%','over%','exc kWh','owed kWh','zero%','+10kWh%','+50kW%','refuse%','3min%','held kWh','edge%']
def score(res,ks,split,group='stressed 19-21',mask=None):
    a=[]
    for k in ks:
        q=mask[k] if mask else X.groups(X.ALL[k],split)[group]
        if not q.any():continue
        r=res[k][:,:,q];z=r[:1];o=r[...,12];a.append(np.stack([r[...,0],o,r[...,9],r[...,3],r[...,4],r[...,46],r[...,48]>0,r[...,4]-z[...,4]>10,r[...,41]-z[...,41]>50,r[...,6],r[...,7],r[...,43],r[...,49],r[...,45]>0],-1).mean((1,2)))
    a=np.array(a);ref=np.nanmean(a[...,9]/np.maximum(a[...,10],1e-9),0);m=a.mean(0)
    return np.c_[m[:,0],100*m[:,1],100*m[:,2]/m[:,1],100*m[:,3],m[:,4],m[:,5],100*m[:,6],100*m[:,7],100*m[:,8],100*ref,100*m[:,11],m[:,12],100*m[:,13]]
def show(title,t,names):
    print(f'\n{title}\n{"":30}'+''.join(f'{h:>9}' for h in HEAD));[print(f'{n:30}'+''.join(f'{x:9.2f}' for x in v)) for n,v in zip(names,t)];sys.stdout.flush()
def failed(res,ks,split):
    """Folder 24's RULES.md against folder 22 (run 0), plus this folder's extra marks. One list per policy."""
    t=X.table(res,ks,split);s=score(res,ks,split);a=score(res,ks,split,'all');out=[]
    for j in range(1,len(s)):
        bad=[n for n,ok in X.verdict(t,j) if not ok]
        if a[j,5]>a[0,5]+1e-9:bad.append('energy owed, all')
        if s[j,5]>s[0,5]+1e-9:bad.append('energy owed, stressed')
        if s[j,9]>.5:bad.append('refusals, stressed')
        out.append(bad)
    return out

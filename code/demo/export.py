"""python -B export.py [find]   Saves evenings for the demo from folder 26's simulator with folder 31's controller, every 3 minutes, into data/evenings.json. `find` lists candidate evenings.
The simulator is folder 26's, plus a recorder that only copies numbers out. Every saved evening is checked against the simulator's own scores."""
import ctypes;ctypes.CDLL(None).prctl(4,0,0,0,0)
import sys,json,tempfile;from pathlib import Path
D=Path(__file__).resolve().parent;A=sys.argv[1:];sys.path.insert(0,str(D.parent/'26 Second controller/tests'))
from lib import *
import lib,kit;kit.SIZE[0]=34*36/55    # pumps that fill tanks, at average use: 22 kW a line, as in fair.py
F['ours']=ROOT/'31 Refused swaps fix/frozen/line'     # line mode since 31 December: folder 29's controller, with one more pack kept back on small hubs
COL=['load','before','help','battery','partner','packs','charge','eBattery','ePartner','ePacks','heldPacks','over','overYet','why']
def recorder(tmp):
    s=(H/'tests/engine.cpp').read_text()
    def sub(a,b):
        nonlocal s;assert s.count(a)==1,a;s=s.replace(a,b)
    sub('extern "C" int simulate(','static double TR[120][14];static int WANT=-1;\nextern "C" void trace_day(int i){WANT=i;}\nextern "C" double* trace_get(){return &TR[0][0];}\nextern "C" int simulate(')
    sub('gotq+=got/S;chq+=c/S;','if(i==WANT&&S==5){double*q=TR[5*z+k];q[0]=T;q[1]=see;q[2]=got;q[3]=out[0]+out[1]+out[2];q[4]=out[3];q[5]=out[4];q[6]=c;q[7]=e[0]+e[1]+e[2];q[8]=e[3];double b=0;for(double a:hub)b+=a;q[9]=b;q[10]=count(held,held+H,true);q[11]=max(0.,T+c-got-cap);q[12]=r[3];q[13]=WHY;}\n                    gotq+=got/S;chq+=c/S;')
    p=tmp/'rec.cpp';p.write_text(s);return p
BREAK=('battery stops at 19:30','phone towers and coolers stop at 19:30','pumps cannot rest')
def tagged(n):
    """A copy of the controller that also notes which of its own rules decided. Notes only: the scores are checked to be unchanged."""
    s=(F[n]/'policy.hpp').read_text();s=s.replace('struct Policy {','static int WHY=0;\nstruct Policy {',1);assert 'static int WHY' in s
    if n!='ours':return s
    for a,b in (('return ref;              // the line will not need the stores later: keep going','{WHY=4;return ref;}'),
                ('if(E.overYet){for','WHY=!E.tight?6:7;if(E.overYet){for'),
                ('int s=E.slot;double need=E.load-E.cap,all=0;','WHY=1;int s=E.slot;double need=E.load-E.cap,all=0;'),
                ('double defend=Second::want(A,ref);if','double defend=Second::want(A,ref);const int plain=WHY;if'),
                ('return defend+std::min(1.,over/full)*(hold-defend);}','{double w=std::min(1.,over/full),d=w*(hold-defend);WHY=broken?(std::abs(d)>.5?(w<1?8:5):need>METER?9:plain):(need>all+METER&&w>0&&E.slot<11?(d<-.5?3:2):1);}\n        return defend+std::min(1.,over/full)*(hold-defend);}')):assert s.count(a)==1,a;s=s.replace(a,b)
    return s
def record(name,k,w,day,broken='000',par=()):
    """One evening of one controller. `broken` switches on the three failures in BREAK, for that evening only. The controller is not warned about the first two."""
    i=int(np.where(X.ALL[k]['day']==day)[0][0])
    def pumps(s,k,w):
        if broken[2]=='1':s['world']['cut'][i]=0
    s,(paths,m,reserve,late),drv,init,stores=X.setup(k,w,pumps);n=len(s['day']);cut=s['world']['cut'].copy();stores=np.ascontiguousarray(stores.copy())
    for b,j in ((0,8),(1,11)):
        if broken[b]=='1':stores[i,j]=min(stores[i,j],6)          # slot 6 starts at 19:30
    x=RD[k]*X.K.LOAD;off=cut+X.K.CH;x=x-np.c_[off[:,:1],np.repeat(off,5,1)];q=x[:,1:].reshape(n,24,5);q+=(paths[:,:24]-q.mean(2))[...,None];aux=np.ascontiguousarray(x)
    so=ctypes.CDLL(SO[name]);so.trace_get.restype=ctypes.POINTER(ctypes.c_double);so.trace_day(i);p=np.zeros(50);p[:len(par)]=par;p[30:32]=2,1;v,mar,stop,dial,ceil=X.REF;r=np.zeros((n,64))
    e=X.lib(SO[name])(v,mar,stop,reserve,1,n,2,dial,ceil,s['C'],paths,drv,init,stores,m,late,aux,121,p,r);assert not e
    t=np.ctypeslib.as_array(so.trace_get(),(120,14)).copy();r=r[i];g=t.reshape(24,5,14).mean(1);gross=x[i,1:]+np.repeat(off[i],5)
    ex=np.maximum(0,g[:,0]+g[:,6]-g[:,2]-s['C']);assert abs(ex.sum()/4-r[4])<1e-6 and bool((ex>1e-6).any())==bool(r[3]);w8=g[4:12,2];assert np.allclose(w8,r[32:40]) and abs(np.minimum(w8,r[1]).mean()-r[0])<1e-9 and (w8.min()<r[1]-1e-6)==bool(r[9])
    return dict(limit=s['C'],promise=r[1],missed=bool(r[9]),crossed=bool(r[3]),excess=r[4],owed=r[46],quarters=w8.round(2).tolist(),lent=int(r[14]),gross=gross.round(1).tolist(),pumps=np.repeat(cut[i],5).round(1).tolist(),charging=np.repeat(X.K.CH,5).round(1).tolist(),forecast=(paths[i,24:48]+off[i]).round(1).tolist(),fails=[None if f>=24 else 18+f/4 for f in stores[i,8:12]],**{c:t[:,j].round(2).tolist() for j,c in enumerate(COL)})
def ready(tmp):
    global SO,RD;p=recorder(tmp);SO={}
    for n in ('folder 22','ours'):
        d=tmp/n.replace(' ','');d.mkdir();(d/'policy.hpp').write_text(tagged(n));SO[n]=str(X.compile_(d,tmp,p))
    with np.load(READ) as z:RD={k:z[k+'main'] for k in UP}
    X.R.D={k:X.ALL[k] for k in UP}
if __name__=='__main__' and A[:1]==['find']:
    W=range(1000,1012);r=run([('folder 22',[]),('ours',[])],W,UP,2,1)
    for k in UP:
        s=X.ALL[k];q=X.groups(s,'final')['all'];a=r[k];mo=(s['day'].astype('datetime64[D]').astype('datetime64[M]').astype(int)%12)+1;st=X.groups(s,'final')['stressed 19-21']
        cand={'ordinary, never over, never missed':q&~st&(a[:,...,9].max((0,1))==0)&(a[:,...,3].max((0,1))==0)&(s['Z'].max(1)>.93*s['C']),'old misses most, ours keeps':q&(a[0,...,9].mean(0)>.7)&(a[1,...,9].mean(0)<.1),'over without help, saved with help':q&st&(a[1,...,3].max(0)==0)&(a[1,...,9].mean(0)<.2),'ours misses':q&(a[1,...,9].mean(0)>.1)}
        for t,m in cand.items():print(k,t,m.sum(),[(str(np.datetime64(int(s['day'][i]),'D')),'demand-limit %.0f'%(s['Z'][i].max()-s['C']),'promise %.0f'%a[1,:,i,1].mean(),'missed %.0f/%.0f of 12'%(a[0,:,i,9].sum(),a[1,:,i,9].sum())) for i in np.where(m)[0][:9]])
if __name__=='__main__' and not A:
    day=lambda s:int(np.datetime64(s,'D').astype(int));PICK=[('saved','Help keeps the line under its limit','f7','2021-04-15'),('lost','Too much demand to save the line','f7','2020-12-28'),('fail','A breakdown, and we miss our promise','f8','2020-06-22')]
    W=list(range(1000,1012));base=run([('folder 22',[]),('ours',[])],W,UP,2,1);out=[]
    with tempfile.TemporaryDirectory() as t:
        ready(Path(t))
        for key,title,k,d in PICK:
            i=int(np.where(X.ALL[k]['day']==day(d))[0][0]);a=base[k][:,:,i];hit=a[1,:,9]>0 if key=='fail' else (a[0,:,9]>0)&(a[1,:,9]==0) if key=='lost' else (a[1,:,3]==0)&(a[1,:,9]==0);w=W[int(np.where(hit)[0][0])]     # the first draw that shows it
            e=dict(key=key,title=title,city={'f7':'Bareilly','f8':'Mathura'}[k],date=d,draw=w,ofDraws=12,missedOld=int(a[0,:,9].sum()),missedNew=int(a[1,:,9].sum()),overOld=int(a[0,:,3].sum()),overNew=int(a[1,:,3].sum()),excessOld=a[0,:,4].mean(),excessNew=a[1,:,4].mean(),run={},old={});j=W.index(w)
            for code in [f'{x:03b}' for x in range(8)]:
                for q,n in enumerate(('folder 22','ours')):
                    z=record(n,k,w,day(d),code);b=a[q,j]
                    if code=='000':assert abs(z['promise']-b[1])<1e-9 and abs(z['excess']-b[4])<1e-9 and z['missed']==bool(b[9]) and np.allclose(z['quarters'],b[32:40].round(2))
                    if q:e['run'][code]=z
                    else:e['old'][code]={x:z[x] for x in ('promise','missed','crossed','excess','quarters')}
                    print(key,d,e['city'],'draw',w,code,('old','new')[q],'| promise %.1f missed %s crossed %s excess %.1f kWh'%(z['promise'],z['missed'],z['crossed'],z['excess']),'| by quarter',np.round(z['quarters']).astype(int).tolist(),'| stops',[None if f is None else float(f) for f in z['fails']])
            out.append(e)
    (D/'data/evenings.json').write_text(json.dumps(out,separators=(',',':')));print('saved',(D/'data/evenings.json').stat().st_size,'bytes. Every unbroken evening equals the main run; every broken one equals the scores the simulator gave for that run.')

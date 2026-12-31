"""python -B practise3.py PART   The second attempt (see PLAN.md). PART 0-7: fault marks for one kit and one window. PART 8, 9: ordinary marks. 'sum': table and choice."""
import sys;PART=sys.argv[1]
from rig import *
import pickle
S=[(b,g,f) for b in (0,5) for g in (2,4) for f in (5,15,40)];P0=[('folder 22',()),('ours',())]+[('new',(1,b,g,f)) for b,g,f in S];N=['folder 22','folder 26']+[f'band {b} gain {g} full {f}' for b,g,f in S]
pol=lambda s=0,t=0:[(n,meter(p,s,t)) for n,p in P0]
WIN=((0,4),(4,8),(0,8),(8,12));TMP=D/'parts';TMP.mkdir(exist_ok=True);PAT=[(s,t) for s in (0,1,2) for t in (0,1)]
LV={0:(100,110,120,125,129.99,130.01,135,150,170,190,209.99,213.99,214.01,220),1:(60,75,85,90,95,100,105,109.99,110.01,113,115,120)}
def at(kw,a,b,first=None):
    def f(L,k,C,aux):
        for i in np.where(M[k])[0]:
            x=np.minimum(L[i,:24],.95*C);x[a:b]=C+kw
            if first:x[a]=C+first
            L[i,:24]=x;aux[i]=np.r_[x[0],np.repeat(x,5)]
    return f
m4=lambda r,j:np.mean([r[k][j][:,M[k],4].mean() for k in UP])
def fault(p,pols=None,W=range(200,204)):
    use(p>3);a,b=WIN[p%4];q=pols or pol;n=len(q());w=np.zeros((5,n));at1=['']*n
    for kw in LV[p>3]:
        for f in (None,240):
            z=run(q(),W,UP,2,1,loads=at(kw,a,b,f));w[4]=np.maximum(w[4],[m4(z,j)-m4(z,0) for j in range(n)])
            for s,t in PAT:
                r=run(q(s,t),W,UP,2,1,error=.02,loads=at(kw,a,b,f));v=run(q(s,t),W,UP,2,1,error=5,loads=at(kw,a,b,f))
                for j in range(n):
                    d=max((r[k][j][:,M[k],4]-z[k][j][:,M[k],4]).max() for k in UP)
                    if d>w[0,j]:w[0,j]=d;at1[j]=f'{kw}/{f} s{s}t{t}'
                    w[1:4,j]=np.maximum(w[1:4,j],[m4(r,j)-m4(z,j),m4(v,j)-m4(z,j),max((v[k][j][:,M[k],4]-z[k][j][:,M[k],4]).max() for k in UP)])
    return w,at1
def ordinary(p,pols=None):
    use();ks,q=((UP,(2,1)),(BD,(0,0)))[p-8];o=[]
    for W in (range(200,212),range(300,312)):
        r=run((pols or pol)(),W,ks,*q);o.append((score(r,ks,'dev'),score(r,ks,'dev','all'),[[]]+failed(r,ks,'dev')))
    return o
def table(get,N,E=print):
    ok=np.ones(len(N),bool)
    for p in range(8):
        w,l=get(p);a,b=WIN[p%4];E(f'\n{"TYPICAL LINE" if p>3 else "FULL KIT"}, surge {18+a//4}:00 to {18+b//4}:00, extra kWh over the limit | 20 W: worst run, worst average | 5 kW: worst average, worst run | perfect meter, above folder 22')
        for j,n in enumerate(N):
            g=w[0,j]<=1 and w[2,j]<=5;ok[j]&=g;E(f'{n:24}{w[0,j]:8.2f}{w[1,j]:8.2f} |{w[2,j]:8.2f}{w[3,j]:8.2f} |{w[4,j]:8.2f}  {"passes" if g else "FAILS"}  {l[j]}')
    T=0
    for p in (8,9):
        for i,(s,al,bad) in enumerate(get(p)):
            E(f'\nORDINARY {("UP","BD")[p-8]}, draws {(200,300)[i]} | stressed: missed% kW over% kWh owed +10kWh% | all: missed% over%');T=T+s/4
            for j,(n,x,y,b) in enumerate(zip(N,s,al,bad)):ok[j]&=not b;E(f'{n:24}{x[2]:7.2f}{x[0]:8.2f}{x[3]:8.2f}{x[4]:9.2f}{x[5]:7.2f}{x[7]:7.2f} |{y[2]:7.2f}{y[3]:9.3f}  {"; ".join(b) or "passes"}')
    E('\nCHOICE, both places, stressed: missed %, kWh over, every mark passed')
    for j,n in enumerate(N):E(f'{n:24}{T[j,2]:8.3f}{T[j,4]:10.3f}  {"yes" if ok[j] else "no"}')
if __name__=='__main__':
    if PART=='sum':table(lambda p:pickle.load(open(TMP/f'{p}.pkl','rb')),N)
    else:p=int(PART);pickle.dump(fault(p) if p<8 else ordinary(p),open(TMP/f'{p}.pkl','wb'))

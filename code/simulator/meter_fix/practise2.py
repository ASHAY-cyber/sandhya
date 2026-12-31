"""python -B practise2.py   Fault marks at other hours and on the typical line (added to PLAN.md after practise.py), then the choice."""
from rig import *
S0=[(b,g,0) for b in (0,2,5,10,26) for g in (1,2,4)];P0=[('folder 22',()),('ours',())]+[('new',(1,b,g,e)) for b,g,e in S0];N=['folder 22','folder 26']+[f'band {b} gain {g}' for b,g,_ in S0]
pol=lambda s=0,t=0:[(n,meter(p,s,t)) for n,p in P0]
def at(kw,a,b,first=None):
    def f(L,k,C,aux):
        for i in np.where(M[k])[0]:
            x=np.minimum(L[i,:24],.95*C);x[a:b]=C+kw
            if first:x[a]=C+first
            L[i,:24]=x;aux[i]=np.r_[x[0],np.repeat(x,5)]
    return f
if __name__=='__main__':
    mean4=lambda r,j:np.mean([r[k][j][:,M[k],4].mean() for k in UP]);PAT=[(s,t) for s in (0,1,2) for t in (0,1)]
    for typ in (False,True):
        use(typ);lv=[(kw,f) for kw in ((60,75,85,90,95,100,105,109.99,110.01,113,115,120) if typ else (100,110,120,125,129.99,130.01,135,150,170,190,209.99,213.99,214.01,220)) for f in (None,240)]
        for a,b in ((0,4),(4,8),(0,8),(8,12)):
            w1=np.zeros(len(P0));a1=w1.copy();a5=w1.copy();at1=['']*len(P0)
            for kw,f in lv:
                z=run(pol(),range(200,204),UP,2,1,loads=at(kw,a,b,f))
                for s,t in PAT:
                    r=run(pol(s,t),range(200,204),UP,2,1,error=.02,loads=at(kw,a,b,f));q=run(pol(s,t),range(200,204),UP,2,1,error=5,loads=at(kw,a,b,f))
                    for j in range(len(P0)):
                        d=max((r[k][j][:,M[k],4]-z[k][j][:,M[k],4]).max() for k in UP)
                        if d>w1[j]:w1[j]=d;at1[j]=f'{kw}/{f} s{s}t{t}'
                        a1[j]=max(a1[j],mean4(r,j)-mean4(z,j));a5[j]=max(a5[j],mean4(q,j)-mean4(q,0))
            print(f'\n{"TYPICAL LINE" if typ else "FULL KIT"}, surge {18+a//4}:00 to {18+b//4}:00 | 20 W worst run (mark 1), worst average | 5 kW worst average above reference (mark 5)')
            for n,x,y,v,l in zip(N,w1,a1,a5,at1):print(f'{n:18}{x:8.2f}{y:8.2f}{v:8.2f}  {"passes" if x<=1 and v<=5 else "FAILS"}  {l}',flush=True)
    use();T=0
    for ks,q in ((UP,(2,1)),(BD,(0,0))):
        for W in (range(200,212),range(300,312)):T=T+score(run(pol(),W,ks,*q),ks,'dev')/4
    print('\nCHOICE, average of both places and both draw sets, stressed: missed %, kWh over')
    for n,x in zip(N,T):print(f'{n:18}{x[2]:8.3f}{x[4]:10.3f}')

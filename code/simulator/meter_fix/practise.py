"""python -B practise.py   Earlier dates only. Every setting against every mark in PLAN.md. Writes practise.txt (via tee)."""
from rig import *
G=[(b,g,e) for e in (0,1) for b in (0,2,5,10,26) for g in (1,2,4)]
P0=[('folder 22',()),('ours',())]+[('new',(1,b,g,e)) for b,g,e in G];N=['folder 22','folder 26']+[f'band {b} gain {g} '+('holds early' if e else 'full before 19:00') for b,g,e in G]
def pol(sign=0,total=0):return [(n,meter(p,sign,total)) for n,p in P0]
ex=lambda r,j:np.concatenate([r[k][j][:,M[k],4].ravel() for k in UP]);mean4=lambda r,j:np.mean([r[k][j][:,M[k],4].mean() for k in UP])
if __name__=='__main__':
    W=range(200,206);bad=[[] for _ in P0];worst=np.zeros(len(P0));av=np.zeros(len(P0));PAT=[(s,t) for s in (0,1,2) for t in (0,1)]
    levels=[(kw,None) for kw in (*range(100,161,5),129.99,130.01)]+[(kw,f) for kw in (120,129.99,130.01,135) for f in (131,140,170)]
    for kw,first in levels:
        z=run(pol(),W,UP,2,1,loads=surge(kw,first))
        for s,t in PAT:
            r=run(pol(s,t),W,UP,2,1,error=.02,loads=surge(kw,first))
            for j in range(len(P0)):
                d=(ex(r,j)-ex(z,j)).max();worst[j]=max(worst[j],d);av[j]=max(av[j],mean4(r,j)-mean4(z,j))
                if d>1:bad[j].append(f'{kw}'+(f'/{first}' if first else ''))
    five=np.zeros(len(P0))
    for kw,first in levels:
        for s,t in PAT:
            r=run(pol(s,t),W,UP,2,1,error=5,loads=surge(kw,first))
            for j in range(len(P0)):five[j]=max(five[j],mean4(r,j)-mean4(r,0))
    print('FAULT MARKS, 27 surges x 6 error patterns, 6 draws. Most extra kWh in any single run caused by 20 W (mark 1 kWh); same, worst average; with 5 kW, worst average above the reference (mark 5)')
    for j,n in enumerate(N):print(f'{n:34}{worst[j]:9.2f}{av[j]:9.2f}{five[j]:9.2f}   {"fails at "+", ".join(sorted(set(bad[j]))) if bad[j] else "passes" if five[j]<=5 else "fails 5 kW"}',flush=True)
    for t,ks,a in (('UP',UP,(2,1)),('BD',BD,(0,0))):
        for W in (range(200,212),range(300,312)):
            r=run(pol(),W,ks,*a);s=score(r,ks,'dev');al=score(r,ks,'dev','all');f=[[]]+failed(r,ks,'dev');print(f'\nORDINARY {t}, draws {W[0]}-{W[-1]} | stressed: missed% kW over% kWh owed +10kWh% | all: missed% kW over% kWh')
            for n,x,y,b in zip(N,s,al,f):print(f'{n:34}{x[2]:7.2f}{x[0]:8.2f}{x[3]:8.2f}{x[4]:9.2f}{x[5]:7.2f}{x[7]:7.2f} |{y[2]:7.2f}{y[0]:8.2f}{y[3]:9.3f}{y[4]:8.2f}  {"; ".join(b) or "passes"}',flush=True)

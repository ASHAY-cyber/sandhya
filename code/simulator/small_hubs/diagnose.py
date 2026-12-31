"""python -B diagnose.py   When and why drivers are refused. Earlier dates only (draws 200-211). No fix here."""
from packs import *
import packs as G
W=range(200,212);keeping('no packs lent',LINE,'return 42;');F['line']=LINE
P=[(n,meter()) for n in ('line','shortage','no packs lent')]
for typ in (0,1):
    for tag,ks,q in (('UP',UP,(2,1)),('BD',BD,(0,0))):
        use(typ);r=run(P,W,ks,*q)
        if typ:
            keep=G.CT[:];G.CT.clear();b=run(P,W,ks,*q);G.CT[:]=keep;assert all(np.array_equal(b[k][...,:50],r[k][...,:50]) for k in ks);print('counters change nothing: checked')
        for g in ('all','stressed 19-21'):
            for j,(n,_) in enumerate(P):
                m,o=refusals(r,ks,j,'dev',g);z=np.concatenate([r[k][j][:,X.groups(X.ALL[k],'dev')[g]].reshape(-1,64) for k in ks])
                print(f'{("full kit","typical line")[typ]:13}{tag} {g:15}{n:15}| refused {m[0]:.2f}% | before 17:45 {m[1]:.2f}, to 19:00 {m[2]:.2f}, to 21:00 {m[3]:.2f}, to midnight {m[4]:.2f}, later {m[5]:.2f} | lent at 17:45 {z[:,14].mean():.2f}, at 19:00 {z[:,31].mean():.2f} | drivers asking {z[:,7].mean():.2f} | kW {z[:,0].mean():.1f} | by line '+' '.join(f'{x[0]:.2f}' for x in o),flush=True)

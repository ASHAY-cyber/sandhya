"""python -B sizes.py   Today's rule at other hub sizes, earlier dates, draws 200-205, shortage mode (refusals are the same in line mode). Drivers scale with packs."""
from packs import *
import plain as Pn
for h in (4,6,8,10,12,16,20,26,32,42):
    setkit(55,h,1);kit.SIZE[0]=34;s=f'{h:2} packs, {round(64*h/42):2} drivers |'
    for tag,ks,q in (('UP',UP,(2,1)),('BD',BD,(0,0))):
        r=run([('shortage',meter())],range(200,206),ks,*q);a=refusals(r,ks,0,'dev')[0][0];b=refusals(r,ks,0,'dev','stressed 19-21')[0][0];z=np.concatenate([r[k][0][:,X.groups(X.ALL[k],'dev')['all'],18].ravel() for k in ks]);s+=f' {tag} refused all {a:.2f}%, stressed {b:.2f}% (ready at 17:45: {z.mean():.1f}, under 9 on {100*(z<9).mean():.1f}%) |'
    print(s,flush=True)

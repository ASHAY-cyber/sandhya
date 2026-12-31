"""python -B more_draws.py   Shelf 3 against shelf 4 on 60 new draws, the fifth pack, then marks 2 and 4 and the sizes in between. Earlier dates."""
import practise as Q
from practise import *
W=range(400,460);GR=('all','stressed 19-21')
L1=keeping('line one',LINE,LEND[1][1]);S1=keeping('shortage one',SHORT,LEND[1][1]);M_=lambda z:np.r_[meter(),float(z)]
if __name__=='__main__':
    use(True);print('60 DRAWS, typical line: refused % all, stressed, by line | lent at 19:00 | kW all | over % all, stressed')
    def show(P,names):
        for tag,ks,q in (('UP',UP,(2,1)),('BD',BD,(0,0))):
            r=run(P,W,ks,*q);s=score(r,ks,'dev');al=score(r,ks,'dev','all')
            for j,n in enumerate(names):
                x,y=(refusals(r,ks,j,'dev',g) for g in GR);print(f'{tag} {n:36}| {x[0][0]:.3f} {y[0][0]:.3f} | by line, stressed '+' '.join(f'{o[0]:.2f}' for o in y[1])+f' | {np.mean([r[k][j][...,31].mean() for k in ks]):.2f} | {al[j,0]:.2f} | {al[j,3]:.3f} {s[j,3]:.3f} | parts of the day, stressed: '+' '.join(f'{v:.2f}' for v in y[0][1:]),flush=True)
    show([('line',M_(0)),(L1,M_(0)),(L1,M_(3)),(L1,M_(4)),(S1,M_(3)),(S1,M_(4))],['as now','one more kept, morning 0','one more kept, morning 3','one more kept, morning 4','shortage mode, one more, morning 3','shortage mode, one more, morning 4'])
    b=X.setup
    def six(k,w,change=None):
        def c(s,k,w):
            off=np.array(s['drivers'].off);off[...,6:]=True;s['drivers'].off=off
            if change:change(s,k,w)
        return b(k,w,c)
    X.setup=six;setkit(55,5,1);kit.SIZE[0]=34;print('\nFIVE PACKS, still 6 drivers');show([('line',M_(0)),('line',M_(3)),(L1,M_(3))],['5 packs, as now','5 packs, morning 3','5 packs, one more kept, morning 3']);X.setup=b
    print('\nFULL KIT must not change');use(False)
    for tag,ks,q in (('UP',UP,(2,1)),('BD',BD,(0,0))):
        r=run([('line',M_(0)),(L1,M_(3)),(L1,M_(4)),('shortage',M_(0)),(S1,M_(3)),(S1,M_(4))],range(200,212),ks,*q);print(tag,'identical:',[all(np.array_equal(r[k][0 if j<3 else 3],r[k][j]) for k in ks) for j in (1,2,4,5)])
    print('\nSIZES IN BETWEEN, draws 200-205: refused % all, stressed')
    for h in (4,6,8,10,12,16,20):
        setkit(55,h,1);kit.SIZE[0]=34;s=f'{h:2} packs |'
        for tag,ks,q in (('UP',UP,(2,1)),('BD',BD,(0,0))):
            r=run([(S1,M_(3)),(S1,M_(4))],range(200,206),ks,*q);s+=f' {tag} '+' ; '.join(f'shelf {z}: '+' '.join(f'{refusals(r,ks,j,"dev",g)[0][0]:.2f}' for g in GR) for j,z in enumerate((3,4)))+' |'
        print(s,flush=True)

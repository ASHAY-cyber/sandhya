"""python -B check_frozen.py PART   The frozen files give exactly what practise.py tested (part 0); 20 W marks on the typical line, earlier dates (parts 4-7)."""
import sys;MINE=int(sys.argv[1]);sys.argv=['x','0']
if MINE==0:
    import more_draws as Md
    from more_draws import *
    r={}
    P=[(L1,M_(3)),(S1,M_(3))]
    for t in (0,1):
        use(t)
        for tag,ks,q in (('UP',UP,(2,1)),('BD',BD,(0,0))):r[t,tag]=run(P,range(200,206),ks,*q)
    import packs,morning
    F['new line']=HERE/'frozen/line';F['new shortage']=HERE/'frozen/shortage';packs.EXTRA.clear();e=packs.CT[:]
    packs.CT[:]=e+[(morning.OLD,morning.NEW),('extern "C" int simulate(',morning.HELP)]
    for t in (0,1):
        use(t)
        for tag,ks,q in (('UP',UP,(2,1)),('BD',BD,(0,0))):
            z=run([('new line',meter()),('new shortage',meter())],range(200,206),ks,*q);print(('full kit','typical line')[t],tag,'frozen files equal the tested setting:',all(np.array_equal(z[k],r[t,tag][k]) for k in ks),flush=True)
else:
    from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'29 Meter fault fix'))
    import practise3 as Q
    from practise3 import *
    sys.path.insert(0,str(Path(__file__).resolve().parent));import packs,morning
    packs.CT[:]+=[(morning.OLD,morning.NEW),('extern "C" int simulate(',morning.HELP)];F['third']=packs.LINE;F['fourth']=packs.HERE/'frozen/line'
    w,l=Q.fault(MINE,lambda s=0,t=0:[(n,meter((),s,t)) for n in ('folder 22','third','fourth')])
    a,b=WIN[MINE%4]
    print(f'typical line, surge {18+a//4}:00 to {18+b//4}:00 | 20 W: worst run kWh | 5 kW: worst average: '+' | '.join(f'{n} {w[0,j]:.2f}, {w[2,j]:.2f}' for j,n in enumerate(('folder 22','folder 29','new'))),flush=True)

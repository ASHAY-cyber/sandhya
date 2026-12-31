"""python -B pumps_matter.py   Do the failure, surge and 32-line figures depend on the pump size? Reruns them with the size used then and with 22 kW (tank-filling pumps only). Same frozen controllers and draws."""
import sys;sys.argv=['x','x'];sys.path[:0]=['PROJECT/33 Promise together']
from pool import *
import kit
W=range(1600,1612)
for typ,name in ((False,'full kit'),(True,'typical line')):
    for tag,ks,q in PL:
        for mode in ('line','shortage'):
            T=[{},dict(trip=1,at=3),dict(trip=1,at=8),dict(trip=1,at=11),dict(trip=4,at=3),dict(trip=4,at=8)]
            for pump in (None,34*36/55):
                use(typ);was=kit.SIZE[0]
                if pump:kit.SIZE[0]=pump
                r=run([(mode,par(**k)) for k in T],W,ks,*q);m=sel(ks,'final');v=[each(ks,lambda k:100*r[k][j][:,m[k],9].mean()/r[k][j][:,m[k],12].mean()) for j in range(len(T))]
                print(f'{name:12} {tag} {mode:8} pumps {kit.SIZE[0]:5.1f} kW | promise {each(ks,lambda k:r[k][0][:,m[k],1].mean()):6.1f} | missed %: nothing {v[0]:.2f}, battery stops 18:45 {v[1]:.1f}, 20:00 {v[2]:.1f}, 20:45 {v[3]:.1f}, towers 18:45 {v[4]:.1f}, 20:00 {v[5]:.1f}',flush=True)
print()
W=range(4000,4032)
for typ,name in ((True,'typical line'),(False,'full kit')):
    for tag,ks,q in PL:
        for pump in (None,34*36/55):
            use(typ)
            if pump:kit.SIZE[0]=pump
            r=run([('group',par())]+[('group',par(**a)) for a in FA[1:]],W,ks,*q);short(r,ks,W,True,0);s=sel(ks,'final')
            z=[table(r,ks,s,1 if tag=='UP' else 4,32,hit=(j,1)) for j in range(1,len(FA))];print(f'32 lines, {name:12} {tag} pumps {kit.SIZE[0]:5.1f} kW | margin {z[0][3]:.1f}% | one more machine stops, worst case missed {max(x[0] for x in z):.2f}%',flush=True)

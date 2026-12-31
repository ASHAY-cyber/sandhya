"""python -B extra.py   Promises missed when a surge comes before 19:00, earlier dates, perfect meter, frozen controller. Writes to extra.txt (via tee)."""
import sys;sys.argv=['x','0']
from practise3 import *
F['third']=D/'frozen'
for typ in (False,True):
    use(typ)
    for kw in ((60,85,105,113,130) if typ else (100,115,125,129.99,135,150,170)):
        r=run([('folder 22',meter()),('ours',meter()),('third',meter())],range(200,206),UP,2,1,loads=at(kw,0,4))
        print('typical line' if typ else 'full kit    ',f'{kw} kW needed 18:00-19:00 | promises missed %, kWh over: '+' | '.join('%s %.0f%% %.0f'%(n,100*np.mean([r[k][j][:,M[k],9].mean() for k in UP]),m4(r,j)) for j,n in enumerate(('folder 22','folder 26','new'))),flush=True)

import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from season_mode import *
from collections import Counter
full=sim(80,42,1);typ=sim(55,4,1)
for nm,m in(('full',full),('typical',typ)):
    V=m(62);print(nm,'days in the season pool',len(V),'| line-evenings per day',dict(Counter(len(v) for v in V.values())))
    c=np.concatenate([m.c[k][m.hot[k]] for k in UP]);d=np.concatenate([m.r[k][0][:,m.hot[k],32:40].mean((0,2)) for k in UP])
    print('  help parts kW: stores',d.mean().round(1),'pumps',(62*c).mean().round(1),'(share running %.2f)'%c.mean(),'rickshaw charging stopped',m.ch[K.W].mean().round(1),'total',mean(V).round(1))
    S=m.ch.copy();m.ch[...]=0;say(nm+' without counting stopped charging',m(62));m.ch[...]=S
    for k in UP:
        one={int(m.d[k][i]):[(m.Z[k][i][K.W],m.r[k][0,:,i,32:40].mean()+62*m.c[k][i]+m.ch[K.W].mean())] for i in m.hot[k]};say(nm+' only '+k+' %d evenings'%len(one),one)
bd=sim(80,42,1,BD,(0,0));V=bd(62,4);print('BD days',len(V),Counter(len(v) for v in V.values()))
print('years UP',Counter(str(np.datetime64(d,'D'))[:7] for d in full(62)))

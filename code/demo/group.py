"""python -B group.py   Saves one evening of 32 lines for the demo's "one promise" tab into data/group.json. Folder 33's frozen shortage rule and margin formula, folder 26's simulator.
The evening is fixed by rule: the first later April to June date in Bareilly (line f7), equipment draws 4000 to 4031. Each line is run four times: as drawn, battery stopped at 19:30, towers and coolers stopped at 19:30, both. Lines act alone, so any mix of stops is the plain sum of these runs."""
import sys;sys.argv=['x','x']
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'33 Promise together'))
from pool import *
import json;D=Path(__file__).resolve().parent
W=range(4000,4032);K1=kbad(32)+1;AT=6
def runs(typical):
    use(typical);r=run([('group',par()),('group',par(trip=1,at=AT)),('group',par(trip=4,at=AT)),('group',par(trip=1,trip2=4,at=AT))],W,['f7'],*PL[0][2]);short(r,['f7'],W,True,0);d=X.ALL['f7']['day'];m=X.groups(X.ALL['f7'],'final')['all']&np.isin(d.astype('datetime64[D]').astype('datetime64[M]').astype(int)%12,[3,4,5]);i=int(np.flatnonzero(m)[0]);st=np.stack([X.setup('f7',w)[4][i] for w in W]);z=r['f7'][:,:,i];return str(d[i].astype('datetime64[D]')),z,st
if __name__=='__main__':
    o={}
    for n,t in (('typical',True),('full',False)):
        day,z,st=runs(t);p=z[0,:,1];M=K1*z[0,:,63].max();o[n]=dict(day=day,sum=round(float(p.sum()),2),promise=round(float(p.sum()-M),2),margin=round(float(M),2),
            lines=[dict(p=round(float(p[w]),3),out=[int(st[w,0]<=0),int(st[w,3]<=0)],stop=[int(st[w,8]) if st[w,8]<12 else -1,int(st[w,11]) if st[w,11]<12 else -1],kw=[[round(float(v),3) for v in z[c,w,32:40]] for c in range(4)]) for w in range(32)])
        print(n,day,'sum',o[n]['sum'],'promise',o[n]['promise'],'known out',sum(sum(l['out']) for l in o[n]['lines']),'surprise stops before 21:00',sum(s>=0 for l in o[n]['lines'] for s in l['stop']),'lowest',round(z[0,:,32:40].sum(0).min(),1),'every battery out',round(z[1,:,32:40].sum(0).min(),1))
    (D/'data/group.json').write_text(json.dumps(o,separators=(',',':')))

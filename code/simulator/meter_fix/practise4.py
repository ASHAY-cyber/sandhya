"""python -B practise4.py PART   practise3.py again with gentler settings (see PLAN.md, third step)."""
import sys
import practise3 as Q
from practise3 import *
import hashlib,shutil
Q.S=S=[(b,g,f) for b in (0,5) for g in (.5,1) for f in (15,40)];Q.P0=[('folder 22',()),('ours',())]+[('new',(1,b,g,f)) for b,g,f in S];Q.N=N=['folder 22','folder 26']+[f'band {b} gain {g} full {f}' for b,g,f in S]
if __name__=='__main__':
    if PART=='sum':table(lambda p:pickle.load(open(TMP/f'g{p}.pkl','rb')),N)
    else:p=int(PART);pickle.dump(fault(p) if p<8 else ordinary(p),open(TMP/f'g{p}.pkl','wb'))

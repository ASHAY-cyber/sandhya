"""Sensitivity to longer calendar blocks and restriction to shared dates.
Reuses frozen choices only. Run alongside independent.py and frozen.json.
"""
from pathlib import Path
import json,sys
import numpy as np
from independent import load
h=Path(__file__).parent
data=h/sys.argv[1]
day,fd,policy,v,groups,anchor=load(data)
chosen=[row[1] for row in json.loads((h/'frozen.json').read_text())[:4]]
x=v[[list(policy).index(n) for n in chosen]]
for window,q in [('all',day>0),('same dates',np.isin(day,np.intersect1d(day[fd==7],day[fd==8])))]:
    print(window,q.sum(),'feeder-days')
    for length in [7,14,28]:
        weeks,ix=np.unique((day+3)//length if window=='all' else (day[q]+3)//length,return_inverse=True)
        rng=np.random.default_rng(247)
        w=np.stack([np.ones(len(weeks))]+[np.bincount(j,minlength=len(weeks)) for j in rng.integers(0,len(weeks),(5000,len(weeks)))])
        r=w[:,ix]
        good=np.ones(len(r),bool)
        z=0.
        for f in [7,8]:
            s=fd[q]==f
            den=r[:,s].sum(1)
            good&=den>0
            z+=np.einsum('bn,pnm->bpm',r[:,s],x[:,q][:,s,:])/(2*np.maximum(den[:,None,None],1))
        z=z[good]
        print('days per block, blocks, supported draws:',length,len(weeks),len(z)-1)
        for name,value in [('AI miss %',100*z[:,3,2]/z[:,3,3]),
                           ('AI - rule kW',z[:,3,1]-z[:,1,1]),
                           ('AI - rule overload pp',100*(z[:,3,0]-z[:,1,0])),
                           ('AI - reader kW',z[:,3,1]-z[:,2,1])]:
            print(name,np.round(np.r_[value[0],np.percentile(value[1:],[2.5,97.5])],4))

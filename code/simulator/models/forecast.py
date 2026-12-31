"""Train a 17:45 evening-load model using pre-May training labels only."""
from pathlib import Path
import sys
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
H=Path(__file__).parent
cut=int(np.datetime64('2020-05-01','D').astype(int))
def dataset():
    data=[]
    with np.load(H/'features.npz') as x,np.load(Path(sys.argv[1])/'20 Indian evenings test/cache/demand.npz') as z:
        for k in ['f7','f8']:
            d=x[k+'_day'];a=x[k][:,:71]
            assert np.isnan(x[k][:,71:]).all()
            y=z['main|'+k+'|truth'];r=z['main|'+k+'|rule|70']
            np.testing.assert_array_equal(d,z['main|'+k+'|day'])
            data.append((d,a,r,y))
    return data
def make(rows):
    inputs=[]; labels=[];dates=[];off=[]
    for site,(d,a,r,y) in enumerate(rows):
        # Smooth the latest pulse. Previous evenings form a causal intraday template.
        prof=np.array([y[max(0,i-7):i].mean(0) if i else r[i] for i in range(len(d))])
        q=np.arange(24);month=d.astype('datetime64[D]').astype('datetime64[M]').astype(int)%12
        avg=lambda x:np.nanmean(a[:,71-x:71],axis=1)
        med=np.nanmedian(a[:,63:71],axis=1)
        shape=np.c_[np.full(len(d),site),np.sin(month*np.pi/6),np.cos(month*np.pi/6),d%7,
                    a[:,70],avg(2),avg(4),avg(8),avg(16),avg(32),med,
                    avg(3)-avg(12),a[:,70]-med,np.nanstd(a[:,59:71],axis=1),
                    prof[:,:4].mean(1),prof[:,4:12].mean(1),prof[:,12:].mean(1),
                    r[:,:4].mean(1),r[:,4:12].mean(1),r[:,12:].mean(1)]
        base=.55*prof+.45*r
        inputs.append(np.c_[np.repeat(shape,24,axis=0),np.tile(q,len(d)),prof.ravel(),r.ravel(),base.ravel()])
        labels.append(y);dates.append(d);off.append(base)
    return np.concatenate(inputs),np.concatenate(labels),np.concatenate(dates),np.concatenate(off)
def predict(rows,quiet=False):
    X,y,d,base=make(rows)
    pred=np.concatenate([row[2] for row in rows]).copy()
    for start,end in [('2019-09-01','2019-12-01'),('2019-12-01','2020-02-01'),('2020-02-01','2020-05-01'),('2020-05-01','2022-01-01')]:
        a,b=[np.datetime64(v,'D').astype(int) for v in (start,end)]
        tr=d<a;te=(d>=a)&(d<b)
        assert a<=cut and d[tr].max()<d[te].min()
        mdl=HistGradientBoostingRegressor(max_iter=110,max_leaf_nodes=10,min_samples_leaf=80,
              learning_rate=.05,l2_regularization=15,early_stopping=False,random_state=19)
        mdl.fit(X[tr.repeat(24)],np.clip(y[tr]-base[tr],-.8,.8).ravel())
        pred[te]=np.maximum(.03,base[te]+mdl.predict(X[te.repeat(24)]).reshape(-1,24))
        if not quiet:print(start,'training city-days',tr.sum(),'predict',te.sum())
    return pred
if __name__=='__main__':
    rows=dataset();pred=predict(rows)
    result={};pos=0
    for k,(d,a,r,y) in zip(['f7','f8'],rows):
        g=pred[pos:pos+len(d)];pos+=len(d)
        result[k]=g; result[k+'_day']=d
        test=d>=cut
        for name,p in [('rule',r),('trees',g)]:
            print(k,name,'mean absolute error kW, all slots / 18-19',*[round(2647.837*np.abs(p[test,:n]-y[test,:n]).mean(),3) for n in (24,4)])
    altered=[]
    for d,a,r,y in rows:
        u=y.copy();u[d>=cut]=6.
        altered.append((d,a,r,u))
    check=predict(altered,True)
    firsts=[np.where(row[0]>=cut)[0][0] for row in rows]
    for i,t in enumerate([firsts[0],len(rows[0][0])+firsts[1]]):
        np.testing.assert_allclose(check[t],pred[t])
    print('Passed first evaluated day label perturbation on both cities.')
    np.savez_compressed(H/'forecast.npz',**result)

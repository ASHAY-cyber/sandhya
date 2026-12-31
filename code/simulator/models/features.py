"""python -B features.py ROOT. Build features.npz locally from CEEW meter files.
Requires input_audit.py in this directory. The arrays f7 and f8 have 96 columns
aligned with folder 20's main days f7_day and f8_day. Slots 71 onward are masked.
Quarter-hour city mean uses only powered reporting homes. Each row uses the scale
available at 17:45. Missing daytime slots remain NaN. Cache selection excludes
days with incomplete evening outcomes. No private meter identifiers are saved.
"""
from pathlib import Path
import numpy as np
from input_audit import city,signals,H,dates
if __name__=='__main__':
    out={}
    with np.load(H/'cache'/'demand.npz') as observed:
        for k,name in [('f7','Bareilly'),('f8','Mathura')]:
            y=city(name)
            day=observed['main|'+k+'|day']
            ix=np.searchsorted(dates,day)
            np.testing.assert_array_equal(dates[ix],day)
            scale,r,_=signals(y,70)
            np.testing.assert_allclose(r[ix],observed['main|'+k+'|rule|70'],rtol=1.e-9,atol=1.e-9)
            arr=np.full((len(ix),96),np.nan)
            arr[:,:71]=y[ix,:71]/scale[ix,None]
            assert np.isfinite(arr[:,70]).all() and np.isnan(arr[:,71:]).all()
            out[k]=arr;out[k+'_day']=day
            print(k,arr.shape,'scaled slots through 70. Earlier missing slots',np.isnan(arr[:,:71]).sum())
    np.savez_compressed(Path(__file__).with_name('features.npz'),**out)

"""Shared by practise.py and final.py. Folder 26's simulator, with a meter whose error can change sign. Imports nothing that writes to other folders."""
import sys,os;from pathlib import Path
D=Path(__file__).resolve().parent;A=sys.argv[1:];sys.path[:0]=[str(D.parent/'27 Demo'),str(D.parent/'26 Second controller/tests')]
from season_mode import *
import lib,kit;kit.SIZE[0]=34
D=Path(__file__).resolve().parent
import tempfile as _t,atexit
_d=_t.TemporaryDirectory();atexit.register(_d.cleanup)
NEW=Path(_d.name)/'new';NEW.mkdir();a=(D.parent/'26 Second controller/controller/policy.hpp').read_text();b=(D/'controller/policy.hpp').read_text()
(NEW/'policy.hpp').write_text(b.replace('#include "second.hpp"',a.replace('#pragma once','')));F['new']=NEW
_c=X.compile_
def comp(folder,tmp,engine):
    s=Path(engine).read_text()
    for a,b in (('see+=par[33];','double bias=par[33];if(par[35]==1&&z==0)bias=-bias;if(par[35]==2&&((unsigned(i*7919+z*131+k*17+5)*2654435761u)>>16&1))bias=-bias;see+=bias;'),('tail+=T+c-got-cap;','tail+=T+c-got-cap+par[36]*bias;')):assert s.count(a)==1,a;s=s.replace(a,b)
    p=Path(tmp)/'signs.cpp';p.write_text(s);return _c(folder,tmp,p)
X.compile_=comp
def meter(par=(),sign=0,total=0):
    p=[0.]*37;p[:len(par)]=par;p[35:37]=sign,total;return p
M={k:np.isin(np.arange(len(X.ALL[k]['day'])),np.where(X.groups(X.ALL[k],'dev')['all'])[0][3::10]) for k in UP}
def surge(kw,first=None):
    def f(L,k,C,aux):
        for i in np.where(M[k])[0]:
            x=np.minimum(L[i,:24],.95*C);x[:4]=C+kw
            if first:x[0]=C+first
            L[i,:24]=x;aux[i]=np.r_[x[0],np.repeat(x,5)]
    return f
def use(typical=False):
    setkit(*((55,4,1) if typical else (80,42,1)));kit.SIZE[0]=34      # setkit resets the pumps to 62 kW
use()
import hashlib as _h,shutil as _s                                 # compile each controller once, not on every run
_c2=X.compile_;_K={}
def once(folder,tmp,engine):
    k=_h.sha256((Path(folder)/'policy.hpp').read_bytes()+Path(engine).read_bytes()+repr(sorted(S.items())).encode()).hexdigest()[:16]   # the kit is compiled in: without it here, a second kit in one run reused the first (fixed 31 Dec)
    if k not in _K:_K[k]=_s.copy(_c2(folder,tmp,engine),Path(_d.name)/f'{k}.so')
    return _K[k]
X.compile_=once

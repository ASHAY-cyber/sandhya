"""Shared by every script here. Folder 29's rig, plus counters for WHEN a driver was refused, and copies of a controller with a different number of packs kept back.
Counters only: diagnose.py checks that they change no result. Imports nothing that writes to other folders."""
import sys;from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent/'29 Meter fault fix'))
from rig import *
import rig as _r
HERE=Path(__file__).resolve().parent;SHORT=HERE.parent/'27 Demo/shortage';LINE=HERE.parent/'29 Meter fault fix/frozen';VAR=Path(_r._d.name)
_c3=X.compile_;EXTRA=[]                                       # EXTRA: more (old, new) edits to the engine text
CT=[('r[6]++;denied[q]=true;continue;','r[6]++;denied[q]=true;r[50+(t<47?0:t<52?1:t<60?2:t<72?3:4)]++;r[55]+=accumulate(held,held+H,0);continue;')]
def counted(folder,tmp,engine):
    s=Path(engine).read_text()
    for a,b in CT+EXTRA:assert s.count(a)==1,a;s=s.replace(a,b)
    p=Path(tmp)/'counted.cpp';p.write_text(s);return _c3(folder,tmp,p)
X.compile_=counted
def keeping(name,src,rule):
    """A copy of the controller in `src` whose keep() is `rule` (C++, may use E, back and its own members)."""
    t=(Path(src)/'policy.hpp').read_text();a='int keep(const Evening&,int back){return back;}';assert t.count(a)==1
    d=VAR/name.replace(' ','_');d.mkdir(exist_ok=True);(d/'policy.hpp').write_text(t.replace(a,'int keep(const Evening& E,int back){'+rule+'}'));F[name]=d;return name
def refusals(r,ks,j,split='final',group='all'):
    """Mean over lines of refused / drivers asking, %, and refusals by time of day as % of drivers asking."""
    o=[]
    for k in ks:
        q=X.groups(X.ALL[k],split)[group]
        if not q.any():continue
        z=r[k][j][:,q].reshape(-1,64);o.append(100*np.r_[z[:,6].sum(),z[:,50:55].sum(0)]/z[:,7].sum())
    return np.mean(o,0),o

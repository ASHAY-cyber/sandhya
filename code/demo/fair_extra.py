"""python -B fair_extra.py   Side checks quoted in the write-up, same rules as fair.py."""
from fair import *
import fair
F['ours']=D.parent/'31 Refused swaps fix/frozen/line'     # line mode since 31 December
say('typical line, line mode used in a shortage',rows(55,4,1,pol='ours'));say('full kit, line mode used in a shortage',rows(80,42,1,pol='ours'))
_c=X.compile_
def comp(folder,tmp,engine):
    t=Path(engine).read_text();a='if(model)back[m]=reader.reserve(i,h,m,road,dr,denied,init+(i+2)*N);';assert t.count(a)==1;p=Path(tmp)/'off.cpp';p.write_text(t.replace(a,''));return _c(folder,tmp,p)
X.compile_=comp;say('full kit, pack model replaced by a count',rows(80,42,1));say('typical line, pack model replaced by a count',rows(55,4,1))

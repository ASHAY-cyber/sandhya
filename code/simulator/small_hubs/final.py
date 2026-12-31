"""python -B final.py [DRAW0]   Once, frozen controllers, later dates. Default draws 1500-1511. Refuses to run twice on those. `final.py 1000` gives the draws the submission uses."""
import sys;ARGS=sys.argv[1:];sys.argv=['x']
from packs import *
import packs,morning,hashlib
first=int(ARGS[0]) if ARGS else 1500;OUT=HERE/('final.txt' if first==1500 else f'final_{first}.txt')
for l in (HERE/'FROZEN.sha256').read_text().splitlines():h,n=l.split('  ');assert hashlib.sha256((HERE/n).read_bytes()).hexdigest()==h,n
if __name__=='__main__':
    assert not OUT.exists(),'already run'
    packs.CT[:]+=[(morning.OLD,morning.NEW),('extern "C" int simulate(',morning.HELP)];F.update({'line old':LINE,'line new':HERE/'frozen/line','shortage old':SHORT,'shortage new':HERE/'frozen/shortage'})
    N=['folder 22','line old','line new','shortage old','shortage new'];o=[f'Later dates, draws {first}-{first+11}, typical line. Dates studied before: a check, not a blind test.'];ok=True
    use(True)
    for tag,ks,q in (('UP',UP,(2,1)),('BD',BD,(0,0))):
        r=run([(n,meter()) for n in N],range(first,first+12),ks,*q);s=score(r,ks,'final');al=score(r,ks,'final','all');bad=[[]]+failed(r,ks,'final')
        for j,n in enumerate(N):
            x,y=(refusals(r,ks,j,'final',g) for g in ('all','stressed 19-21'))
            if n.endswith('new'):ok&=x[0][0]<=.5 and y[0][0]<=.5
            o.append(f'{tag} {n:13}| refused, all {x[0][0]:.2f}% stressed {y[0][0]:.2f}% | by line, stressed '+' '.join(f'{v[0]:.2f}' for v in y[1])+f' | kW all {al[j,0]:.2f} stressed {s[j,0]:.2f} | missed all {al[j,2]:.2f}% stressed {s[j,2]:.2f}% | over all {al[j,3]:.3f}% stressed {s[j,3]:.3f}% | kWh over, stressed {s[j,4]:.1f}'+(' | other marks: '+('; '.join(b for b in bad[j] if 'refus' not in b) or 'pass') if n.startswith('line') else ''))
    o.append('MARK 1, refused at most 0.5% in every group: '+('PASSED' if ok else 'FAILED'))
    use(False)
    for tag,ks,q in (('UP',UP,(2,1)),('BD',BD,(0,0))):
        r=run([(n,meter()) for n in N[1:]],range(first,first+12),ks,*q);o.append(f'MARK 2, full kit {tag}, every number identical, line and shortage mode: {all(np.array_equal(r[k][0],r[k][1]) and np.array_equal(r[k][2],r[k][3]) for k in ks)}')
    OUT.write_text('\n'.join(o)+'\n');print('\n'.join(o))

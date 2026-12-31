"""python -B practise.py   Every combination in PLAN.md, typical line, earlier dates."""
from packs import *
import pickle
F['line']=LINE;SMALL=16;LEND=(('as now','return back;'),('one more kept','return E.ready<=16?back+1:back;'),('none','return E.ready<=16?64:back;'))
a='else if((h>=9&&h<18)||h>=26)for'
EXTRA.append((a,'else if((h>=9&&h<18)||h>=26||(h<9&&count_if(hub,hub+H,[](double v){return v>=.8*Full;})<par[37]))for'))
P=[('folder 22',meter())]+[(keeping(f'{m} {l}',s,c),np.r_[meter(),float(z)]) for l,c in LEND for z in (0,2,3,4) for m,s in (('line',LINE),('shortage',SHORT))]
N=[(l,z) for l,_ in LEND for z in (0,2,3,4)]
if __name__=='__main__':
    use(True);R={}
    for W in (range(200,212),range(300,312)):
        for tag,ks,q in (('UP',UP,(2,1)),('BD',BD,(0,0))):
            r=run(P,W,ks,*q);bad=[[]]+failed(r,ks,'dev');s=score(r,ks,'dev');al=score(r,ks,'dev','all')
            print(f'\n{tag}, draws {W[0]}-{W[-1]} | refused %: line mode all, stressed (worst line) ; shortage mode all, stressed | line mode kW all, stressed | shortage kW all | missed all, stressed | over % all, stressed | other marks (line mode)\n{"folder 22 as now":28} {refusals(r,ks,0,"dev")[0][0]:.2f} {refusals(r,ks,0,"dev","stressed 19-21")[0][0]:.2f} | kW {al[0,0]:.2f} {s[0,0]:.2f} | over {al[0,3]:.3f} {s[0,3]:.3f}')
            for i,(l,z) in enumerate(N):
                j=1+2*i;f=lambda j,g:refusals(r,ks,j,'dev',g);x,y,u,v=f(j,'all'),f(j,'stressed 19-21'),f(j+1,'all'),f(j+1,'stressed 19-21')
                R.setdefault((l,z),[]).append((x[0][0],y[0][0],u[0][0],v[0][0],al[j,0],s[j,0],al[j+1,0],al[j,2],s[j,2]))
                print(f'lend {l:14} morning {z} | {x[0][0]:.2f} {y[0][0]:.2f} ({max(o[0] for o in y[1]):.2f}) ; {u[0][0]:.2f} {v[0][0]:.2f} | {al[j,0]:.2f} {s[j,0]:.2f} | {al[j+1,0]:.2f} | {al[j,2]:.2f} {s[j,2]:.2f} | {al[j,3]:.3f} {s[j,3]:.3f} | {"; ".join(b for b in bad[j] if "refus" not in b) or "pass"}',flush=True)
    print('\nWORST refusal in any group and draw set | mean kW: line all, stressed, shortage all | worst missed stressed')
    for k,v in R.items():v=np.array(v);print(f'lend {k[0]:14} morning {k[1]} | {v[:,:4].max():.2f}% {"passes" if v[:,:4].max()<=.5 else "FAILS"} | {v[:,4].mean():.2f} {v[:,5].mean():.2f} {v[:,6].mean():.2f} | {v[:,8].max():.2f}%')

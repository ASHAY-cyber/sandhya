"""python -B fair_line.py   One line on stressed evenings (line mode), with only tank-filling pumps resting, 22 kW, as in fair.py. Same dates and draws (1000 to 1011) as the final test. Line mode is folder 31's frozen controller.
Paused rickshaw charging is part of the simulator here: the hub does not charge from 19:00 to 21:00, and we assume that charging was in the line's load. 'no stores' shows what resting pumps and paused charging do alone.
95% ranges: whole weeks resampled inside each line, lines weighted equally, draws fixed."""
from fair import *
import kit
F['ours']=D.parent/'31 Refused swaps fix/frozen/line'
def ci(r,ks,j,g='stressed 19-21',B=4000):
    rng=np.random.default_rng(7);tot=np.zeros(B)
    for k in ks:
        q=X.groups(X.ALL[k],'final')[g];wk=(X.ALL[k]['day'][q]+3)//7;u,i=np.unique(wk,return_inverse=True);m=np.bincount(i,r[k][j][:,q,9].mean(0),len(u));o=np.bincount(i,r[k][j][:,q,12].mean(0),len(u));w=rng.multinomial(len(u),np.ones(len(u))/len(u),B);tot+=(w@m)/np.maximum(w@o,1e-9)
    return np.percentile(100*tot/len(ks),[2.5,97.5])
L_={}
if __name__=='__main__':
    for name,t,h in (('full kit',80,42),('typical line',55,4)):
        for tag,ks,a in (('UP',UP,(2,1)),('BD',BD,(0,0))):
            setkit(t,h,1);kit.SIZE[0]=MAINP;r=run([('folder 22',[]),('ours',[]),('shortage',[])],range(1000,1012),ks,*a);sc=score(r,ks,'final');al=score(r,ks,'final','all');e=[];w=[X.setup(k,1000)[0]['world']['cut'] for k in ks]
            for k in ks:
                q=X.groups(X.ALL[k],'final')['stressed 19-21'];Z=X.ALL[k]['Z'][q];C=X.ALL[k]['C'];x=[X.setup(k,j)[0]['world']['cut'][q] for j in range(1000,1012)];f=lambda L:np.maximum(0,L-C).sum(1).mean()/4;e.append((f(Z),np.mean([f(Z-c-K.CH) for c in x]),q.sum()))
            g=np.mean([v[:2] for v in e],0);n=sum(v[2] for v in e)
            for j,m in enumerate(('earlier controller','line mode','shortage mode')):
                p=np.mean([r[k][j][:,X.groups(X.ALL[k],'final')['all'],1].mean() for k in ks]);lo,hi=ci(r,ks,j);ref=[100*np.sum([r[k][j][:,X.groups(X.ALL[k],'final')['all'],6].sum() for k in ks])/np.sum([r[k][j][:,X.groups(X.ALL[k],'final')['all'],7].sum() for k in ks])]
                L_[f'{name} {tag} {m}']=dict(n=int(n),without=g[0],nostores=g[1],energy=sc[j,4],over=sc[j,3],missed=sc[j,2],lo=lo,hi=hi,missedAll=al[j,2],overAll=al[j,3],promise=p,plus10=sc[j,7],refused=ref[0],owed=sc[j,5])
                print(f'{name:13}{tag} {m:19}| {n} stressed: over {g[0]:.0f} kWh, no stores {g[1]:.0f}, with {sc[j,4]:.0f} | still over {sc[j,3]:.0f}% | missed {sc[j,2]:.1f}% ({lo:.1f} to {hi:.1f}) | all evenings: promise {p:.0f} kW, missed {al[j,2]:.1f}%, over {al[j,3]:.1f}% | +10 kWh {sc[j,7]:.1f}% | owed {sc[j,5]:.2f} | drivers refused {ref[0]:.2f}%',flush=True)
    (D/'data/fair_line.json').write_text(json.dumps(L_,indent=1,default=float))

"""python -B how_often.py   How often does a line really need a lot of our power BEFORE 19:00? Measured demand, with the pump and charging changes the controller sees, 34 kW pumps, 12 draws. No controller involved."""
import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'31 Refused swaps fix'))
from packs import *
use(False);X.R.D={k:X.ALL[k] for k in UP+BD}
print('Share of evenings on which the line is over its limit by at least this much, averaged over 18:00 to 19:00 (kW)')
L=(0.001,20,40,60,80,100,129.99);print(f'{"":34}'+''.join(f'{x:>9.0f}' for x in L)+'   evenings  worst hour')
for tag,ks in (('Uttar Pradesh',UP),('Bangladesh',BD)):
    for split in ('dev','final'):
        for g in ('all','stressed 19-21'):
            z=[];n=0;w=0
            for k in ks:
                q=X.groups(X.ALL[k],split)[g];n+=q.sum()
                if not q.any():continue
                net=np.stack([X.ALL[k]['Z'][q]-X.R.setup(k,d)['world']['cut'][q]*34/288-X.K.CH for d in range(1000,1012)])-X.ALL[k]['C'];h=net[...,:4].mean(-1);w=max(w,h.max());z.append([100*(h>=x).mean() for x in L])
            print(f'{tag+", "+("earlier" if split=="dev" else "later")+", "+g[:8]:34}'+''.join(f'{v:9.2f}' for v in np.mean(z,0))+f'{n:10d}{w:11.0f}',flush=True)

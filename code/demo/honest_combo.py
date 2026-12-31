"""python -B honest_combo.py   The season with the corrections of the 30 Dec self-audit added one at a time. The utility knows only the live load and the 17:45 promise (honest_season.py).
34 kW: average use of Bareilly's municipal pumps in its audit, against 62 kW rated. 'charging not counted': pausing rickshaw charging in the evening is not counted as help."""
import honest_season as Hs,io,contextlib
for n,t,h in(('full kit',80,42),('typical line',55,4)):
    for pump,chg,lab in((62,1,'62 kW pumps, paused charging counted'),(62,0,'62 kW pumps, charging not counted'),(34,1,'34 kW pumps, paused charging counted'),(34,0,'34 kW pumps, charging not counted')):
        Hs.PUMP,Hs.CHG=pump,chg
        with contextlib.redirect_stdout(io.StringIO()):o=Hs.rows(t,h)
        a=Hs.season({d:[(x[0],x[1],x[2]*0,x[3]*0,0,0,0) for x in v] for d,v in o.items()},'none')[0];b=Hs.season(o,'1745')[0];print(f'{n:13} {lab:38} {a:.1f} to {b:.1f} dark hours ({100*(1-b/a):.0f}% less)',flush=True)

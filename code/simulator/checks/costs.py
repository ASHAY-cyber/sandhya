"""Cost rows the jury asked for. Same formulas as fair.py (season_mode.cost); dark hours are read from data/fair.txt."""
import sys,re,io,contextlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'27 Demo'))
with contextlib.redirect_stdout(io.StringIO()):from season_mode import cost
F=(R/'27 Demo/data/fair.txt').read_text();H=4800
def row(lab):
    m=re.search(rf'^{re.escape(lab)}\s+help\s+(\d+) kW \| ([\d.]+) to ([\d.]+)',F,re.M);return int(m[1]),float(m[2]),float(m[3])
print('60 evenings a year. Dark hours: 150 simulated seasons, a quarter of the load must go, all 32 lines equipped\n')
for lab,a in (('step 1, pump timers',(1,0,0,0)),('typical line, no battery',(1,55,4,0)),('typical line',(1,55,4,1)),('step 2, no battery',(1,80,42,0)),('full kit',(1,80,42,1))):
    kw,z,d=row(lab);buy,y=cost(*a);s=z-d
    print(f'{lab:26} {z} to {d} dark hours | buy INR {buy/1e5:.1f} lakh a line | INR {y/H/12:.1f} a home a month, {y/H:.0f} a year | INR {y/kw:,.0f} per kW a year (kW rounded) | INR {y/H/s:.0f} a home for each dark hour avoided (hours rounded) | 32 lines: INR {buy*32/1e7:.1f} crore')
_,y=cost(1,0,0,0);kw=row('step 1, pump timers')[0]*1.
from season_mode import ann
wells,people=55,9.38e5;lines=people/24000
print(f"\nPump timers: INR {y/1e5:.2f} lakh a year for INR 6 lakh, which allows for 24 controls a line at INR 25,000 (a guess, one a street)")
print(f"Bareilly: {wells} tube wells for {people/1e5:.2f} lakh people = {lines:.0f} lines of 24,000 people = {wells/lines:.1f} wells a line, {36/lines:.1f} of them filling tanks")
mw=row('pump timers, rated')[0]
for name,k in (('average use',kw),('full rated power',mw)):
    for p,l in ((2616,'with support'),(4644,'without support')):print(f"  break-even at {name}, {k:.0f} kW, against a grid battery {l}: timers must cost under INR {k*p/ann(1.,10)/1e5:.1f} lakh a line")
mwh=22*36/55;print(f"Energy moved to midday if pumps run every evening today: 34 kW all pumps about 22 MWh, tank-filling only {mwh:.1f} MWh a year a line, {mwh*32:.0f} for 32 lines")
print(f"Timers used every day: INR {y/(mwh*1000):.1f} for each unit moved; with controller and meters INR {(y+ann(3e5,8)+.6e5)/(mwh*1000):.1f}")
fee=lambda t:2*t*60*12
print(f'Tower and cooler fee in the model, INR 12 a unit, 60 evenings: typical line INR {fee(55):,} a year, full kit INR {fee(80):,}. Swap hub: wear and recharging paid, no margin. Water department: no fee costed')
print('Full kit INR 34.5 lakh = timers 6 + tower and cooler switches 4 + swap hub 8.2 + controller and meters 3 + battery 13.3')

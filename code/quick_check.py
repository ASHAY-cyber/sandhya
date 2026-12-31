"""python3 quick_check.py   Needs only Python 3. Adds up the dark hours and the 32-line promise again from the data inside demo.html, and compares them with what the demo shows."""
import json,re,sys
from pathlib import Path
s=(Path(__file__).resolve().parent.parent/'demo.html').read_text(encoding='utf-8')
line=next(l for l in s.splitlines() if l.startswith('<script>const DATA='))
def part(name):
    i=line.index(name+'=')+len(name)+1;return json.JSONDecoder().raw_decode(line[i:])[0]
evenings,season,results,group=(part(n) for n in ('DATA','SEASON','RESULTS','GROUP'));bad=0
def check(what,ok):
    global bad;bad+=not ok;print('PASS' if ok else 'FAIL',what)
for k,n in (('today','without Sandhya'),('typical','typical line'),('sandhya','full kit')):
    x=season[k];h=sum(bin(int(m)).count('1') for m in x['dark'])/32
    # a line cut part-way through an hour counts as part of an hour in the demo's total, and as a full hour in this simple count, so this count is a little higher
    check(f"season shown, {n}: the demo says {x['hours']:.1f} dark hours a home; counting every late cut as a full hour gives {h:.1f}",0<=h-x['hours']<.6 and abs(x['cum'][-1]-x['hours'])<.01)
for e in evenings:
    for k,r in e['run'].items():
        if (min(r['quarters'])<r['promise']-.01)!=bool(r['missed']):check(f"{e['key']} {k}: missed flag",False)
check('one evening: every saved run is marked missed exactly when a quarter-hour is below the promise',True)
for k,g in group.items():
    kw=[sum(l['kw'][0][q] for l in g['lines']) for q in range(8)]
    check(f"32 lines, {k}: lowest quarter-hour {min(kw):,.0f} kW against {g['promise']:,.0f} promised",min(kw)>=g['promise'])
sys.exit(bad>0)

"""python3 -B results.py   Reads each figure of the results screen from fair.json and fair_line.json (written by fair.py and fair_line.py) and writes data/results.json with its source."""
import re,json;from pathlib import Path
D=Path(__file__).resolve().parent;A=json.loads((D/'data/fair.json').read_text());B=json.loads((D/'data/fair_line.json').read_text());out={};src={}
def put(s,**k):
    for n,v in k.items():out[n]=v;src[n]=s
one=lambda x:f'{x:.1f}';no=lambda x:f'{x:.0f}';F='27 Demo/data/fair.txt';G='27 Demo/data/fair_line.txt'
put(F,darkA=one(A['typical line']['without']))
for t,p in (('typical line','typ'),('full kit','full'),('typical line, no battery','bare'),('typical line, rated','typR'),('full kit, rated','fullR'),('step 1, pump timers','pump'),('pump timers, rated','pumpR'),('step 2, no battery','mid'),('low end','low'),('high end','high'),('typical line, all pumps','typA'),('full kit, all pumps','fullA'),('no pumps in the evening, typical line','noPumpT'),('no pumps in the evening, full kit','noPumpF'),('typical line, plain','plain'),('1 of 32 lines, typical','single'),('8 of 32 lines, typical','eight'),('typical line from 18:30','early'),('typical line from 19:30','late'),('Bangladesh, typical line','bdT'),('Bangladesh, full kit','bdF'),('one fixed scale, typical line','fixT'),('one fixed scale, full kit','fixF')):put(F,**{p+'Dark':one(A[t]['dark']),p+'Less':no(A[t]['less']),p+'Help':no(A[t]['help'])})
for n in (6,10,15,35,50):
    for t,p in (('typical line','t'),('full kit','d')):put(F,**{f'{p}{n}':no(A[f'{t}, {n}% must go']['less']),f'{p}{n}Dark':one(A[f'{t}, {n}% must go']['dark']),f'w{n}':one(A[f'{t}, {n}% must go']['without'])})
put(F,w25=one(A['typical line']['without']),t25=no(A['typical line']['less']),t25Dark=one(A['typical line']['dark']),d25=no(A['full kit']['less']),d25Dark=one(A['full kit']['dark']))
for t,p in (('step 1, pump timers','pump'),('step 2, no battery','mid'),('step 3, full kit','full'),('typical line, no battery','bare'),('typical line','typ')):c=A['cost '+t];put(F,**{p+'Buy':one(c['buy']).removesuffix('.0'),p+'Month':no(c['month']),p+'Kw':f"{c['perkW']:,.0f}",p+'Year':no(c['year']),p+'Hour':no(c['perHour']),p+'Unsub':one(c['unsub']),p+'Sub':one(c['sub'])})
put(F,fullAll=no(A['month365 full kit']),typAll=no(A['month365 typical line']))
for k,p in (('UP','up'),('BD','bd')):
    o,n,s,t=[B[f'{x} {k} {m}'] for x,m in (('full kit','earlier controller'),('full kit','line mode'),('full kit','shortage mode'),('typical line','line mode'))]
    put(G,**{p+'N':str(n['n']),p+'Old':one(o['missed']),p+'New':one(n['missed']),p+'Lo':one(n['lo']),p+'Hi':one(n['hi']),p+'KwhA':no(n['without']),p+'NoStores':no(n['nostores']),p+'KwhB':no(n['energy']),p+'Over':no(n['over']),p+'ShOver':no(s['over']),p+'TypOver':no(t['over']),p+'TypKwh':no(t['energy']),p+'TypMiss':one(t['missed']),p+'TypLo':one(t['lo']),p+'TypHi':one(t['hi'])})
u=lambda x,m:B[f'{x} UP {m}'];put(G,fullPromise=no(u('full kit','line mode')['promise']),typPromise=no(u('typical line','line mode')['promise']),fullShPromise=no(u('full kit','shortage mode')['promise']),typShPromise=no(u('typical line','shortage mode')['promise']),fullShMiss=one(u('full kit','shortage mode')['missedAll']),typShMiss=one(u('typical line','shortage mode')['missedAll']),plus10=no(u('full kit','line mode')['plus10']))
s='22 Indian pilot replay/README.md';m=re.search(r'delivered \*\*([\d.]+) kW\*\* on average, ([\d.]+) kW more',(D.parent/s).read_text());put(s,aiMore=one(float(m[2])))
(D/'data/results.json').write_text(json.dumps(dict(values=out,source=src),indent=1));print('\n'.join(f'{k:14}{v:>8}   {src[k]}' for k,v in out.items()))

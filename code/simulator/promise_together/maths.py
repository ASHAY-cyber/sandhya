"""python -B maths.py   The limits, worked out before any simulation."""
from math import comb,exp
import itertools
q=.05*.5*12/24
print(f'1. ONE MACHINE. Out on 5% of evenings, half of those a surprise, at a random quarter-hour from 18:00 to midnight: it stops before 21:00 on {100*q:.2f}% of evenings.')
print(f'   A line with 2 machines promises all it has, so any stop is a miss: {100*(1-(1-q)**2):.2f}% (simulated: 2.1 to 2.8%). Better control cannot remove this. Only spare power can.')
print('\n2. PROMISING TOGETHER. N lines, 2 machines each, equal size. Margin = share of the summed figure that is not promised. K = surprise stops.')
def tail(n,k,extra=0):return 1-sum(comb(n,i)*q**i*(1-q)**(n-i) for i in range(0,k-extra+1)) if k>=extra else 1.
print(f'{"lines":>6}{"margin that keeps misses to 1%":>34}{"the same with one more stop forced":>38}{"spare machine on each line":>30}')
def need(n,extra):return next(k for k in range(n+1) if tail(n-extra,k,extra)<=.01)/n
for N in (1,2,4,8,16,24,32,64,128):print(f'{N:6}{100*need(2*N,0):33.1f}%{100*need(2*N,1):37.1f}%{50:29}%')
print('   The margin shrinks roughly as 1/N at first, then as 1/sqrt(N) towards the average loss of 1.25%.')
print('\n3. CAN IT BE 100 TIMES BETTER? Dark hours are 29.3 without Sandhya. A typical line removes 4.1 (14%).')
print(f'   Removing all of them is 29.3/4.1 = {29.3/4.1:.1f} times better. That is the ceiling for any design. 100 times is impossible for dark hours.')
L=.98*.25*2647.837;print(f'   A quarter of the usual load on one line is {L:.0f} kW for two hours, {2*L:.0f} kWh an evening. A typical line gives 124 kW, {100*124/L:.0f}% of it.')
print('   Missed promises have no such ceiling: from 98% to under 1% when one machine fails would be about 100 times fewer.')

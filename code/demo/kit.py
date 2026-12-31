"""Pump size for everything the demo shows. 62 kW a line = rated power of Bareilly's municipal pumps (2017 energy audit, 9.38 lakh people), shared out to a line of 24,000 people.
The simulator was written with 288 kW (an invented street table). Nothing else changes, and the controller is not retuned."""
from lib import X
PUMP=62;SIZE=[PUMP];_setup=X.setup
def setup(k,w,change=None):
    def c(s,k,w):
        s['world']['cut']=s['world']['cut']*(SIZE[0]/288)
        if change:change(s,k,w)
    return _setup(k,w,c)
X.setup=setup

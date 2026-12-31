"""Shared: folder 31's rig with the frozen controllers, plus fault switches (par[40..47]) and records of what the stores could hold. With every switch at zero the results are those of folder 31 (checked in check.py)."""
import sys;from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent/'31 Refused swaps fix'))
from packs import *
import packs,morning
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;Z31=ROOT/'31 Refused swaps fix/frozen'
F.update({'line':Z31/'line','shortage':Z31/'shortage'})
EDITS=[(morning.OLD,morning.NEW),('extern "C" int simulate(',morning.HELP),
 # a store that trips: par[40] = 1 battery, 4 towers and coolers, from slot par[41]; par[42]: same for a second store
 ('if(st[8+j]<=z)e[j]=0;','if(st[8+j]<=z||(par[40]==j+1&&z>=par[41])||(par[42]==j+1&&z>=par[41]))e[j]=0;'),
 # stores emptier than they report: real energy times (1-par[43]), the controller sees the old figure
 ('int z=t-48;double L=x[z],ch=0;','int z=t-48;double L=x[z],ch=0;if(z==0)for(int j=0;j<4;j++)e[j]*=1-par[43];'),
 ('E.power[j]=min(pow[j],rate/(S-k)*e[j]);E.energy[j]=e[j];','{const double sh=j<4?1-par[43]:1;E.power[j]=min(pow[j],rate/(S-k)*e[j]/sh);E.energy[j]=e[j]/sh;}'),
 # half of the lent packs (share par[44]) are taken back at 19:00
 ('r[8]+=held[j];\n            }','r[8]+=held[j];\n            }\n            if(t==52&&par[44]>0){int n=count(held,held+H,true),k=int(ceil(par[44]*n));for(int j=0;j<H&&k>0;j++)if(held[j]){held[j]=false;k--;}}'),
 # the meter: late by par[45] more readings, frozen from reading par[46], drifting to par[47] kW by midnight
 ('T:rd[5*z+k];see+=','T:rd[max(0,min(5*z+k-int(par[45]),par[46]>0?int(par[46]):999))];see+=par[47]*(5*z+k)/120.;see+='),
 # what the stores can hold evenly from now to 21:00, at 19:00 and 20:00: [56] stationary [57] packs, [58] [59] the same an hour later
 ('double full=0;for(double p:E.power)full+=p;','double full=0;for(double p:E.power)full+=p;if(k==0&&(z==4||z==8)){int c=z==4?56:58;for(int j=0;j<5;j++)r[c+(j==4)]+=min(E.power[j],E.energy[j]*4/(12-z));}')]
packs.CT[:]+=EDITS
def par(**k):
    p=np.zeros(48);N=dict(steer=31,sign=35,total=36,trip=40,at=41,trip2=42,empty=43,packs=44,late=45,frozen=46,drift=47)
    for a,b in k.items():p[N[a]]=b
    return p
PL=(('UP',UP,(2,1)),('BD',BD,(0,0)));KITS=(('full kit',False),('typical line',True))
def sel(ks,split,g='all'):return {k:X.groups(X.ALL[k],split)[g] for k in ks}
def each(ks,f):return float(np.mean([f(k) for k in ks]))
def policy(name,src,*subs):
    t=(Path(src)/'policy.hpp').read_text()
    for a,b in subs:assert t.count(a)==1,a;t=t.replace(a,b)
    d=VAR/name.replace(' ','_');d.mkdir(exist_ok=True);(d/'policy.hpp').write_text(t);F[name]=d;return name

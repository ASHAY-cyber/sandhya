"""The one change to the simulator: between 06:00 and 09:00 the hub asks the controller whether to charge. Controllers without a morning() rule are unchanged."""
OLD='else if((h>=9&&h<18)||h>=26)for'
NEW='else if((h>=9&&h<18)||h>=26||(h<9&&morning(policy,count_if(hub,hub+H,[](double v){return v>=.8*Full;}),0)))for'
HELP='template<class P> auto morning(P& p,int usable,int)->decltype(p.morning(usable)){return p.morning(usable);}\ntemplate<class P> bool morning(P&,int,long){return false;}\nextern "C" int simulate('
def edit(s):
    for a,b in ((OLD,NEW),('extern "C" int simulate(',HELP)):assert s.count(a)==1,a;s=s.replace(a,b)
    return s

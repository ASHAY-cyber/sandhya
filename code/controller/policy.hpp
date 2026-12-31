// SANDHYA, fourth controller: the third one (folder 29), and on small hubs one more pack stays with the drivers and packs recharge from 06:00 (folder 31, see keep and morning).
// The third: Folder 26's controller with its two on/off switches made gradual.
// Switch 1: a need even 1 W beyond what the stores can give made it hold back almost everything.
//   Now it holds back in proportion: 2 kW for each kW the need is beyond us (`gain`; `band` could leave a margin, but 0 was chosen).
// Switch 2: any overload at all, even 5 Wh, turned holding back on for the rest of the evening.
//   Now it counts the energy over the limit from its own readings, and holds back fully only once that reaches 15 kWh (`full`).
// Before 19:00 it never holds back.
#pragma once
#define Policy Second
// SANDHYA, second controller. Same equipment, same flat 19:00-21:00 promise, no packs taken from drivers.
// One principle: act on what has happened, not on an estimate sitting near a threshold.
// 1 PROMISE (17:45): folder 22's AI figure, never below `least` of what the stores could hold for two hours.
// 2 DEFEND: until the line has actually gone over its limit tonight, give it everything it needs, as folder 22 does.
// 3 HOLD: once it has gone over, defend it again whenever the stores can cover all of the excess.
//   When they cannot, spend only what keeps the promise payable to 21:00. Packs count for `early` before 19:00 and `trust` after.
// 4 AFTER A SHORT QUARTER-HOUR: if the line has gone over, keep paying what the stores can sustain to 21:00.
//   If it has not, save the stores for the line, except packs that cannot help after 21:00: those keep paying.
#include "evening.hpp"
#include <algorithm>
struct Policy {
    double least=.25,early=.5,trust=.7; bool broken=false;
    Policy(const double*){}
    // The engine's own order: packs first when they are useless after 21:00, then the store that lasts longest.
    static void draw(double want,const double* rated,double* en,bool packsFirst){
        double pw[5],out[5]={},avail=0,lo=0,hi=3;int n=packsFirst?4:5;for(int j=0;j<5;j++)pw[j]=std::min(rated[j],4*en[j]);
        if(packsFirst){out[4]=std::min(want,pw[4]);want-=out[4];}
        for(int j=0;j<n;j++)avail+=pw[j];
        want=std::min(want,avail);
        if(want>0){
            for(int k=0;k<37;k++){double t=(lo+hi)/2,g=0;for(int j=0;j<n;j++)g+=std::clamp(4*(en[j]-t*rated[j]),0.,pw[j]);(g>=want?lo:hi)=t;}
            for(int j=0;j<n;j++)out[j]=std::clamp(4*(en[j]-hi*rated[j]),0.,pw[j]);
        }
        for(int j=0;j<5;j++)en[j]=std::max(0.,en[j]-out[j]/4);
    }
    double offer(const Evening& E){broken=false;return E.i<10?E.refOffer:std::max(E.refOffer,least*std::min(E.kwMax,E.kwhMax/2));}
    int keep(const Evening& E,int back){return E.ready<=16?back+1:back;}     // a hub with few packs keeps one more for drivers: with 6 drivers the reader's margin is often one short
    bool morning(int usable){return usable<3;}                              // 06:00 to 09:00: recharge returned packs while fewer than 3 are at 80%
    double afterBreak(const Evening& E,double need,double ref){
        int s=E.slot;double top=0;for(int k=s+1;k<24;k++)top=std::max(top,E.f[k]);
        if(top*E.load/std::max(1.,E.f[s])<=E.cap)return ref;              // the line will not need the stores later: keep going
        double pay=0;
        if(E.overYet){for(int j=0;j<5;j++)pay+=std::min(E.power[j],E.energy[j]*4/(12-s));}
        else if(!E.tight)pay=E.power[4];
        return std::max(std::max(0.,need),std::min(E.pledge,pay));
    }
    double want(const Evening& E,double ref){
        int s=E.slot;double need=E.load-E.cap,all=0;
        if(E.pledge<=1e-6||s>11)return ref;
        if(s>4&&E.got[s-1]<E.pledge-1e-6)broken=true;
        if(broken)return afterBreak(E,need,ref);
        for(double p:E.power)all+=p;
        if(s==11||!E.overYet||need<=all)return ref;
        double lo=s<4?0:E.pledge,hi=ref,hours=s<4?2:(11-s)/4.;
        auto payable=[&](double g){                                       // a flat P lasts `hours` exactly when sum of min(kW, kWh/hours) >= P
            double en[5];std::copy(E.energy,E.energy+5,en);draw(g,E.rated,en,s>=4&&!E.tight);
            double sum=s<4?2*early*E.lent:trust*std::min(E.rated[4],en[4]/hours);for(int j=0;j<4;j++)sum+=std::min(E.rated[j],en[j]/hours);
            return sum>=E.pledge+1e-6;};
        if(payable(hi))return hi;
        for(int k=0;k<30;k++){double x=(lo+hi)/2;(payable(x)?lo:hi)=x;}
        return lo;
    }
    double charge(const Evening&,double frac){return frac;}
    void finish(const Evening&,double,const double*){}
};

#undef Policy
struct Policy:Second{
    double band=0,gain=2,full=15;                               // chosen on earlier dates, see PLAN.md
    static constexpr double METER=.02;                          // ask for 20 W more than the reading says
    double over=0,sum=0;int calls=0,slot=99,night=-1;           // tonight's own log: kWh over so far, and the running quarter-hour
    Policy(const double* p):Second(p){if(p[0]>0){band=p[1];gain=p[2];full=p[3];}}
    double want(const Evening& E,double ref){
        if(E.i!=night||E.slot<slot){night=E.i;over=sum=0;calls=0;slot=E.slot;}
        if(E.slot!=slot){if(calls)over+=std::max(0.,sum/calls)/4;sum=0;calls=0;slot=E.slot;}
        double all=0;for(double x:E.power)all+=x;
        double give=decide(E,ref,all);
        sum+=E.tonight[E.slot]-E.cap-std::min(std::max(0.,give),all);calls++;
        return give;}
    double decide(const Evening& E,double ref,double all){
        double need=E.load-E.cap+METER;if(need>METER)ref=std::max(ref,need);
        Evening A=E,B=E;A.overYet=false;B.overYet=true;
        double defend=Second::want(A,ref);if(E.slot<4||E.slot>11)return defend;
        double hold=std::max(Second::want(B,ref),std::min(need,all)-gain*std::max(0.,need-all-band));
        return defend+std::min(1.,over/full)*(hold-defend);}
};

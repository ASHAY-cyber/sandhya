#pragma once
#include "evening.hpp"
#include <algorithm>
// Shortage mode. When the utility says the whole state is short, give everything that is spare, evenly, from 19:00 to 21:00. No settings.
// Promise at 17:45: what the working towers, coolers and battery can hold for two hours, or the AI figure if that is higher.
// Packs: only those the pack reader says drivers will not need. They come on top.
struct Policy {
    Policy(const double*){}
    double offer(const Evening& E){return std::max(E.refOffer,E.firm);}
    int keep(const Evening& E,int back){return E.ready<=16?back+1:back;}     // a hub with few packs keeps one more for drivers: with 6 drivers the reader's margin is often one short
    bool morning(int usable){return usable<3;}                              // 06:00 to 09:00: recharge returned packs while fewer than 3 are at 80%
    double want(const Evening& E,double){
        if(E.slot<4||E.slot>11)return 0;
        double give=0;for(int j=0;j<5;j++)give+=std::min(E.power[j],E.energy[j]*4/(12-E.slot));
        return std::max(E.pledge,give);}                                 // within a quarter-hour `give` drifts down as energy is spent, so the promise is the floor
    double charge(const Evening&,double f){return f;}
    void finish(const Evening&,double,const double*){}
};

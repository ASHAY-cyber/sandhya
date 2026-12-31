#pragma once
#include "evening.hpp"
#include <algorithm>
// Shortage mode. When the utility says the whole state is short, give everything that is spare, evenly, from 19:00 to 21:00. No settings.
// Promise at 17:45: what the working towers, coolers and battery can hold for two hours, or the AI figure if that is higher.
// Folder 33: the utility gets one figure for a group of lines, so a line that loses a machine keeps spending its other stores evenly.
// Packs: only those the pack reader says drivers will not need. They come on top.
struct Policy {
    Policy(const double*){}
    double offer(const Evening& E){return std::max(E.refOffer,E.firm);}
    int keep(const Evening& E,int back){return E.ready<=16?back+1:back;}     // a hub with few packs keeps one more for drivers: with 6 drivers the reader's margin is often one short
    bool morning(int usable){return usable<3;}                              // 06:00 to 09:00: recharge returned packs while fewer than 3 are at 80%
    int slot=-1,calls=0,last=1;                                              // readings so far in this quarter-hour, and in the one before: tells the time left
    double want(const Evening& E,double){
        if(E.slot!=slot){if(calls)last=calls;calls=0;slot=E.slot;}
        double left=(12-E.slot-double(std::min(calls,last-1))/last)/4;calls++;      // hours to 21:00
        if(E.slot<4||E.slot>11)return 0;
        double give=0;for(int j=0;j<5;j++)give+=std::min(E.power[j],E.energy[j]/left);
        return give>=.98*E.pledge?std::max(E.pledge,give):give;}             // a machine has stopped: do not drain the others, the group's margin covers it
    double charge(const Evening&,double f){return f;}
    void finish(const Evening&,double,const double*){}
};

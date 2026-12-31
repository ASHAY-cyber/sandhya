#pragma once
#include "evening.hpp"
// Plain schedule, no AI and no swap hub: at 17:45 promise what the working towers, coolers and battery can hold for two hours, then pay it evenly from 19:00 to 21:00. It never looks at the line's meter.
struct Policy {
    Policy(const double*){}
    double offer(const Evening& E){return E.firm;}
    int keep(const Evening&,int back){return back;}
    double want(const Evening& E,double){return E.slot>=4&&E.slot<12?E.pledge:0.;}
    double charge(const Evening&,double f){return f;}
    void finish(const Evening&,double,const double*){}
};

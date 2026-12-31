// Everything a policy is allowed to see. The bench fills it; nothing here is from the future.
#pragma once
#include <cmath>
struct Evening {
    int i=0;                      // evening number (row). Past rows 0..i-1
    double h=0; int slot=-1;      // clock; slot 0 = 18:00, 4 = 19:00, 11 = 20:45, 23 = 23:45. -1 before 18:00
    double cap=0;                 // the line's limit, kW
    const double* f=nullptr;      // 24 forecast net loads for tonight, made at 17:45
    bool fallback=false;          // the learned forecast was thrown away, f is the five-day rule
    const double* f74=nullptr;    // the five-day rule redone at 18:45. Null before 18:45
    const double* aux=nullptr; int naux=0; // your own columns for tonight, from aux.npz (must be known at 17:45)
    const double* nights=nullptr; // [row*24+slot] actual net load. Past rows, and tonight up to `slot`. NaN otherwise
    const double* paths=nullptr;  // [row*72+..]: 0-23 actual, 24-47 forecast, 48-71 rule. USE ROWS < i ONLY (for tonight use f)
    const double* tonight=nullptr;// nights + i*24
    double load=0;                // this quarter-hour's net load
    double power[5]={},energy[5]={},rated[5]={}; // stores 0-2 batteries (one present), 3 partner, 4 lent packs. Before 18:00 slot 4 is 0
    double firm=0,kwMax=0,kwhMax=0; int lent=0,ready=0,held=0; // at 17:45: sum of min(kW, kWh/2h); total kW; total kWh; packs lent
    bool tight=false;             // true: no hub recharge from 21:00, packs may support until midnight
    double refOffer=0,pledge=0;   // the reference AI's promise; the promise in force
    bool overYet=false;           // the line has already gone over its limit tonight
    const double* got=nullptr; double gotNow=0; // discharge in earlier slots tonight; this slot
    double past(int j,int s)const{return paths[j*72+s];}                        // actual net load on past row j
    double pastForecast(int j,int s)const{return paths[j*72+(fallback?48:24)+s];}
};

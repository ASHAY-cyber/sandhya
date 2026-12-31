// A small check of the submitted controller. Needs only a C++17 compiler, no data and no trained model:
//   c++ -std=c++17 -I controller controller_check.cpp -o check && ./check
// It runs one shortage evening on a typical line, 18:45 to 21:00, with invented store levels, first with everything working, then with the battery stopping at 19:30.
#include "controller/policy.hpp"
#define Policy Shortage
#include "simulator/promise_together/controller/shortage/policy.hpp"
#undef Policy
#include <cstdio>
int bad=0;
void check(const char* what,bool ok){printf("%s  %s\n",ok?"PASS":"FAIL",what);bad+=!ok;}
double lowest(bool stop,double& promise){              // the controller asks; this loop plays the stores
    const double cfg[50]={};Shortage c(cfg);Evening e{};double got[24]={},low=1e9;
    double kw[5]={50,0,0,55,0},kwh[5]={94,0,0,110,0};
    e.got=got;e.ready=4;e.firm=94/2.+55;e.refOffer=45;promise=e.pledge=c.offer(e);
    for(int z=3;z<12;z++){                             // from 18:45, so the controller has learned how often it is called
        if(stop&&z==6)kw[0]=kwh[0]=0;
        double out=0;
        for(int k=0;k<5;k++){                          // the meter is read five times in each quarter-hour
            e.slot=z;for(int j=0;j<5;j++){e.power[j]=std::min(kw[j],kwh[j]*20);e.energy[j]=kwh[j];}
            double left=(12-z-k/5.)/4,want=c.want(e,0),all=0,share[5];for(int j=0;j<5;j++)all+=share[j]=std::min(e.power[j],kwh[j]/left);
            double give=std::min(want,all);out+=give/5;
            for(int j=0;j<5;j++)if(all>0)kwh[j]=std::max(0.,kwh[j]-give*share[j]/all/20);
        }
        got[z]=out;if(z<4)continue;low=std::min(low,out);printf("   %d:%02d  %.0f kW\n",18+z/4,z%4*15,out);
    }
    return low;
}
int main(){
    double p;puts("Shortage evening, everything working");double a=lowest(false,p);printf("   promised %.0f kW\n",p);
    check("the promise is kept in every quarter-hour",a>=p-.5);
    puts("The battery stops at 19:30");double b=lowest(true,p);
    check("one line alone now misses its promise",b<p-.5);
    check("the towers and coolers keep going evenly to 21:00, so the other lines can cover the rest",b>50);
    const double cfg[50]={};Policy line(cfg);Evening e{};e.ready=4;check("a small hub keeps one more pack for drivers (2 becomes 3)",line.keep(e,2)==3);
    e.ready=42;check("a large hub does not (2 stays 2)",line.keep(e,2)==2);
    return bad>0;
}

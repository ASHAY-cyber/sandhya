// Learns, for each store, how much energy really comes out for each kWh the gauge says has gone. Runs on the controller. No outside data.
// Each evening: metered energy out / fall on the gauge. The correction is the running average of that ratio. Evenings with little use, or a stop, are skipped.
#pragma once
#include <algorithm>
struct Gauge {
    double c[4]={1,1,1,1},first[4]={},out[4]={};int n[4]={};
    void start(int j,double shown){first[j]=shown;out[j]=0;}
    void used(int j,double metered){out[j]+=metered;}
    void night(int j,double shown,double size,bool stopped){
        double fall=first[j]-shown;if(stopped||fall<.15*size)return;
        double w=std::max(.1,1./++n[j]);c[j]=std::clamp(c[j]+w*(out[j]/fall-c[j]),.6,1.2);}
};

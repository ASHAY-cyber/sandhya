// Deterministic count-reserve planner replay. One call per feeder, draw and policy.
// Doubles throughout. Each input row represents one retained calendar day.
#include <algorithm>
#include <cmath>
#include <array>
#include <numeric>
#include <vector>
using namespace std;
constexpr int N=64,H=42;
constexpr double Full=4.6,dt=.25;
double capacity(const double* load,double cap,double pw,double en){
    double z[8],off=0,all=0;
    for(int i=0;i<24;i++){
        double d=max(0.,load[i]-cap);
        if(d>pw+1.e-7)return -1;
        if(i>=4&&i<12)z[i-4]=d;else off+=d;
        all+=d;
    }
    if(all>4*en+1.e-7)return -1;
    sort(z,z+8,greater<double>());
    double bound=min(pw,en*.5);
    for(int j=0;j<8;j++){bound=min(bound,(4*en-off)/(8-j)); off+=z[j];}
    return max(0.,bound);
}
double shareout(double need,double *power,double *energy,double *out){
    int order[5]={0,1,2,3,4};
    double tot=0,e=0,ratio[5];
    for(int i=0;i<5;i++){
        energy[i]=max(0.,energy[i]);power[i]=min(power[i],4*energy[i]);
        ratio[i]=energy[i]>0?power[i]/energy[i]:0;
        tot+=power[i];e+=energy[i];
    }
    sort(order,order+5,[&](int i,int j){return ratio[i]<ratio[j];});
    double got=min(tot,max(need,0.)),rem=got;
    for(int i:order){
        out[i]=min(power[i],max(0.,rem)*energy[i]/max(e,1e-10));
        rem-=out[i];e-=energy[i];
    }
    return got;
}

// Draw first from the stores with longest time left at full power.
// At the level tau, each store can release at most P and 4*(E - tau*P).
// When a short-window hub closes at 21:00 spend that expiring resource first.
double preserve(double need,double *power,double *energy,double *out,bool early){
    double want=max(0.,need),available=0,lo=0,hi=3;
    int n=early?4:5;
    if(early){out[4]=min(want,power[4]);want-=out[4];}
    for(int j=0;j<n;j++)available+=max(0.,min(power[j],4*energy[j]));
    want=min(available,want);
    if(want>0){
        for(int step=0;step<37;step++){
            double tau=(lo+hi)*.5,q=0;
            for(int j=0;j<n;j++)q+=clamp(4*(energy[j]-tau*power[j]),0.,power[j]);
            if(q>=want)lo=tau;else hi=tau;
        }
        for(int j=0;j<n;j++)out[j]=clamp(4*(energy[j]-hi*power[j]),0.,power[j]);
    }else fill(out,out+n,0.);
    double got=accumulate(out,out+5,0.);
    if(abs(got-want-(early?out[4]:0.))>1e-6)abort();
    for(int j=0;j<5;j++)if(out[j]<-1e-8||out[j]>power[j]+1e-8||out[j]>4*energy[j]+1e-7)abort();
    return got;
}
double preserve_(double need,double *power,double *energy,double *out,bool early,double rate){
    double want=max(0.,need),available=0,lo=0,hi=3;
    int n=early?4:5;
    if(early){out[4]=min(want,power[4]);want-=out[4];}
    for(int j=0;j<n;j++)available+=max(0.,min(power[j],rate*energy[j]));
    want=min(available,want);
    if(want>0){
        for(int step=0;step<37;step++){
            double tau=(lo+hi)*.5,q=0;
            for(int j=0;j<n;j++)q+=clamp(rate*(energy[j]-tau*power[j]),0.,power[j]);
            if(q>=want)lo=tau;else hi=tau;
        }
        for(int j=0;j<n;j++)out[j]=clamp(rate*(energy[j]-hi*power[j]),0.,power[j]);
    }else fill(out,out+n,0.);
    double got=accumulate(out,out+5,0.);
    if(abs(got-want-(early?out[4]:0.))>1e-6)abort();
    for(int j=0;j<5;j++)if(out[j]<-1e-8||out[j]>power[j]+1e-8||out[j]>rate*energy[j]+1e-7)abort();
    return got;
}
#include "reader.hpp"
#include "evening.hpp"
#include "policy.hpp"
extern "C" int simulate(int variant, double margin,double scale, const double* reserve,int model,int n,int mode,double dial,double ceiling,double cap,const double *paths,
    const double *drv,const double *init,const double *stores,const double *room,const double *f74,const double *aux,int naux,const double *par,double *results){
    Policy policy(par); Evening E; vector<double> seen(n*24,NAN),known(n*72,NAN),line(n*24,NAN);double ftonight[24],fl74[24];vector<double> auxt(max(1,naux));
    Reader reader; // A separate history for this city, world and policy.
    double hub[H],road[N];fill(hub,hub+H,Full);copy(init,init+N,road);
    double low[N];copy(init+N,init+2*N,low);
    vector<int> history[2];
    for(int i=0;i<n;i++){
        auto dr=drv+i*N*3; auto st=stores+i*12; auto x=paths+i*24*3;
        double *r=results+i*64;
        bool denied[N]={},requested[N]={},held[H]={};
        double e[5]={};double pp=0;E=Evening();E.i=i;E.cap=cap;copy(aux+i*naux,aux+(i+1)*naux,auxt.begin());E.nights=line.data();E.paths=known.data();E.aux=nullptr;E.naux=0;double got18[24]={};E.got=got18;
        for(int j=0;j<4;j++){e[j]=st[j];pp+=st[4+j];}
        int m=1,swaps[2]={};double offer=0;
        int back[2];
        for(int j=0;j<2;j++){
            if(i<15)back[j]=j==0?13:21;
            else{
                auto &hs=history[j];vector<int> a(hs.end()-min(i,60),hs.end());sort(a.begin(),a.end());
                double qi=.95*(a.size()-1);int q=floor(qi);
                back[j]=ceil(a[q]+(qi-q)*(a[q+1]-a[q]));
            }
        }
        for(int t=0;t<96;t++){
            double h=6+t*dt;
            if(t==47||t==51){
                m=room[i*2+(t==51)]>0?1:0;
                if(model)back[m]=reader.reserve(i,h,m,road,dr,denied,init+(i+2)*N);
                int ready[H],nr=0;
                for(int j=0;j<H;j++)if(hub[j]>=.9*Full-(19-h)*1.7)ready[nr++]=j;
                E.h=h;E.tight=m;E.ready=nr;E.fallback=room[2*n+i]>0;copy(x+(E.fallback?48:24),x+(E.fallback?48:24)+24,ftonight);E.f=ftonight;fill(fl74,fl74+24,NAN);if(t==51)copy(f74+i*24,f74+i*24+24,fl74);E.f74=t==51?fl74:nullptr;E.pledge=offer;for(int j=0;j<4;j++){E.power[j]=st[4+j];E.energy[j]=e[j];}back[m]=clamp(policy.keep(E,back[m]),0,H);
                sort(ready,ready+nr,[&](int a,int b){return hub[a]>hub[b]||(hub[a]==hub[b]&&a<b);});
                int lent=max(0,nr-back[m]);fill(held,held+H,false);
                for(int j=0;j<lent;j++)held[ready[j]]=true;
                if(t==47){
                    double pw=pp+lent*2,en=accumulate(e,e+4,0.)+lent*.95*Full,mx=min(pw,en/2);
                    // Features end at 17:45. No 18:45 outcomes are used.
                    double firm=0.,maxunit=0.;
                    for(int j=0;j<4;j++){
                        double u=min(st[j+4],.5*st[j]);
                        firm+=u; if(j<3)maxunit=max(maxunit,u);
                    }
                    r[13]=firm;r[14]=lent;r[15]=m;r[16]=back[0];r[17]=back[1];
                    r[18]=nr;r[19]=r[5];
                    for(double a:hub){ r[20]+=a>=.9*Full; r[21]+=a/Full; }
                    for(int q=0;q<N;q++){
                        if(init[(i+2)*N+q]>.5)continue; // silent
                        r[22]+=1;
                        if(h<dr[q]||h>=dr[N+q])continue;
                        r[23]+=1;
                        r[24]+=road[q]<.4*Full;
                        r[25]+=road[q]<.55*Full;
                    }
                    r[26]=*max_element(x+24,x+28)-cap;
                    r[27]=*max_element(x+36,x+42)-cap;
                    r[28]=reserve[i*2];
                    if(mode==0)offer=dial;
                    else if(mode==1)offer=dial*mx;
                    else if(dial<0)offer=0;
                    else if(dial==1)offer=mx;
                    else if(i<10)offer=.8*mx;
                    else{
                        // last 24 fields are rule forecast, first 24 are true demand
                        bool fallback=room[2*n+i]>0;int id=fallback?48:24;
                        int mem=80;
                        double bounds[200],tmp[24];int count=0;
                        for(int j=max(0,i-mem);j<i;j++){
                            auto prev=paths+j*72;
                            for(int k=0;k<24;k++)tmp[k]=x[id+k]*clamp(prev[k]/max(prev[id+k],1.),.5,2.);
                            double v=capacity(tmp,cap,pw,en);
                            if(v>=0)bounds[count++]=v;
                        }
                        double a=fallback?.09:dial;
                        if(count){int p=int(a*count);nth_element(bounds,bounds+p,bounds+count);offer=bounds[p];}else offer=0;
                    }
                    if(mode>=2)offer=min(offer,ceiling*mx);
                    if(variant>=2){
                        // Physical limit accounts for power and energy on each device.
                        double possible=firm+2*lent;
                        double limit=possible-margin;
                        if(variant>=5 && i>=10){
                            // Don't discard early load on evenings with infeasible later peaks.
                            bool fallback=room[2*n+i]>0;int id=fallback?48:24;
                            int mem=80;
                            double draw[200];int k=0;
                            for(int j=max(0,i-mem);j<i;j++){
                                auto prev=paths+j*72;double val=0;
                                for(int u=0;u<4;u++)val+=.25*clamp(
                                    x[id+u]*clamp(prev[u]/max(prev[id+u],1.),.5,2.)-cap,0.,pp);
                                if(variant==7){
                                    for(int u=4;u<12;u++)val+=.25*clamp(
                                      x[id+u]*clamp(prev[u]/max(prev[id+u],1.),.5,2.)-cap-possible,0.,pw);
                                }
                                draw[k++]=val;
                            }
                            int l=int(k*(variant==5?.85:.95));
                            nth_element(draw,draw+l,draw+k);
                            limit-=draw[l]*.5;
                        }
                        if(variant==4)limit=possible-maxunit-margin;
                        // Optional explicit abstention, using a 17:45 pre-window stress score.
                        if(scale>0 && r[28]>scale)limit=0.;
                        offer=max(0.,min(offer,limit));
                    }
                    E.lent=lent;E.firm=0;for(int j=0;j<4;j++)E.firm+=min(st[j+4],.5*st[j]);E.kwMax=pw;E.kwhMax=en;E.refOffer=offer;offer=max(0.,policy.offer(E));E.pledge=offer;
                    r[1]=r[2]=offer;
                }
            }
            if(t==52 && variant>0){
                // At 19:00 recheck availability, preserving the earlier swap reserve.
                int ready[H],nr=0;
                for(int j=0;j<H;j++)if(hub[j]>=.9*Full-1.e-9)ready[nr++]=j;
                sort(ready,ready+nr,[&](int a,int b){return hub[a]>hub[b]||(hub[a]==hub[b]&&a<b);});
                fill(held,held+H,false);
                for(int j=0;j<max(0,nr-back[m]);j++)held[ready[j]]=true;
            }
            if(t==52)for(int j=0;j<H;j++){
                if(hub[j]<.9*Full-1e-9)held[j]=false;
                r[8]+=held[j];
            }
            for(int q=0;q<N;q++){
                if(denied[q]||h<dr[q]||h>=dr[N+q])continue;
                double used=min(road[q],dr[2*N+q]*dt);
                road[q]-=used;
                if(model)reader.travel(q,h,used);
                if(road[q]>=low[q]*Full)continue;
                r[5]++;requested[q]=true;if(model)reader.ask(q,h);
                if(h>=19){swaps[1]++;swaps[0]+=h<22.5;}
                int j=-1;
                for(int l=0;l<H;l++){
                    if(h>=19&&h<(m==0?21:26)&&held[l])continue;
                    if(j<0||hub[l]>hub[j])j=l;
                }
                if(j<0||hub[j]<.8*Full)j=max_element(hub,hub+H)-hub;
                if(hub[j]<.8*Full){r[6]++;denied[q]=true;continue;}
                if(model)reader.accept(q,road[q]);
                swap(road[q],hub[j]);held[j]=false;
            }
            if(t>=48&&t<72){
                int z=t-48;double L=x[z],ch=0;
                for(int j=0;j<4;j++)if(st[8+j]<=z)e[j]=0;
                const int know=int(par[30]);const double* rd=aux+i*naux;      // rd[0] = 17:57 reading, rd[1+5z+k] = reading k of quarter z
                if(par[34]>0&&z<4)L=cap+par[34];
                const int S=know==2?5:1;const double rate=4*S;double gotq=0,chq=0,tail=0;
                for(int k=0;k<S;k++){
                    double pow[5]={50,50,50,80,0},out[5]={};e[4]=0;const double T=know==2?(par[34]>0&&z<4?L:rd[1+5*z+k]):L;   // true load of this step
                    if(h>=19&&(h<21||m==1))for(int j=0;j<H;j++)if(held[j]){pow[4]+=min(2.,rate*hub[j]);e[4]+=hub[j];}
                    double see=know==0||(par[34]>0&&z<4)?T:rd[5*z+k];see+=par[33];const double base=see;
                    if(know==2&&par[31]>0&&k>0)see=cap+(tail+(S-k)*(see-cap))/(S-k);  // tail = sum of (load+charge-help-limit) so far this quarter
                    if(par[32]>0)see+=par[32];
                    double want=max(h>=19&&h<21?offer:0.,see-cap);
                    seen[i*24+z]=base;E.h=h;E.slot=z;E.load=see;line[i*24+z]=base;E.tonight=line.data()+i*24;E.f74=z>=3?fl74:nullptr;for(int j=0;j<5;j++){E.power[j]=min(pow[j],rate/(S-k)*e[j]);E.energy[j]=e[j];E.rated[j]=pow[j];}E.held=count(held,held+H,true);E.overYet=r[3]>0;E.tight=m;
                    double full=0;for(double p:E.power)full+=p;
                    want=max(0.,policy.want(E,want));
                    if(z<12&&see-cap>full){if(see-cap<full+10)r[45]+=1./S;if(want<full-1e-6)r[49]+=(full-want)*dt/S;}
                    double got=variant?preserve_(want,pow,e,out,!m,rate):shareout(want,pow,e,out);
                    if(t==59&&k==0)r[29]=count(held,held+H,true);
                    if(t<52)r[30]+=got*.25/S;
                    if(t==52&&k==0)r[31]=count(held,held+H,true);
                    for(int j=0;j<4;j++)e[j]-=out[j]*dt/S;
                    if(out[4]>0)for(int j=0;j<H;j++)if(held[j])hub[j]=max(0.,hub[j]-min(2.,rate*hub[j])*(out[4]/pow[4]/rate));
                    double c=0;
                    if(h<19||(h>=21&&m==0)){
                        double kw=0;for(double a:hub)kw+=min(Full-a,.425/S);
                        kw*=rate/.85;
                        double frac=kw>0?min(1.,max(0.,.98*cap-base)/kw):0;E.gotNow=got;frac=clamp(policy.charge(E,frac),0.,frac);
                        for(double& a:hub)a+=frac*min(Full-a,.425/S);
                        c=frac*kw;
                    }
                    gotq+=got/S;chq+=c/S;tail+=T+c-got-cap;const double x3=T+c-got-cap;if(x3>1e-6){r[43]=1;r[44]=max(r[44],x3);}
                }
                double got=gotq;ch=chq;
                double excess=max(0.,L+ch-got-cap);
                got18[z]=got;
                if(excess>1e-6){r[3]=1;r[40]++;r[41]=max(r[41],excess);if(h>=19&&h<21)r[42]+=excess*.25;}
                r[4]+=excess*.25;
                if(h>=19&&h<21){r[0]+=min(offer,got)/8;r[2]=min(r[2],got);r[32+t-52]=got;if(offer>1e-6){r[46]+=max(0.,offer-got)/4;r[47]+=got<offer-1e-6;r[48]+=got<1e-6;}}
            }
            else if((h>=9&&h<18)||h>=26)for(double& a:hub)a=min(Full,a+.425);
        }
        if(model)reader.finish(i);
        r[12]=offer>1.e-6;r[7]=count(requested,requested+N,true);r[9]=offer>r[2]+1.e-6;r[11]=dial;
        copy(x,x+72,known.begin()+i*72);copy(x,x+24,line.begin()+i*24);double rc[64];copy(r,r+64,rc);policy.finish(E,offer,rc);
        for(int j=0;j<2;j++)history[j].push_back(swaps[j]);
        if(r[6]>r[7]||r[0]>r[1]+1e-6||r[2]>r[0]+1e-6)return i+1;
    }
    return 0;
}

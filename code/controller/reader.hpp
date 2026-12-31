// Online logistic pack reader for the Indian replay. Port of folder 17's
// revised.py with no practice seed and settings.json z = 0.5. Store only
// 90 retained days. Each driver contributes a binary target per horizon.
#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <vector>

struct Reader {
    static constexpr int drivers=64, days=90;
    static constexpr double full=4.6;
    using Vec=std::array<double,7>;
    struct Record {Vec x{}; bool y[2]{};};
    std::vector<Record> history;
    Record today[drivers]{};
    double low[drivers],last[drivers],use[drivers];
    double observedLow[drivers]{},observedLast[drivers]{},took[drivers]{};
    bool silent[drivers]{},trained=false;
    Vec mean{},sd{},w[2]{};
    Reader(){
        history.reserve(days*drivers);
        std::fill(low,low+drivers,.2);
        std::fill(last,last+drivers,20.5);
        std::fill(use,use+drivers,4.2);
        std::fill(observedLow,observedLow+drivers,-1.);
    }
    void travel(int q,double h,double kwh){
        observedLast[q]=h;took[q]+=kwh;
    }
    void ask(int q,double h){
        if(h>=19.){today[q].y[1]=true;if(h<22.5)today[q].y[0]=true;}
    }
    void accept(int q,double energy){observedLow[q]=energy/full;}
    static double dot(const Vec& a,const Vec& b){
        double z=0;for(int j=0;j<7;j++)z+=a[j]*b[j];
        return z;
    }
    Vec standard(const Vec& x)const{
        Vec t{};t[0]=1.;
        for(int j=1;j<7;j++)t[j]=(x[j]-mean[j])/sd[j];
        return t;
    }
    // h = 17.75 and 18.75. The second feature snapshot is the training row.
    int reserve(int i,double h,int m,const double* road,const double* dr,
                const bool* denied,const double* silentMask){
        int known=0;double total=0,var=0;
        for(int j=0;j<drivers;j++){
            silent[j]=silentMask[j]>.5;known+=!silent[j];
            const double charge=silent[j]?.55:road[j]/full;
            const bool b=!silent[j]&&!denied[j]&&dr[j]<=h&&h<dr[drivers+j];
            const double left=b?std::max(0.,last[j]-h):0.;
            today[j].x={1.,charge,charge-low[j],double(b),left,use[j]/6.,
                        left*use[j]/14./full-(charge-low[j])};
            if(trained){
                const double p=1./(1.+std::exp(-dot(standard(today[j].x),w[m])));
                total+=p;var+=p*(1.-p);
            }
        }
        if(i<15||!trained||known<32)return m?21:13;
        return int(std::ceil(total+.5*std::sqrt(var)));
    }
    void finish(int i){
        if(history.size()==days*drivers)history.erase(history.begin(),history.begin()+drivers);
        for(int j=0;j<drivers;j++){
            history.push_back(today[j]);
            if(!silent[j]){
                if(observedLow[j]>=0.)low[j]+=.15*(observedLow[j]-low[j]);
                if(observedLast[j]>0.){
                    last[j]+=.1*(observedLast[j]-last[j]);
                    use[j]+=.1*(took[j]-use[j]);
                }
            }
            today[j]=Record{};observedLow[j]=-1.;observedLast[j]=took[j]=0.;
        }
        if(i%30==29)fit();
    }
    void fit(){
        mean.fill(0.);sd.fill(0.);
        for(const auto& r:history)for(int j=1;j<7;j++)mean[j]+=r.x[j];
        for(int j=1;j<7;j++)mean[j]/=history.size();
        for(const auto& r:history)for(int j=1;j<7;j++){
            const double d=r.x[j]-mean[j];sd[j]+=d*d;
        }
        for(int j=1;j<7;j++)sd[j]=std::sqrt(sd[j]/history.size())+1.e-6;
        std::vector<Vec> x(history.size());
        for(size_t i=0;i<history.size();i++)x[i]=standard(history[i].x);
        for(int m=0;m<2;m++){
            Vec& weights=w[m];weights.fill(0.);
            for(int it=0;it<8;it++){
                Vec grad{},h[7]{};
                for(size_t i=0;i<history.size();i++){
                    const Vec& a=x[i];
                    const double z=std::clamp(dot(a,weights),-30.,30.);
                    const double p=1./(1.+std::exp(-z)),var=p*(1.-p),dy=history[i].y[m]-p;
                    for(int j=0;j<7;j++){
                        grad[j]+=a[j]*dy;
                        const double u=a[j]*var;
                        for(int k=0;k<=j;k++)h[j][k]+=u*a[k];
                    }
                }
                // Ridge guarantees positive definiteness. Only the Hessian
                // of the intercept gets 1e-6 stabilization, as in Python.
                for(int j=0;j<7;j++){
                    h[j][j]+=j?1.:1.e-6;
                    if(j)grad[j]-=weights[j];
                    for(int k=0;k<=j;k++){
                        for(int l=0;l<k;l++)h[j][k]-=h[j][l]*h[k][l];
                        if(j==k)h[j][j]=std::sqrt(h[j][j]);
                        else h[j][k]/=h[k][k];
                    }
                }
                for(int j=0;j<7;j++){
                    for(int k=0;k<j;k++)grad[j]-=h[j][k]*grad[k];
                    grad[j]/=h[j][j];
                }
                for(int j=6;j>=0;j--){
                    for(int k=j+1;k<7;k++)grad[j]-=h[k][j]*grad[k];
                    grad[j]/=h[j][j];weights[j]+=grad[j];
                }
            }
        }
        trained=true;
    }
};

#pragma once
#include "input.hpp"
namespace smog {
// y increases northwards. Ghost values equal the nearest interior cell
// except at the east face when air enters from the east.
inline void advance(vector<double>& a,vector<double>& b,int n,int steps,
                    Hour h,const Geography& geo,double decay){
    double dx=120000.0/n, dt=3600.0/steps;
    double diff=50*dt/(dx*dx);
    double west=diff+max(h.u,0.0)*dt/dx, east=diff+max(-h.u,0.0)*dt/dx;
    double south=diff+max(h.v,0.0)*dt/dx, north=diff+max(-h.v,0.0)*dt/dx;
    double center=1-west-east-south-north-decay*dt;
    check(center>=0,"Negative central coefficient");
    double *old=a.data(), *next=b.data();
    const double *sources=geo.source.data();
    // Each worker swaps its own pair of pointers after the implicit for barrier.
    #ifdef _OPENMP
    #pragma omp parallel firstprivate(old,next)
    #endif
    {
        for(int k=0;k<steps;k++){
            #ifdef _OPENMP
            #pragma omp for schedule(static)
            #endif
            for(int y=0;y<n;y++){
                int r=y*n, up=min(y+1,n-1)*n, down=max(y-1,0)*n;
                const double *c=old+r;
                for(int x=1;x<n-1;x++){
                    next[r+x]=center*c[x]+west*c[x-1]+east*c[x+1]+
                        south*old[down+x]+north*old[up+x]+dt*sources[r+x];
                }
                for(int x:{0,n-1}){
                    double e=x==0 ? c[1] : (h.u<0 ? h.pm : c[x]);
                    next[r+x]=center*c[x]+west*c[max(0,x-1)]+east*e+
                        south*old[down+x]+north*old[up+x]+dt*sources[r+x];
                }
            }
            swap(old,next);
        }
    }
    if(steps%2) a.swap(b);
}
}

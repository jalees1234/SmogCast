#pragma once
#include "input.hpp"
namespace smog {
struct Stats {
    double sum=0,peak=0,mass=0,people=0;
    int count=0,high=0,severe=0;
    void add(double c,double w){
        sum+=c; count++; peak=max(peak,c);
        mass+=c*w; people+=w;
        high+=c>150; severe+=c>250;
    }
    void merge(const Stats& a){
        sum+=a.sum; count+=a.count; peak=max(peak,a.peak);
        mass+=a.mass; people+=a.people;
        high+=a.high; severe+=a.severe;
    }
};
using Spot=pair<double,int>; // second field is negative cell ID for tie order
struct Top {
    vector<Spot> heap;
    void add(Spot p){
        greater<Spot> cmp;
        if(heap.size()==20){
            if(p<=heap.front()) return;
            pop_heap(heap.begin(),heap.end(),cmp);
            heap.pop_back();
        }
        heap.push_back(p);
        push_heap(heap.begin(),heap.end(),cmp);
    }
};
struct Row {
    array<Stats,9> areas;
    Top best;
    bool invalid=false;
};
struct Summary {
    array<Stats,10> stats; // index 9 is the entire domain
    Top best;
};
inline Summary summarize(const vector<double>& a,int n,const Geography& geo){
    vector<Row> rows(n);
    #ifdef _OPENMP
    #pragma omp parallel for schedule(static)
    #endif
    for(int y=0;y<n;y++){
        auto& row=rows[y];
        for(int i=y*n;i<(y+1)*n;i++){
            double c=a[i];
            if(!isfinite(c)||c<0){row.invalid=true;continue;}
            row.areas[geo.zone[i]].add(c,geo.weight[i]);
            row.best.add({c,-i});
        }
    }
    Summary out;
    // Fixed row order keeps sums reproducible for any number of threads.
    for(auto& row:rows){
        check(!row.invalid,"Non-finite or negative concentration");
        for(int z=0;z<9;z++){
            out.stats[z].merge(row.areas[z]);
            out.stats[9].merge(row.areas[z]);
        }
        for(auto spot:row.best.heap) out.best.add(spot);
    }
    sort(out.best.heap.rbegin(),out.best.heap.rend());
    return out;
}
struct Risk {
    int a=0,b=0;
};
inline void update_map(const vector<double>& field,int n,Risk* map){
    int q=n/120;
    #ifdef _OPENMP
    #pragma omp parallel for schedule(static)
    #endif
    for(int y=0;y<120;y++) for(int x=0;x<120;x++){
        double sum=0;
        for(int j=0;j<q;j++) for(int i=0;i<q;i++)
            sum+=field[(y*q+j)*n+x*q+i];
        double avg=sum/(q*q);
        map[y*120+x].a+=avg>150;
        map[y*120+x].b+=avg>250;
    }
}
}

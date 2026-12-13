#include "../src/stencil.hpp"
#include "../src/statistics.hpp"
#include <cassert>
int main(){
    using namespace smog;
    int n=120, i=60*n+60;
    Geography g(n,"");
    vector<double> a(n*n,10),b(n*n);
    // Analytic unit checks only, never used as environmental inputs.
    advance(a,b,n,25,{10,1,-1},g,0);
    for(double x:a) assert(abs(x-10)<1e-11);
    for(int sign:{-1,1}){
        for(int j=0;j<n*n;j++) a[j]=j%n+2*(j/n);
        g.source[i]=0.001;
        double start=a[i];
        advance(a,b,n,1,{10,0.01*sign,0.02*sign},g,0.00001);
        double want=start+3600*(-0.05*sign/1000-0.00001*start+0.001);
        assert(abs(a[i]-want)<1e-10);
    }
    fill(a.begin(),a.end(),150);
    a[1]=250; a[2]=251; g.weight[2]=2;
    auto summary=summarize(a,n,g);
    assert(summary.stats[9].high==2 && summary.stats[9].severe==1);
    assert(summary.stats[9].mass==150*(n*n-2)+250+502);
    assert(summary.best.heap[0].second==-2 && summary.best.heap[2].second==0);
    vector<Risk> map(14400);
    update_map(a,n,map.data());
    assert(map[0].a==0 && map[1].a==1 && map[1].b==0 && map[2].b==1);
    cout<<"PASS: uniform, signed gradients, emission, decay, weighting, ties and strict thresholds\n";
}

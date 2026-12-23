#pragma once
namespace smog {
inline void ck(cudaError_t e){
    if(e!=cudaSuccess) throw runtime_error(cudaGetErrorString(e));
}
template<class T> struct Buffer {
    T* ptr=nullptr;
    explicit Buffer(size_t count){ck(cudaMalloc(&ptr,count*sizeof(T)));}
    Buffer(const Buffer&)=delete;
    Buffer& operator=(const Buffer&)=delete;
    ~Buffer(){
        auto e=cudaFree(ptr);
        if(e!=cudaSuccess){cerr<<cudaGetErrorString(e)<<'\n';std::terminate();}
    }
    void upload(const vector<T>& v){
        ck(cudaMemcpy(ptr,v.data(),v.size()*sizeof(T),cudaMemcpyHostToDevice));
    }
    void download(vector<T>& v){
        ck(cudaMemcpy(v.data(),ptr,v.size()*sizeof(T),cudaMemcpyDeviceToHost));
    }
};
__global__ void sweep(const double* a,double* b,const double* src,int n,
                      double c,double w,double e,double s,double t,double dt,Hour h){
    int x=blockIdx.x*blockDim.x+threadIdx.x,y=blockIdx.y*blockDim.y+threadIdx.y;
    if(x>=n||y>=n) return;
    int i=y*n+x;
    double east=x+1<n?a[i+1]:(h.u<0?h.pm:a[i]);
    b[i]=c*a[i]+w*a[x?i-1:i]+e*east+s*a[y?i-n:i]+t*a[y+1<n?i+n:i]+dt*src[i];
}
// One block per (row,district). No atomic sums or cross-block ordering.
struct Partial {double sum,peak,mass,people; int count,high,severe;};
__global__ void districts(const double* a,const int* zone,const double* weight,
                          Partial* out,int n){
    __shared__ Partial tmp[128];
    int lane=threadIdx.x,row=blockIdx.x/9,z=blockIdx.x%9;
    Partial v{};
    for(int x=lane;x<n;x+=128){
        int i=row*n+x;
        if(zone[i]!=z) continue;
        double f=a[i];
        v.sum+=f; v.peak=fmax(v.peak,f);
        v.mass+=f*weight[i]; v.people+=weight[i];
        v.count++; v.high+=f>150; v.severe+=f>250;
    }
    tmp[lane]=v;
    __syncthreads();
    for(int d=64;d;d/=2){
        if(lane<d){
            Partial& p=tmp[lane];
            Partial q=tmp[lane+d];
            p.sum+=q.sum; p.peak=fmax(p.peak,q.peak);
            p.mass+=q.mass; p.people+=q.people;
            p.count+=q.count; p.high+=q.high; p.severe+=q.severe;
        }
        __syncthreads();
    }
    if(!lane) out[blockIdx.x]=tmp[0];
}
struct Gpu {
    int n;
    Buffer<double> a,b,source,weight;
    Buffer<int> zones;
    Buffer<Partial> part;
    vector<Partial> host;
    Gpu(int size,const Geography& g):n(size),a(n*n),b(n*n),source(n*n),
        weight(n*n),zones(n*n),part(n*9),host(n*9){
        source.upload(g.source); weight.upload(g.weight); zones.upload(g.zone);
    }
    void reset(const vector<double>& initial){a.upload(initial);}
    void step(int steps,Hour h,double decay){
        double dx=120000.0/n,dt=3600.0/steps,d=50*dt/(dx*dx);
        double w=d+std::max(h.u,0.)*dt/dx,e=d+std::max(-h.u,0.)*dt/dx;
        double s=d+std::max(h.v,0.)*dt/dx,t=d+std::max(-h.v,0.)*dt/dx;
        double c=1-w-e-s-t-decay*dt;
        check(c>=0,"Negative central coefficient");
        dim3 grid((n+15)/16,(n+15)/16);
        for(int k=0;k<steps;k++){
            sweep<<<grid,dim3(16,16)>>>(a.ptr,b.ptr,source.ptr,n,c,w,e,s,t,dt,h);
            ck(cudaGetLastError());
            std::swap(a.ptr,b.ptr);
        }
        ck(cudaDeviceSynchronize());
    }
    Summary read(vector<double>& field){
        districts<<<n*9,128>>>(a.ptr,zones.ptr,weight.ptr,part.ptr,n);
        ck(cudaGetLastError());
        part.download(host);
        a.download(field);
        Summary out;
        for(int i=0;i<n*9;i++){
            auto p=host[i];
            Stats r{p.sum,p.peak,p.mass,p.people,p.count,p.high,p.severe};
            out.stats[i%9].merge(r);
            out.stats[9].merge(r);
        }
        for(int i=0;i<n*n;i++){
            if(!std::isfinite(field[i])||field[i]<0) throw runtime_error("Invalid GPU field");
            out.best.add({field[i],-i});
        }
        sort(out.best.heap.rbegin(),out.best.heap.rend());
        return out;
    }
};
}

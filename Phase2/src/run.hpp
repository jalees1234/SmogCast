#pragma once
#include "stencil.hpp"
#include "statistics.hpp"
#ifdef DISTRIBUTED
#include "collect.hpp"
#endif
#ifdef DEVICE
#include "gpu.cuh"
#endif
namespace smog {
inline void write_summary(ostream& stats,ostream& hot,int m,int h,int n,const Summary& out){
    for(int z=0;z<10;z++){
        const Stats& s=out.stats[z];
        check(s.count>0,"Empty zone");
        stats<<m<<','<<h<<','<<(z+1)%10<<','<<s.count<<','<<s.sum/s.count<<','<<s.peak<<',';
        if(s.people>0) stats<<s.mass/s.people;
        else stats<<"NA";
        stats<<','<<s.high<<','<<s.severe<<'\n';
    }
    int rank=0;
    for(auto [c,neg]:out.best.heap)
        hot<<m<<','<<h<<','<<++rank<<','<<-neg%n<<','<<-neg/n<<','<<c<<'\n';
}
inline int run(int argc,char** argv){
    try{
        check(argc>=4 && argc<=7,"Usage: executable S|M members output_dir [wind_csv [spatial_csv|- [decay_per_second]]]");
        string tier=argv[1], dir=argv[3];
        check(tier=="S"||tier=="M","Choose S or M");
        int n=tier=="S"?120:480, steps=n==120?25:109;
        double count=number(argv[2]);
        check(count>=1 && count<=16 && floor(count)==count,"Members must be 1..16");
        int members=int(count), threads=1;
        string wind=argc>4?argv[4]:"data/lahore_768.csv";
        string spatial=argc>5 && string(argv[5])!="-"?argv[5]:"";
        double decay=argc>6?number(argv[6]):0;
        check(decay>=0,"Invalid decay");
        auto start=Clock::now();
        #ifdef _OPENMP
        omp_set_dynamic(0);
        #pragma omp parallel
        {
            #pragma omp single
            threads=omp_get_num_threads();
        }
        #endif
        int rank=0;
        #ifdef DISTRIBUTED
        MPI_Comm_rank(MPI_COMM_WORLD,&rank);
        MPI_Comm_size(MPI_COMM_WORLD,&threads);
        #endif
        if(rank==0) filesystem::create_directories(dir);
        Input input=load(wind,members);
        Geography geo(n,spatial);
        vector<double> a(n*n),b(n*n);
        vector<Risk> risks(48*14400);
        ostringstream stats,hot,center;
        #ifdef DEVICE
        Gpu gpu(n,geo);
        #endif
        if(rank==0){
        stats<<setprecision(17)<<"member,hour,zone,cells,mean,max,weighted,gt150,gt250\n";
        hot<<setprecision(17)<<"member,hour,rank,x,y,pm25\n";

        center<<setprecision(17)<<"member,hour,center_pm25\n";
        }
        stats<<setprecision(17);
        hot<<setprecision(17);
        center<<setprecision(17);
        int first=0,last=members;
        #ifdef DISTRIBUTED
        first=rank*members/threads;
        last=(rank+1)*members/threads;
        cerr<<"rank "<<rank<<" owns ["<<first<<","<<last<<") zero-based\n";
        #endif
        double setup=elapsed(start), stencil=0,reduce=0,output=0;
        for(int m=first;m<last;m++){
            fill(a.begin(),a.end(),input.initial);
            #ifdef DEVICE
            gpu.reset(a);
            #endif
            for(int h=0;h<48;h++){
                auto mark=Clock::now();
                #ifdef DEVICE
                gpu.step(steps,input.hours[m*48+h],decay);
                #else
                advance(a,b,n,steps,input.hours[m*48+h],geo,decay);
                #endif
                stencil+=elapsed(mark);
                mark=Clock::now();
                #ifdef DEVICE
                auto summary=gpu.read(a);
                #else
                auto summary=summarize(a,n,geo);
                #endif
                update_map(a,n,risks.data()+h*14400);
                double city=(a[(n/2-1)*n+n/2-1]+a[(n/2-1)*n+n/2]+
                             a[(n/2)*n+n/2-1]+a[(n/2)*n+n/2])/4;
                reduce+=elapsed(mark);
                mark=Clock::now();
                write_summary(stats,hot,m+1,h+1,n,summary);
                center<<m+1<<','<<h+1<<','<<city<<'\n';
                output+=elapsed(mark);
            }
        }
        auto mark=Clock::now();
        string st=stats.str(),hs=hot.str(),ct=center.str();
        #ifdef DISTRIBUTED
        combine(risks,rank);
        st=gather_text(st,rank,threads);
        hs=gather_text(hs,rank,threads);
        ct=gather_text(ct,rank,threads);
        if(rank!=0) return 0;
        #endif
        auto save=[&](string name,const string& content){
            ofstream file(dir+"/"+name+".csv");
            file.exceptions(ios::badbit|ios::failbit);
            file<<content;
            file.close();
        };
        save("stats",st);
        save("hotspots",hs);
        save("center",ct);
        ofstream map(dir+"/map.csv");
        map.exceptions(ios::badbit|ios::failbit);
        map<<"hour,x_km,y_km,n_gt150,n_gt250,members\n";
        // Each probability is stored as an exact numerator and denominator.
        for(int h=0;h<48;h++) for(int i=0;i<14400;i++){
            auto r=risks[h*14400+i];
            map<<h+1<<','<<i%120<<','<<i/120<<','<<r.a<<','<<r.b<<','<<members<<'\n';
        }
        map.close();
        output+=elapsed(mark);
        double total=elapsed(start);
        cout<<setprecision(12)<<tier<<','<<members<<','<<threads<<','<<setup<<','<<stencil<<','<<reduce<<','<<output<<','<<total<<'\n';
        return 0;
    }catch(const exception& e){cerr<<"Error: "<<e.what()<<'\n';return 1;}
}
}

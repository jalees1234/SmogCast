#pragma once
#include <cmath>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <vector>
#include <sstream>
#include <array>
#include <algorithm>
#include <chrono>
#include <filesystem>
#include <stdexcept>
#include <ctime>
#ifdef _OPENMP
#include <omp.h>
#endif
namespace smog {
using namespace std;
using Clock=chrono::steady_clock;
inline double elapsed(Clock::time_point start){
    return chrono::duration<double>(Clock::now()-start).count();
}
inline void check(bool ok,const string& msg){
    if(!ok) throw runtime_error(msg);
}
inline vector<string> fields(string line,int n){
    if(!line.empty() && line.back()=='\r') line.pop_back();
    stringstream stream(line);
    string item;
    vector<string> row;
    while(getline(stream,item,',')) row.push_back(item);
    check(int(row.size())==n && line.back()!=',',"Wrong number of CSV columns");
    return row;
}
inline double number(const string& s){
    size_t used=0;
    double d=stod(s,&used);
    check(used==s.size() && isfinite(d),"Invalid number: "+s);
    return d;
}
inline time_t utc(const string& s){
    tm t{};
    istringstream in(s);
    in>>get_time(&t,"%Y-%m-%dT%H:%M");
    check(!in.fail() && s.size()==16 && t.tm_min==0,"Invalid hourly timestamp");
    auto value=timegm(&t);
    char back[32];
    strftime(back,sizeof back,"%Y-%m-%dT%H:%M",&t);
    check(s==back,"Invalid date");
    return value;
}
struct Hour { double pm,u,v; };
struct Input {
    double initial;
    vector<Hour> hours;
};
inline Input load(const string& path,int members){
    ifstream init("data/initial.csv"), in(path);
    string line;
    check(bool(getline(init,line)) && bool(getline(init,line)),"Missing initial.csv");
    auto start=fields(line,2);
    auto issue=utc(start[0]);
    Input data{number(start[1]),{}};
    check(data.initial>=0 && bool(getline(in,line)),"Missing input");
    check(fields(line,8)==vector<string>{"time_utc","pm25_ug_m3","speed_kmh","from_degrees","u_ms","v_ms","case_id","hour_index"},"Unexpected header");
    time_t prior=0;
    while(getline(in,line)){
        auto r=fields(line,8);
        int i=data.hours.size();
        auto t=utc(r[0]);
        check(t<issue && (i%48 ? t==prior+3600 : t>prior),"Invalid or future wind window");
        prior=t;
        check(number(r[6])==i/48+1 && number(r[7])==i%48,"Case or hour mismatch");
        Hour h{number(r[1]),number(r[4]),number(r[5])};
        double speed=number(r[2])/3.6, theta=number(r[3])*acos(-1)/180;
        check(h.pm>=0 && speed>=0 && abs(h.u)<=3 && abs(h.v)<=3 &&
              abs(h.u+speed*sin(theta))<1e-8 && abs(h.v+speed*cos(theta))<1e-8,"Invalid PM or wind");
        data.hours.push_back(h);
    }
    check(data.hours.size()%48==0 && int(data.hours.size())>=48*members,"Missing hourly rows");
    return data;
}
// Optional row-major zone, weight, emission rate inputs. South-west cell first.
struct Geography {
    vector<int> zone;
    vector<double> weight,source;
    Geography(int n,string path):zone(n*n),weight(n*n,1),source(n*n,0){
        for(int i=0;i<n*n;i++) zone[i]=3*((i/n)*3/n)+(i%n)*3/n;
        if(path.empty()) return;
        ifstream in(path);
        string line;
        check(bool(getline(in,line)) && fields(line,3)==vector<string>{"zone","population","source_per_s"},"Spatial CSV header");
        for(int i=0;i<n*n;i++){
            check(bool(getline(in,line)),"Short spatial CSV");
            auto r=fields(line,3);
            double z=number(r[0]);
            check(z>=1 && z<=9 && z==floor(z),"Zone outside 1..9");
            zone[i]=int(z)-1;
            weight[i]=number(r[1]); source[i]=number(r[2]);
            check(weight[i]>=0 && source[i]>=0,"Negative weight or emission");
        }
        check(!getline(in,line),"Extra spatial rows");
    }
};
}

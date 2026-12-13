// Serial driver. Compile without -fopenmp.
#ifdef _OPENMP
#error Compile serial.cpp without OpenMP
#endif
#include "run.hpp"
int main(int argc,char** argv){return smog::run(argc,argv);}

// Enable the row-parallel loops in stencil.hpp and statistics.hpp.
#ifndef _OPENMP
#error Compile openmp.cpp with -fopenmp
#endif
#include "run.hpp"
int main(int argc,char** argv){return smog::run(argc,argv);}

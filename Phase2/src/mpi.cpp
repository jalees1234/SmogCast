#define OMPI_SKIP_MPICXX 1
#include <mpi.h>
#define DISTRIBUTED
#include "run.hpp"

int main(int argc,char** argv){
    MPI_Init(&argc,&argv);
    int result=smog::run(argc,argv);
    if(result) MPI_Abort(MPI_COMM_WORLD,result);
    MPI_Finalize();
    return result;
}

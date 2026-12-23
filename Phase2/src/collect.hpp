#pragma once
namespace smog {
// Consecutive member ranges make rank order the global output order.
inline string gather_text(const string& local,int rank,int workers){
    int bytes=int(local.size());
    vector<int> lengths(workers),offset(workers);
    MPI_Gather(&bytes,1,MPI_INT,lengths.data(),1,MPI_INT,0,MPI_COMM_WORLD);
    int total=0;
    if(rank==0) for(int j=0;j<workers;j++){
        offset[j]=total;
        total+=lengths[j];
    }
    string result(total,' ');
    MPI_Gatherv(local.data(),bytes,MPI_CHAR,result.data(),lengths.data(),
                offset.data(),MPI_CHAR,0,MPI_COMM_WORLD);
    return result;
}
inline void combine(vector<Risk>& risks,int rank){
    vector<int> counts(2*risks.size());
    for(size_t i=0;i<risks.size();i++){
        counts[2*i]=risks[i].a;
        counts[2*i+1]=risks[i].b;
    }
    MPI_Reduce(rank==0?MPI_IN_PLACE:counts.data(),counts.data(),int(counts.size()),
               MPI_INT,MPI_SUM,0,MPI_COMM_WORLD);
    if(rank==0) for(size_t i=0;i<risks.size();i++)
        risks[i]={counts[2*i],counts[2*i+1]};
}
}

"""Run from project root. Fail on timeout, missing file, mismatch or bad exit."""
import ast, csv, hashlib, math, os, subprocess, sys, shutil
from pathlib import Path
from itertools import zip_longest
mode,folder=sys.argv[1:]
out=Path(folder)
gpu=mode in ('gpu','gpu-full','all')
cpu=mode not in ('gpu','gpu-full')
names=('center.csv','stats.csv','hotspots.csv','map.csv')
def digest(d):
    return [hashlib.sha256((d/name).read_bytes()).hexdigest() for name in names]
def numeric(ref,d):
    # Map frequencies and all identifiers are exact, even for GPU runs.
    maximum=0.
    for name in names:
        if name=='map.csv':
            if (ref/name).read_bytes()!=(d/name).read_bytes(): raise ValueError('map mismatch')
            continue
        with open(ref/name) as f,open(d/name) as g:
            a,b=csv.DictReader(f),csv.DictReader(g)
            if a.fieldnames!=b.fieldnames: raise ValueError(name)
            for x,y in zip_longest(a,b):
                if not x or not y or x.keys()!=y.keys(): raise ValueError(name)
                for k,v in x.items():
                    if k in ('mean','weighted','max','center_pm25','pm25') and v!='NA':
                        err=abs(float(y[k])-float(v))
                        maximum=max(maximum,err)
                        if err<=1e-9+1e-8*abs(float(v)): continue
                    elif y[k]==v: continue
                    raise ValueError((name,k,x,y))
    return maximum
def run(args,threads=1,negative=False):
    print('+',' '.join(args),flush=True)
    r=subprocess.run(args,timeout=int(os.getenv('LIMIT','300')),
                     env=dict(os.environ,OMP_NUM_THREADS=str(threads),UCX_VFS_ENABLE='n'),
                     stdout=subprocess.PIPE,text=True)
    if (r.returncode==0)==negative: raise RuntimeError((args,r.returncode))
    print(r.stdout.strip() if not negative else 'PASS expected rejection')
    return r.stdout.strip()
run(['bin/unit'])
mpi=['mpirun','--oversubscribe','-np']
if cpu:
    run(['bin/unit-omp'],7)
    if mode!='demo': run(mpi+['4','bin/mpi','S','0',str(out/'invalid')],negative=True)
if mode!='demo': run(['bin/serial','S','2',str(out/'invalid'),'data/first48.csv'],negative=True)
matrix=open(out/'matrix.csv','w',newline='')
log=csv.writer(matrix)
log.writerow(['case','tier','members','backend','workers','trial','seconds','max_abs','status',*names])
def case(tier,members,threads,ranks,repeats=1,extra=None):
    key=tier+'-'+str(members)+('-edge' if extra else '')
    ref=out/(key+'-serial')
    targets=[('serial',1)]
    if cpu: targets += [('openmp',t) for t in threads]+[('mpi',p) for p in ranks]
    if gpu: targets.append(('cuda',1))
    for backend,p in targets:
        d=ref if backend=='serial' else out/(key+'-'+backend+str(p))
        for trial in range(1,1+(1 if backend=='serial' else repeats)):
            cmd=(mpi+[str(p)] if backend=='mpi' else [])+['bin/'+backend,tier,str(members),str(d)]
            if d.exists(): shutil.rmtree(d)
            line=run(cmd+(extra or []),p)
            data=line.splitlines()[-1].split(',')
            if data[:3]!=[tier,str(members),str(p)]: raise ValueError(line)
            hashes=digest(d)
            if backend=='serial':
                baseline=hashes
                if members==16 and not extra:
                    expected=ast.literal_eval(Path('tests',tier+'-hashes.txt').read_text())
                    if hashes!=[expected[n] for n in names]: raise ValueError('Phase 1 regression')
                    print('PASS Phase 1 archived hashes',tier)
            error=0.
            if hashes!=baseline:
                if backend!='cuda': raise ValueError('CPU mismatch '+str(d))
                error=numeric(ref,d)
            if trial>1 and hashes!=prior: raise ValueError('repeat mismatch')
            prior=hashes
            log.writerow([key,tier,members,backend,p,trial,data[-1],error,'PASS',*hashes])
            matrix.flush()
            print('PASS',key,backend,p,'trial',trial,'max error',error)
        if d!=ref and mode!='demo': shutil.rmtree(d)
    return ref
if mode=='demo':
    case('S',16,[4],[4],2)
else:
    case('S',1,[1,7],[1,4],2)
    case('S',5,[2,4,7],[2,3,4],2)
    case('S',16,[4],[4])
    case('M',1,[1,7],[1,4],2)
    case('M',5,[4],[3,4],2)
    # Deterministic mathematical fixture for y gradients, weighting and decay.
    spatial=out/'edge.csv'
    with spatial.open('w') as f:
        print('zone,population,source_per_s',file=f)
        for i in range(14400):
            print(1+(i%9),0 if i%9==0 else 1+i%5,0.1 if i==7260 else 0,sep=',',file=f)
    case('S',1,[7],[4],2,['data/first48.csv',str(spatial),'0.00001'])
    if mode in ('full','gpu-full','all'): case('M',16,[4],[4])
matrix.close()
# Independent 1D recurrence is valid only for the default spatial configuration.
for ref in sorted(out.glob('*-serial')):
    if 'edge' not in ref.name:
        tier,members,_=ref.name.split('-')
        run([sys.executable,'tests/reference.py',str(ref),tier,members])
print('PASS all requested checks for',mode)

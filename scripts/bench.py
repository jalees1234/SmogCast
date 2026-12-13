"""Run from project root. Each run directory keeps all raw times and the last matching product."""
import argparse, csv, datetime, hashlib, os, pathlib, platform, statistics, subprocess, time
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--members',type=int,choices=range(1,17),default=1)
p.add_argument('--reps',type=int,default=5)
p.add_argument('--threads',type=int,nargs='+',default=[1,2,4,7])
p.add_argument('--out',default='results/'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
args=p.parse_args()
if args.reps<1 or min(args.threads)<1: p.error('positive repetitions and threads required')
out=Path(args.out)
out.mkdir(parents=True,exist_ok=False)
def cmd(*a):
    return subprocess.run(a,capture_output=True,text=True).stdout.strip()
def digest(f):
    with f.open('rb') as inp:
        h=hashlib.sha256()
        for block in iter(lambda:inp.read(1024*1024),b''): h.update(block)
    return h.hexdigest()
cpu=next((line for line in Path('/proc/cpuinfo').read_text().splitlines() if 'model name' in line),'unknown')
with (out/'machine.txt').open('w') as f:
    print(platform.platform(),cpu,cmd('g++','--version').splitlines()[0],args,sep='\n',file=f)
    print('Allowed CPUs',len(os.sched_getaffinity(0)),file=f)
    print('Monotonic resolution (s)',time.clock_getres(time.CLOCK_MONOTONIC),file=f)
    print('Build',Path('scripts/build.sh').read_text(),file=f)
    if Path('.git').exists(): print('Commit',cmd('git','rev-parse','HEAD'),cmd('git','status','--short'),file=f)
    for path in sorted(Path('src').glob('*')): print(digest(path),path,file=f)
products=['stats.csv','hotspots.csv','center.csv','map.csv']
with (out/'timings.csv').open('w',newline='') as tf,(out/'summary.csv').open('w',newline='') as sf:
    raw=csv.writer(tf); summary=csv.writer(sf)
    raw.writerow('mode,rep,tier,members,threads,setup,stencil,reductions,output,total,exact_match'.split(','))
    summary.writerow('tier,members,mode,threads,min_s,median_s,speedup,efficiency'.split(','))
    for tier in ['S','M']:
        expected=None
        for thread in [0]+args.threads:
            mode='openmp' if thread else 'serial'
            folder=out/(tier+'-'+mode+str(thread or 1))
            values=[]
            for rep in range(args.reps+1):
                proc=subprocess.run(['bin/'+mode,tier,str(args.members),str(folder)],text=True,capture_output=True,
                                  env=dict(os.environ,OMP_NUM_THREADS=str(thread or 1),OMP_DYNAMIC='FALSE'))
                if proc.returncode:
                    (out/'failure.txt').write_text(str(proc.args)+'\n'+proc.stderr)
                    raise SystemExit(proc.stderr)
                row=proc.stdout.strip().split(',')
                hashes={name:digest(folder/name) for name in products}
                if expected is None:
                    expected=hashes
                    (out/(tier+'-hashes.txt')).write_text(str(hashes))
                ok=hashes==expected and int(row[2])==(thread or 1)
                raw.writerow([mode,rep,*row,ok]);tf.flush()
                if not ok:
                    (out/'failure.txt').write_text(str(folder)+' thread or hash mismatch '+str(hashes))
                    raise SystemExit('Mismatch. Preserve outputs and inspect '+str(folder))
                if rep: values.append(float(row[-1]))
            if not thread: baseline=min(values)
            speed=baseline/min(values)
            result=[tier,args.members,mode,thread or 1,min(values),statistics.median(values),speed,speed/(thread or 1)]
            summary.writerow(result);sf.flush()
            print(*result,flush=True)
            if thread:
                for name in products: (folder/name).unlink()
                folder.rmdir()
print('All four products match byte for byte. See',out)

"""Check archived evidence from the two hosts without rerunning the solver."""
from pathlib import Path
import csv
from decimal import Decimal
from collections import Counter
root=Path(__file__).resolve().parents[1]/'evidence'
def rows(name):
    with (root/name).open() as f: return list(csv.DictReader(f))
def require(ok,reason):
    if not ok: raise ValueError(reason)
cpu,gpu=rows('matrix.csv'),rows('gpu/matrix.csv')
log=(root/'gpu/checks.txt').read_text()
require('PASS all requested checks for gpu-full' in log and 'Tesla T4' in log,'GPU log')
require(Counter(r['backend'] for r in cpu)==dict(serial=7,openmp=20,mpi=22),'CPU suite')
require(Counter(r['backend'] for r in gpu)==dict(serial=7,cuda=12),'GPU suite')
def hashes(r): return tuple(r[f+'.csv'] for f in ['center','stats','hotspots','map'])
refs={r['case']:hashes(r) for r in cpu if r['backend']=='serial'}
for r in cpu:
    require(r['status']=='PASS' and hashes(r)==refs[r['case']],r['case'])
seen={}
for r in gpu:
    k=r['case']
    require(r['status']=='PASS' and float(r['seconds'])>0,k)
    require("PASS {case} {backend} 1 trial {trial} max error {max_abs}".format(**r) in log,k)
    require(any(x.startswith(r['tier']+','+r['members']+',1,') and Decimal(x.split(',')[-1])==Decimal(r['seconds']) for x in log.splitlines()),'time '+k)
    if r['backend']=='serial':
        require(hashes(r)==refs[k],k+' serial')
    else:
        require(hashes(r)[-1]==refs[k][-1],k+' map')
        require(hashes(r)==seen.setdefault(k,hashes(r)),k+' repeat')
        require(0<=float(r['max_abs'])<=1e-9,k+' error')
for k in refs:
    a=[r for r in gpu if r['case']==k]
    require([r['backend'] for r in a]==['serial']+['cuda']*(1 if k.endswith('-16') else 2),k)
    print(k,'PASS serial',a[0]['seconds'],'CUDA',*[r['seconds'] for r in a[1:]],'first trial ratio',round(float(a[0]['seconds'])/float(a[1]['seconds']),3))
print('PASS 49 CPU rows and 19 GPU-host rows. All seven serial baselines agree across hosts.')
print('Maximum reported CUDA absolute difference',max(float(r['max_abs']) for r in gpu))

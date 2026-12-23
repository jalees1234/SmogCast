import csv,sys,json,html
from pathlib import Path
out=Path(sys.argv[1])
def rows(path):
    with path.open() as f: yield from csv.DictReader(f)
tests=list(rows(out/'matrix.csv'))
ref=out/'S-16-serial'
statistics=[[round(float(r['mean']),3),round(float(r['max']),3),int(r['gt150']),int(r['gt250'])] for r in rows(ref/'stats.csv')]
spots=[[int(r['x']),int(r['y'])] for r in rows(ref/'hotspots.csv') if r['rank']=='1']
# Run-length encode the two integer frequency maps.
maps=[]
with (ref/'map.csv').open() as f:
    next(f)
    for h in range(48):
        runs=[]
        for i in range(14400):
            a,b=map(int,next(f).split(',')[3:5])
            if runs and runs[-1][:2]==[a,b]: runs[-1][2]+=1
            else: runs.append([a,b,1])
        maps.append(runs)
table=''.join('<tr>'+''.join('<td>'+html.escape(r[k])+'</td>' for k in ['case','backend','workers','trial','seconds','max_abs','status'])+'</tr>' for r in tests)
page=(Path('tests')/'page.html').read_text()
for k,v in [('DATA',json.dumps(statistics)),('SPOTS',json.dumps(spots)),('MAPS',json.dumps(maps)),('ROWS',table),('COUNT',str(len(tests))),('MODES',' · '.join(sorted(set(r['backend'] for r in tests))))]:
    page=page.replace('@'+k+'@',v)
(out/'demo.html').write_text(page)

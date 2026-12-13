"""Score a completed default run, then build a print-ready report without Python packages."""
from pathlib import Path
import csv,sys,statistics,math,html
root=Path(sys.argv[1])
def read(f):
    with open(f) as file: return list(csv.DictReader(file))
def table(headers,rows):
    names=''.join('<th>'+html.escape(str(h))+'</th>' for h in headers)
    body=''.join('<tr>'+''.join('<td>'+html.escape(str(x))+'</td>' for x in row)+'</tr>' for row in rows)
    return '<table><thead><tr>'+names+'</tr></thead><tbody>'+body+'</tbody></table>'
runs=read(root/'timings.csv')
sums=read(root/'summary.csv')
m=int(runs[0]['members'])
measured=[r for r in runs if int(r['rep'])>0]
reps=max(int(r['rep']) for r in measured)
assert all(r['exact_match']=='True' for r in runs)
score=[]
actual=[float(r['pm25_ug_m3']) for r in read('data/holdout.csv')]
initial=float(read('data/initial.csv')[0]['pm25_ug_m3'])
persist=statistics.mean(abs(x-initial) for x in actual)
stages=[]; fastest={}; forecasts={}; freq=[]
for tier in ('S','M'):
    base=root/(tier+'-serial1')
    rows=read(base/'center.csv')
    assert len(rows)==m*48
    preds=[statistics.mean(float(r['center_pm25']) for r in rows[h::48]) for h in range(48)]
    forecasts[tier]=preds
    stats=[r for r in read(base/'stats.csv') if r['zone']=='0']
    score.append([tier,'%.3f'%statistics.mean(abs(a-b) for a,b in zip(actual,preds)),
                  '%.3f'%math.sqrt(statistics.mean((a-b)**2 for a,b in zip(actual,preds))),
                  '%.3f'%persist,'%.3f'%max(float(r['max']) for r in stats)])
    counts=[0,0]
    with (base/'map.csv').open() as f:
        for r in csv.DictReader(f):
            for j,k in enumerate(['n_gt150','n_gt250']): counts[j]=max(counts[j],int(r[k]))
    freq.append([tier,*[str(c)+'/'+str(m) for c in counts]])
    fast=min((r for r in measured if r['tier']==tier and r['mode']=='serial'),key=lambda r:float(r['total']))
    d={k:float(fast[k]) for k in ('setup','stencil','reductions','output','total')}
    fastest[tier]=d
    f=1-d['stencil']/d['total']
    stages.append([tier]+[f'{d[k]:.4f}' for k in d]+[f'{f:.3f}',f'{1/(f+(1-f)/4):.2f}',f'{1/f:.2f}'])
with (root/'forecast_check.csv').open('w',newline='') as out:
    w=csv.writer(out);w.writerow(['hour','held_out','persistence','S','M'])
    for i in range(48): w.writerow([i+1,actual[i],initial,forecasts['S'][i],forecasts['M'][i]])
s=fastest['S'];big=fastest['M']
pred=s['total']+68.76*s['stencil']+15*s['reductions']
error=100*abs(pred-big['total'])/big['total']
delta=statistics.mean(abs(x-y) for x,y in zip(forecasts['S'],forecasts['M']))
def page(title,body):
    return '<section><small>CC425 &nbsp; / &nbsp; PARALLEL AND DISTRIBUTED COMPUTING &nbsp; • &nbsp; FALL 2026</small><h1>'+title+'</h1>'+body+'</section>'
doc="""<!doctype html><html lang="en"><meta charset="utf-8"><title>SmogCast | Phase 1</title>
<style>@page{size:A4;margin:16mm}body{max-width:850px;margin:auto;background:#edf2f3;color:#193448;font:15px/1.45 Arial,sans-serif}section{background:white;margin:18px 0;padding:36px;break-after:page}section:last-child{break-after:auto}h1{font-size:27px;line-height:1.2;margin:12px 0}h2{color:#08695f;font-size:18px;margin:15px 0 4px}p{margin:6px 0}small{color:#03695e;letter-spacing:1px;font-weight:bold}table{width:100%;border-collapse:collapse;font-size:13px;margin:10px 0}td,th{padding:6px;text-align:left}tr:nth-child(odd){background:#eff6f5}th{background:#18374a;color:white}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:11px}aside{padding:10px;background:#fff2d8}a{color:#03695e}@media print{body{background:white;font-size:10pt}section{padding:0;margin:0}table{font-size:9pt}td,th{padding:4px}h1{font-size:19pt}h2{font-size:13pt}}</style>"""
doc+=page('SmogCast • Phase 1',f"""
<p>Muhammad Jalees · F2023266408<br>Aimen Rauf · F2023266446<br>Muhammad Usman Danial · F2023266622</p>
<aside>Engineering study with {m} historical wind scenario(s) per tier. Only S and M are in scope. The study uses simplified geography. It cannot support a public health or school closure decision.</aside>
<h2>A1.1 &nbsp; Problem and trade-offs</h2>
<p>Forecast the next 48 hours over 120 × 120 km. A 6 pm start leaves 3,600 seconds to produce outputs before an hour of review and an 8 pm advisory. The air-quality cell needs a timely, defensible decision. Schools face disruption from false alarms while hospitals need early, local warnings. Residents need transparent uncertainty. Industry and traffic managers need evidence for restrictions. The computing centre limits node use and GPU access.</p>
{table(['Criterion','Acceptance test and current scope'],[
['R1 • Time','Require 16 scenarios including input and output within 3,600 s on the course platform. This report only measures the machine listed below.'],
['R2 • Detail','M meets the 250 m spacing for statistics. Neither tier resolves 100 m school sites.'],
['R3 • Uncertainty','16 equal-weight historical paths share one initial state in the full run. Frequencies have 1/16 increments and lack calibration.'],
['R4 • Correctness','Check the serial result independently and require exact output parity on this build. Preserve any threshold discrepancies.'],
['R5 • Products','48 hourly summaries, top 20, exceedances and 120 × 120 maps. Nine test zones and unit weights approximate missing data.'],
['R6 • Resource','CPU only. GPU usage 0 of 1,800 s. Node-hour cap unspecified. Record elapsed time and allocation.'],
['R7 • Communication','A later two-page advisory would show uncertainty and limitations. Real decisions require validated local inputs.']])}
<h2>Comparison plan</h2><p>Compare S with M at equal member count. Use persistence as a forecast benchmark and require lower centre MAE before claiming improvement. Compare 8 and 16 members to test frequency stability. Defer nesting until a school mask and a trustworthy finer reference exist. A single event cannot establish general skill.</p>""")
doc+=page('A1.2 • Dependency and mapping',"""
<h2>Data contract</h2><p>One common initial value of 64.5 µg/m³ comes from 19 December 2023 at 13:00 UTC. All input weather windows end earlier. Each hour uses the historical wind of the selected path and its PM2.5 as an eastern inflow proxy only when u &lt; 0. The other faces use zero normal gradient. City PM is a proxy for edge concentration, not an observed border measurement. No emission inventory or decay calibration is supplied, so defaults are zero. The held-out series is isolated from the solver.</p>
<h2>Dependencies</h2><p>Each output reads the old centre and four axial neighbours. For a centre of 10 and four neighbours of 5 the diffusion numerator is −20. Replacing just the west value with 6 before the read produces −19. Two fields prevent this ordering error. Positive u reads upwind from the west, positive v from the south. The one-cell halo excludes corners. Time steps are sequential. Members are independent until the probability aggregation.</p>
<h2>Foster’s four steps</h2>
"""+table(['Step','OpenMP implemented','MPI proposal','CUDA proposal'],[
['Partition','Contiguous rows','One or more members per rank','One cell per thread'],
['Communicate','Read old, write disjoint new rows','Reduce counts, gather member summaries','Device-resident fields and reductions'],
['Agglomerate','Static row chunks','Keep whole grids local','16 × 16 threads per block'],
['Map','Four workers get 120 M rows each','Four ranks get four of 16 paths each','M launches 30 × 30 blocks per step']])+"""
<p>OpenMP synchronizes after every step. Workers swap private pointers, and hourly partial sums merge in row order. A shared critical section per cell would serialize updates. The row top-20 lists suffice since a cell excluded locally already has 20 better candidates. Ties favour smaller south-first row-major IDs.</p>
<p>MPI can reduce two 32-bit counts per map cell, 115,200 bytes per hour before collective overhead. This avoids the 3,840 bytes sent plus 3,840 received per rank per M step in a 2 × 2 partition. Use domain splitting when ranks outnumber members. CUDA would order 5,232 M stencil launches per member and transfer compact outputs, avoiding 1.8432 MB of field downloads per step. Neither MPI nor CUDA has been executed.</p>
<h2>Work and storage per member</h2><p>For spacing d, steps/hour = ceil(3600 × (6/d + 200/d²) / 0.9). Use dt = 3600 / steps per hour. Work = 48 × steps/hour × N². Two fields require 16N² bytes, excluding geography and map counts.</p>
"""+table(['Tier','Grid','Steps/h','48 h steps','Cell updates','Two fields'],[['S','120²','25','1,200','17,280,000','0.2304 MB'],['M','480²','109','5,232','1,205,452,800','3.6864 MB']]))
doc+=page('A1.3 • Verification and measurement',f"""
<p>Build with g++ -std=c++17 -O3 -ffp-contract=off, adding -fopenmp for the threaded binary. The monotonic steady clock starts before thread setup and data loading, and stops after closing all four product files. External validation and compilation are excluded. Run one excluded warm-up followed by {reps} measurements per configuration. Use the minimum and median. Raw trials include warm-ups as repetition 0.</p>
<h2>Independent checks</h2>
<p>With uniform starting values and identical forcing across rows, every row should remain identical. A separate Python calculation uses the 1D finite difference directly. It checks hourly means, maxima, weighted values, counts, centre results, hotspot values and 1 km counts. The signed-gradient unit test separately exercises north/south transport. These checks cannot establish realism or replace an instructor reference.</p>
<pre>{html.escape((root/'checks.txt').read_text() if (root/'checks.txt').exists() else 'Independent checks pending')}</pre>
<p>For arithmetic reordered in the independent check, require |error| ≤ 10⁻⁹ + 10⁻⁸ |reference|. The absolute term protects values near zero and the relative term allows accumulated double-precision rounding over thousands of steps. Counts must match exactly. A threshold equality does not exceed it. Fail any classification flip and retain outputs for diagnosis. Every threaded run here matched the four serial product hashes exactly.</p>
<h2>End-to-end times • {m} member(s)</h2>
{table(['Tier','Mode','Threads','Minimum s','Median s','Speedup','Efficiency'],[[r['tier'],r['mode'],r['threads'],*[f"{float(r[k]):.4f}" for k in ('min_s','median_s','speedup')],f"{float(r['efficiency'])*100:.1f}%"] for r in sums])}
<pre>{html.escape(chr(10).join((root/'machine.txt').read_text().splitlines()[:6]))}</pre>""")
doc+=page('A1.4 • Performance and limitations',f"""
<h2>Breakdown of the fastest serial trial, seconds</h2>
{table(['Tier','Setup','Stencil','Reduce','Write','Total','f','Bound 4','Limit'],stages)}
<p>The stencil-only estimate treats all other work as serial. With f = 1 − stencil / total, the ideal p-worker speedup is 1 / (f + (1−f)/p). The infinite-worker limit is 1/f. Parallel reductions can exceed this restricted estimate. The S hotspot is {max(['setup','stencil','reductions','output'],key=s.get)} and M is dominated by {max(['setup','stencil','reductions','output'],key=big.get)}.</p>
<p>Using S to model M gives {pred:.3f} s versus {big['total']:.3f} s measured, an absolute percentage error of {error:.1f}%. The model scales stencil work by 69.76 and hourly reduction work by 16 and holds remaining costs constant. Five field reads, one source read and one write imply 56 logical bytes per update. Cache reuse changes actual memory traffic. The fixed-size public map and top-20 merges do not scale uniformly with grid size.</p>
<h2>Testable expectations</h2>
<p>For a repeat on this class of CPU, test whether M with four threads is at least 1.5× faster for 16 members. For four MPI ranks on independent nodes hypothesize 2.5× for 16 members after gathering. For CUDA hypothesize 3× on M with resident fields. Compare all against the same serial workload including I/O. These targets are hypotheses, not MPI or GPU measurements.</p>
<h2>Held-out centre comparison • µg/m³</h2>
{table(['Tier','MAE','RMSE','Persistence MAE','Max anywhere'],score)}
<p>The mean absolute S–M difference at the centre is {delta:.4f} µg/m³. Compare the mean of the four centre cells averaged across paths with 48 later Kaggle hourly estimates. Persistence repeats the initial 64.5. Lower error is better. Forecast accuracy and numerical equivalence answer different questions.</p>
{table(['Tier','Largest 1 km frequency >150','Largest 1 km frequency >250'],freq)}
<p>Limited wind coverage, identical rows and missing local sources restrict interpretation. Threshold frequencies are counts divided by members after spatial averaging. A zero frequency cannot establish safe air.</p>
<h2>Sources and disclosure</h2><p>CC425 CCP-1, M. Asim Butt, Fall 2026. Kaggle, Ali Hussnain Nawaz, Lahore Weather &amp; AQI Dataset from Open-Meteo API. See data/SOURCES.md for URLs, unit checks and licence. ChatGPT generated implementation, test code, data preparation and report text at the team’s request. Team review, actual contributions and machine details must be documented in the repository.</p>""")
(root/'Phase1.html').write_text(doc+'</html>',encoding='utf-8')
print('Report:',root/'Phase1.html')
print('Forecast diagnostics:',score,'Map peaks:',freq)

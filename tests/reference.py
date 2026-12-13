"""Independent scalar oracle for the default spatially uniform, zero-source configuration."""
import csv, math, sys
from pathlib import Path
root=Path(sys.argv[1])
def rows(name):
    with open(name) as f: yield from csv.DictReader(f)
def require(test,detail):
    if not test: raise ValueError(detail)
winds=list(rows('data/lahore_768.csv'))
initial=float(next(rows('data/initial.csv'))['pm25_ug_m3'])
members=int(next(rows(root/'timings.csv'))['members'])
for tier,n,steps in [('S',120,25),('M',480,109)]:
    base=root/(tier+'-serial1')
    stats=rows(base/'stats.csv')
    hot=rows(base/'hotspots.csv')
    centers=rows(base/'center.csv')
    risk=[[[0,0] for x in range(120)] for t in range(48)]
    errors=[]
    def compare(got,want):
        value=float(got)
        errors.append(abs(value-want))
        require(abs(value-want)<=1e-9+1e-8*abs(want),(tier,member,hour,value,want))
    dx=120000/n
    dt=3600/steps
    for member in range(1,members+1):
        # Every row should coincide: no y gradients and no spatial variation of sources.
        line=[initial]*n
        for hour in range(1,49):
            w=winds[(member-1)*48+hour-1]
            u=-float(w['speed_kmh'])/3.6*math.sin(math.radians(float(w['from_degrees'])))
            boundary=float(w['pm25_ug_m3'])
            for _ in range(steps):
                left=[line[0]]+line[:-1]
                right=line[1:]+[boundary if u<0 else line[-1]]
                line=[c+dt*(50*(l-2*c+r)/(dx*dx)-u*((c-l) if u>=0 else (r-c))/dx)
                      for l,c,r in zip(left,line,right)]
            for zone in [1,2,3,4,5,6,7,8,9,0]:
                row=next(stats)
                require([int(row[k]) for k in ('member','hour','zone')]==[member,hour,zone],row)
                j=(zone-1)%3
                subset=line[j*(n//3):(j+1)*(n//3)] if zone else line
                height=n//3 if zone else n
                require(int(row['cells'])==len(subset)*height,row)
                for key in ['mean','weighted']: compare(row[key],math.fsum(subset)/len(subset))
                compare(row['max'],max(subset))
                for th in (150,250):
                    require(int(row['gt'+str(th)])==height*sum(x>th for x in subset),row)
            center=next(centers)
            compare(center['center_pm25'],(line[n//2-1]+line[n//2])/2)
            for rank in range(1,21):
                spot=next(hot)
                require(int(spot['rank'])==rank and 0<=int(spot['y'])<n and 0<=int(spot['x'])<n,spot)
                compare(spot['pm25'],max(line))
                compare(spot['pm25'],line[int(spot['x'])])
            q=n//120
            for x in range(120):
                avg=math.fsum(line[x*q:x*q+q])/q
                risk[hour-1][x][0]+=avg>150
                risk[hour-1][x][1]+=avg>250
    for stream in (stats,centers,hot): require(next(stream,None) is None,'Extra rows')
    count=0
    for row in rows(base/'map.csv'):
        h,i=divmod(count,14400)
        y,x=divmod(i,120)
        require(list(map(int,row.values()))==[h+1,x,y,*risk[h][x],members],row)
        count+=1
    require(count==691200,'Map size')
    print(tier,'PASS: members',members,'hours 48, map rows',count,'max absolute error',max(errors),flush=True)

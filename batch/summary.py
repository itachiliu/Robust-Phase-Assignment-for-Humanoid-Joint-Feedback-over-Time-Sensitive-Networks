"""Reproduce the disaggregated results in Sec. VI-F. Run after batch.py and assess.py."""
import csv
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def read(stem):
    with (ROOT/(stem+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))
assert __debug__, "Run with assertions enabled"
selected = read('selected')
assert len({r['id'] for r in selected})==32 and sorted(Counter(r['stratum'] for r in selected).values())==[8]*4
table=read('batch_results')
assert len(table)==len({(r['id'],r['mapping'],r['mask'],r['delta_us']) for r in table})==16384
assert max(int(r['max_abs_error_ns']) for r in table)==0
assert all(int(r['inet_on_time'])==int(r['python_on_time']) for r in table)
rows=[]
for delay in [8,12,16,20]:
    count=[int(r['inet_on_time']) for r in table if int(r['delta_us'])==delay]
    assert len(count)==4096
    rows.append([delay,len(count),count.count(24),24*len(count),sum(count),24*len(count)-sum(count)])
assert [x[2] for x in rows]==[1888,1661,1479,1305]
assert [sum(x[j] for x in rows) for j in (3,4,5)]==[393216,356794,36422]
with (ROOT/'by_delay.csv').open('w',newline='') as f:
    out=csv.writer(f)
    out.writerow(['delay_us','cycles','all_on_time_cycles','timestamps','on_time_frames','drain_frames'])
    out.writerows(rows)
print('Delay, cycles, complete cycles, timestamps, on time, drain:',rows)
q={(r['id'],r['method']):int(r['q']) for r in read('unequal')}
assert len(q)==64
d={r['id']:q[r['id'],'skip_empty']-q[r['id'],'block'] for r in selected}
print('Rotation vs. block:',Counter('higher' if x>0 else 'lower' if x<0 else 'tie' for x in d.values()))
assert [sum(x>0 for x in d.values()),sum(x==0 for x in d.values()),sum(x<0 for x in d.values())]==[18,12,2]
assert {i:x for i,x in d.items() if x<0}=={'4881':-2,'7645':-1}
r=next(r for r in read('unequal') if r['id']=='4881' and r['method']=='skip_empty')
assert (q['4881','block'],int(r['q']),int(r['cut_ns']),int(r['slots']),int(r['demand']))==(7,5,27000,14,15)
assert set(map(int,r['witness'].split()))=={0,1,2,3,5}
print('Reversal at schedule 4881:',r)

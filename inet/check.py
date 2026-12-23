from pathlib import Path
import sys
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
from certify import profile,replay,save
W=[(8000,17000),(18000,27000),(36000,50000)]
cases=[]
for k in ('block','striped'):
    for mask in range(64):
        r=[b if mask&(1<<g) else a for a,b,g in profile(k,12)]
        cases.append((k,mask,r))
if '--generate' in sys.argv:
    with (root/'trace.txt').open('w') as f:
        for _,_,values in cases:print(*values,file=f)
else:
    raw=[int(x) for x in (root/'completed.txt').read_text().splitlines()]
    assert len(raw)==24*128
    rows=[]
    for i,(k,mask,r) in enumerate(cases):
        expected=replay(W+[(100000,140000)],r)
        observed=[t-i*1000000 for t in raw[24*i:24*(i+1)]]
        assert observed==expected,(i,observed,expected)
        rows.append([k,mask,mask.bit_count(),sum(t<=50000 for t in observed),observed[-1],max(abs(x-y) for x,y in zip(expected,observed))])
    save('inet_check','mapping mask groups on_time last_ns max_error_ns',rows)
    print('Verified',len(raw),'frame completions. Max absolute difference (ns):',max(x[-1] for x in rows))
    for k in ('block','striped'):print(k,sum(x[0]==k and x[3]==24 for x in rows),'successful subsets')

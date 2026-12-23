"""Quick check of stored results and fresh independent replays. Do not run with -O."""
from collections import Counter
from certify import *
import sys
import subprocess

if not __debug__:raise RuntimeError("Run without optimization")
schedules=list(layout())
assert len(schedules)==len(set(schedules))==18360
counts=Counter()
hist=Counter()
with (ROOT/'layouts.csv').open() as f:
    assert [list(map(int,r)) for r in list(csv.reader(f))[1:]]==[[i,*sum(w,())] for i,w in enumerate(schedules)]
with (ROOT/'audit.csv').open() as f:
    for i,r in enumerate(csv.DictReader(f)):
        d=int(r['delta_us']);m=r['mapping'];q=int(r['first_fail']);j=int(r['id'])
        assert i==j+18360*((d//4-2)*2+int(m=='striped'))
        assert q==next((k for k in range(7) if int(r['f'+str(k)])),7)
        counts[m,d]+=1
        hist[m,d,q]+=1
        if j%601==0:
            w=schedules[j];a=profile(m,d)
            assert certificate(w,a)[0]==exhaustive(w,a)[0]==q
assert len(counts)==8 and set(counts.values())=={18360}
with (ROOT/'results.csv').open() as f:
    for r in csv.DictReader(f):
        k=int(r['budget']);d=int(r['delta_us']);m=r['mapping']
        assert sum(hist[m,d,j] for j in range(k+1,8))==int(r['safe'])
        if k==2 and d==12:assert int(r['safe'])=={'block':3255,'striped':9332}[m]
print("Checked 146,880 stored decisions, sampled 248 for fresh exhaustive replay.")
w=((8000,17000),(18000,27000),(36000,50000))
for m,q,expected in [('block',2,22),('striped',4,24)]:
    a=profile(m,12)
    c=certificate(w,a)
    assert c[0]==q
    assert not case(w,a,c[2])
    assert len(replay(w,[b if g<2 else l for l,b,g in a]))==expected
    print(m,'first fail, cut (ns), witness, slots, demand:',c)
for script in ('cyclic.py','inet/check.py'):
    subprocess.run([sys.executable,str(ROOT/script)],check=True)

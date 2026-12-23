from certify import *
from itertools import combinations
from statistics import median
from collections import defaultdict
import random
def count_ties():
    profiles = defaultdict(list)
    for d in [8,12,16,20]:
        ts=list(range(4,28+d))
        base=[i%6 for i in range(24)]
        rows=[]
        for seed in [-1]+list(range(2027,3027)):
            if seed==-1: labels=base
            else:
                rng=random.Random(seed);labels=[]
                for _ in range(4):
                    p=list(range(6));rng.shuffle(p);labels+=p
            # Independent calculation: at each integer cut, count the two most frequent labels
            # in the movable interval. All endpoints lie on integer microseconds.
            demand=[]
            for t in ts:
                part=labels[max(0,t-4-d):min(24,t-4)]
                inc=sum(sorted([part.count(g) for g in range(6)])[-2:])
                demand.append(max(0,28-t)+inc)
            if seed==-1:default=demand
            else:
                assert all(a>=b for a,b in zip(demand,default))
                rows.append([d,seed,int(demand==default),max(a-b for a,b in zip(demand,default))])
        print(d,'identical demand vectors',sum(x[2] for x in rows),'max difference',max(x[3] for x in rows))
        if d in (8,20):assert all(x[2] for x in rows)
        profiles[d]=rows
    save('cut_compare','delay_us seed same_demand_at_all_cuts max_extra_frames',sum(profiles.values(),[]))
def unequal():
    sizes=[6,6,4,4,2,2]; delays=[8,12,16,20,8,12]
    A=[g for g,z in enumerate(sizes) for _ in range(z)]
    B=[g for h in range(max(sizes)) for g,z in enumerate(sizes) if h<z]
    W=list(layout())
    selected=[int(r['id'])for r in csv.DictReader((ROOT/'selected.csv').open())]
    rows=[]
    for label,groups in [('block',A),('skip_empty',B)]:
        jobs=[(1000*(4+i),1000*(4+i+delays[g]),g) for i,g in enumerate(groups)]
        stats=Counter()
        for i in selected:
            w=W[i]
            q,t,z,c,h=certificate(w,jobs)
            brute,hist=exhaustive(w,jobs)
            assert brute==q
            if q<=6:assert not case(w,jobs,z)
            stats[q]+=1
            rows.append([i,label,q,brute,t,' '.join(map(str,z)),c,h,*hist])
        print(label,stats)
    save('unequal','id method q q_replay cut_ns witness slots demand failures0 failures1 failures2 failures3 failures4 failures5 failures6',rows)
if __name__=="__main__":
    count_ties();unequal()
    # Compare the stronger demand identity with Table II's original passing-count statistic.
    base=list(csv.DictReader((ROOT.parent/'allocations.csv').open()))
    for delay in ('8','12','16','20'):
        part=[r for r in base if r['delay_us']==delay]
        cyclic=next(int(r['passed']) for r in part if r['method']=='striped')
        ties=sum(int(r['passed'])==cyclic for r in part if r['method']=='round')
        assert ties=={'8':1000,'12':92,'16':503,'20':1000}[delay]
        print(delay,'Table II ties',ties)

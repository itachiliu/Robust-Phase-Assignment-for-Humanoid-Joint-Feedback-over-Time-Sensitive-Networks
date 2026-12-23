"""Extra checks independent of the three-window design sweep."""
from certify import *
from cyclic import fast
from itertools import product
import random,time,statistics

def small():
    # Two windows on an eight-tick horizon and three jobs in two groups.
    # Enumerate EVERY individual integer release, not just the upper bounds.
    count=0
    for a,b,c,d in combinations(range(9),4):
        w=((a,b),(c,d))
        for p in (1,2):
            for ua,ub,uc in product((2,4,6),repeat=3):
                jobs=[(1,ua,0),(2,ub,1),(2,uc,0)]
                worst=3
                for mask in (0,1,2,3):
                    bounds=[u if (mask>>g)&1 else l for l,u,g in jobs]
                    good=True
                    for r in product(*(range(x+1) for x in bounds)):
                        if len(replay(w,r,p))<3:good=False
                    if not good:worst=min(worst,mask.bit_count())
                assert worst==certificate(w,jobs,p)[0]
                count+=1
    print('small cases',count)

def mapped():
    w=((8000,17000),(18000,27000),(36000,50000))
    rng=random.Random(2027)
    rows=[]
    for i in range(1000):
        labels=[x//4 for x in range(24)]
        rng.shuffle(labels)
        jobs=[(a,b,labels[j]) for j,(a,b,_) in enumerate(profile('block',12))]
        k,t,z,c,d=certificate(w,jobs)
        brute,h=exhaustive(w,jobs)
        assert k==brute and k<=4
        rows.append([i,''.join(map(str,labels)),k,64-sum(h)])
    print('random mapping histogram',Counter(r[2] for r in rows))
    print('best absolute successes',max(r[-1] for r in rows))
    save('permutations','id mapping first_fail passing_subsets',rows)

def scale():
    rows=[]
    for m in [4,6,8,10,12,14,16,32,64]:
        n=4*m
        jobs=[(1000*i,1000*i+2000*m,i%m) for i in range(n)]
        w=[(1000*m,3000*m),(4000*m,7000*m)]
        times=[]
        for func in ([fast,certificate,exhaustive] if m<=14 else [fast,certificate]):
            t=[]
            for _ in range(7):
                start=time.perf_counter_ns()
                k=func(w,jobs) if func is fast else func(w,jobs)[0]
                t.append(time.perf_counter_ns()-start)
            times.append(statistics.median(t)/1000)
            assert k==certificate(w,jobs)[0]
        rows.append([m,n,k,*times] if len(times)==3 else [m,n,k,*times,''])
    print('runtime',rows)
    save('runtime','groups frames first_fail fast_us certificate_us enumeration_us',rows)
if __name__=='__main__':
    small()
    mapped()
    scale()

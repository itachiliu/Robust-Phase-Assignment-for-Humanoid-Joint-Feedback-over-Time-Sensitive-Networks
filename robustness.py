"""Allocation baselines on identical gate schedules. Python 3.10+."""
from certify import *
from statistics import median
from bisect import bisect_left

def draw(kind,seed):
    rng=Random(seed)
    if kind=='shuffle':
        a=[i//4 for i in range(24)]
        rng.shuffle(a)
    elif kind=='round':
        a=[]
        for _ in range(4):
            order=list(range(6))
            rng.shuffle(order)
            a.extend(order)
    else:
        a=[g for _,_,g in profile(kind,12)]
    assert sorted(a)==[i//4 for i in range(24)]
    return a

def threshold(jobs,budget=2):
    ts=sorted(set(x for lo,hi,g in jobs for x in (lo,hi)))
    return ts,tuple(sum(lo>=t for lo,_,_ in jobs)+sum(sorted(
        Counter(g for lo,hi,g in jobs if lo<t<=hi).values(),reverse=True)[:budget])
        for t in ts)

def run():
    W=list(layout())
    out=[];hist=[]; examples=[]; confidence=[]
    for delta in (8,12,16,20):
        ts=threshold(profile('striped',delta))[0]
        # sets of layouts supporting a demand at each cut, as integer bit masks
        masks=[];allmask=(1<<len(W))-1
        for t in ts:
            freq=[0]*25
            for i,w in enumerate(W):
                h=min(24,capacity(w,t))
                freq[h]|=1<<i
            for i in range(23,-1,-1):freq[i]|=freq[i+1]
            masks.append(freq)
        def passed(dem):
            m=allmask
            for j,h in enumerate(dem):m&=masks[j][h]
            return m
        fixed={}
        for kind in ('striped','block','shuffle','round'):
            values=[];lhs=[];union=0
            for seed in (range(2027,3027) if kind in ('shuffle','round') else [-1]):
                labels=draw(kind,seed)
                jobs=[(lo,hi,labels[i]) for i,(lo,hi,_) in enumerate(profile(kind,delta))]
                cuts,dem=threshold(jobs)
                assert ts==cuts
                flag=passed(dem)
                fixed.setdefault(kind,flag)
                assert flag & ~fixed['striped']==0
                if seed in (-1,2027,2028,2030,2066,3026):
                    for j in range(0,len(W),521):
                        assert bool(flag>>j&1)==(exhaustive(W[j],jobs)[0]>2)
                union|=flag
                values.append(flag.bit_count())
                lhs.append(dem)
                out.append([delta,kind,seed,''.join(map(str,labels)),flag.bit_count(),(flag&~fixed.get('block',allmask)).bit_count()])
            hist.append([delta,kind,min(values),median(values),max(values),sum(v==fixed['striped'].bit_count() for v in values),union.bit_count()])
            print(hist[-1],flush=True)
            if delta==12 and kind=='round':
                idx=values.index(min(values))
                found=passed(lhs[idx])
                j=((fixed['striped']^found)&-(fixed['striped']^found)).bit_length()-1
                print('example',idx+2027,draw('round',idx+2027),j,W[j] if j>=0 else '-')
    save('allocations','delay_us method seed groups passed additional_to_block',out)
    save('comparison','delay_us method minimum median maximum ties_cyclic union',hist)

if __name__=='__main__':run()

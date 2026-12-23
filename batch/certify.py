"""Certify an ordered list of disjoint, maximal gate openings in integer ns."""
from collections import Counter
from itertools import combinations
from random import Random
import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parent
P=1184

def capacity(w,t,p=P,pooled=False):
    pieces=[max(0,b-max(a,t)) for a,b in w]
    return sum(pieces)//p if pooled else sum(d//p for d in pieces)

def certificate(w,jobs,p=P,pooled=False):
    """jobs are (nominal bound, delayed bound, group id). Return first failure cardinality."""
    groups={g for _,_,g in jobs}
    best=(len(groups)+1,None,(),None,None)
    for t in sorted({x for l,u,_ in jobs for x in (l,u)}):
        cap=capacity(w,t,p,pooled)
        base=sum(l>=t for l,_,_ in jobs)
        extra=Counter(g for l,u,g in jobs if l<t<=u)
        chosen=[]
        demand=base
        for g in sorted(extra,key=lambda g:(-extra[g],g)):
            if demand>cap: break
            demand+=extra[g]
            chosen.append(g)
        if demand>cap and len(chosen)<best[0]:
            best=(len(chosen),t,tuple(chosen),cap,demand)
    return best

def replay(w,releases,p=P):
    """Independent forward FIFO. Return successful completions in this cycle."""
    out=[]
    j=0
    now=0
    for r in sorted(releases):
        while j<len(w):
            a,b=w[j]
            start=max(now,r,a)
            if start+p<=b:
                now=start+p
                out.append(now)
                break
            j+=1
        else: break
    return out

def case(w,jobs,selected,p=P):
    return len(replay(w,[u if g in selected else l for l,u,g in jobs],p))==len(jobs)

def exhaustive(w,jobs,p=P):
    groups=sorted({g for l,u,g in jobs})
    failures=[]
    for k in range(len(groups)+1):
        failures.append(sum(not case(w,jobs,z,p) for z in combinations(groups,k)))
    return next((k for k,x in enumerate(failures) if x),len(groups)+1),failures

def layout():
    # Enumerate admissible partitions in lexicographic order.
    for x in range(6,21):
        for y in range(6,27-x):
            z=32-x-y
            for start in range(0,17):
                for gap in range(1,18-start):
                    mid=start+x+gap
                    yield tuple((a*1000,b*1000) for a,b in
                        ((start,start+x),(mid,mid+y),(50-z,50)))

def profile(kind,delta):
    return [(4000+i*1000,4000+i*1000+delta*1000,i//4 if kind=='block' else i%6)
            for i in range(24)]

def save(name,headers,rows):
    with (ROOT/(name+'.csv')).open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(headers.split())
        writer.writerows(rows)

def main():
    layouts=list(layout())
    assert len(set(layouts))==len(layouts)
    sample=layouts
    save('layouts','id a1 b1 a2 b2 a3 b3',[[i,*sum(w,())] for i,w in enumerate(sample)])
    print('universe',len(layouts))
    rows=[]
    details=[]
    for delta in (8,12,16,20):
        for kind in ('block','striped'):
            jobs=profile(kind,delta)
            independent=[(a,b,i) for i,(a,b,g) in enumerate(jobs)]
            hist=Counter()
            for i,w in enumerate(sample):
                exact,t,z,c,d=certificate(w,jobs)
                brute,fail=exhaustive(w,jobs)
                assert exact==brute and (exact==7 or not case(w,jobs,z))
                pooled=certificate(w,jobs,pooled=True)[0]
                individual=certificate(w,independent)[0]
                hist[exact]+=1
                details.append([i,kind,delta,exact,t,' '.join(map(str,z)),c,d,pooled,individual,*fail])
            sub=details[-len(sample):]
            for k in (1,2,3):
                counts=[sum(pred(r) for r in sub) for pred in (
                  lambda r:r[3]>k, lambda r:r[3]==7,lambda r:r[3]>0 and r[3]<=k,
                  lambda r:r[3]<=k<r[8], lambda r:r[3]>k and r[9]<=4*k,
                  lambda r:r[3]<=k<r[9],lambda r:r[3]==0)]
                rows.append([kind,delta,k,*counts])
            print(kind,delta,sorted(hist.items()),rows[-2])
    save('results','mapping delta_us budget safe all_late nominal_false_accept pooled_false_accept frame4_false_reject frame1_false_accept nominal_fail',rows)
    save('audit','id mapping delta_us first_fail cut_ns witness capacity demand pooled_fail frame_fail f0 f1 f2 f3 f4 f5 f6',details)
if __name__=='__main__':main()

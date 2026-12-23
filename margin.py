"""Common additive error on arrival bounds at a paired group budget."""
from robustness import *
from itertools import combinations

def margin(w,cuts,dem,p=P):
    slots=[b-j*p for a,b in reversed(w) for j in range(1,1+(b-a)//p)]
    if max(dem)>len(slots):return None
    return min(slots[h-1]-t for t,h in zip(cuts,dem) if h)

def run():
    schedules=list(layout())
    rows=[]
    for name in ('block','striped'):
        jobs=profile(name,12)
        ts,dem=threshold(jobs)
        scenarios=[sorted(u if g in B else l for l,u,g in jobs) for B in combinations(range(6),2)]
        def passes(w,d):
            return all(len(replay(w,[t+d for t in r]))==24 for r in scenarios)
        margin_list=[]
        for i,w in enumerate(schedules):
            value=margin(w,ts,dem)
            safe=value is not None and value>=0
            if safe:
                assert passes(w,value) and not passes(w,value+1)
                margin_list.append(value)
            else:
                assert not passes(w,0)
            rows.append([i,name,int(safe),value if safe else ''])
        print(name,len(margin_list),median(margin_list),max(margin_list),[(d,sum(x>=d for x in margin_list)) for d in (0,50,100,250,500,750,1000,1500,2000,3000,4000)])
        print('example',margin(((8000,17000),(18000,27000),(36000,50000)),ts,dem))
    save('margins','id method safe margin_ns',rows)
    w=schedules[368]
    for name in ('round','striped'):
        labels=draw(name,2027)
        a=[(lo,hi,labels[i]) for i,(lo,hi,g) in enumerate(profile(name,12))]
        print('round example',w,name,labels,certificate(w,a))
        assert certificate(w,a)[0]==exhaustive(w,a)[0]==(2 if name=='round' else 3)
if __name__=='__main__':run()

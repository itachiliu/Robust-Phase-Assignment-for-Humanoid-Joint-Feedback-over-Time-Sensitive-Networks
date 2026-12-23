"""Inverse budget for ordered bounds. Units are arbitrary integer ticks."""
from bisect import bisect_left
from certify import *

def fast(w,jobs,p=P):
    # jobs are in phase order. Both lists must be nondecreasing.
    lo=[l for l,u,g in jobs]
    hi=[u for l,u,g in jobs]
    G=len({g for _,_,g in jobs})
    assert G>0 and len(jobs)%G==0 and all(g==i%G for i,(_,_,g) in enumerate(jobs))
    assert all(lo[i]<=lo[i+1] and hi[i]<=hi[i+1] for i in range(len(lo)-1))
    closes=[b for a,b in w]
    rem=[0]*(len(w)+1)
    for j in reversed(range(len(w))):rem[j]=rem[j+1]+(closes[j]-w[j][0])//p
    q=G+1
    for t in sorted(set(lo+hi)):
        j=bisect_left(closes,t)
        cap=(rem[j+1]+(closes[j]-max(t,w[j][0]))//p) if j<len(w) else 0
        h=bisect_left(lo,t)
        slack=cap-(len(lo)-h)
        if slack<0:return 0
        count=h-bisect_left(hi,t)
        if count<=slack:continue
        a,b=divmod(count,G)
        if slack<b*(a+1):
            k=1+slack//(a+1)
        else:
            k=b+1+(slack-b*(a+1))//a
        q=min(q,k)
    return q

def verify():
    layouts=list(layout())
    total=0
    with (ROOT/'audit.csv').open() as f:
        for r in csv.DictReader(f):
            if r['mapping']=='striped':
                q=fast(layouts[int(r['id'])],profile('striped',int(r['delta_us'])))
                assert q==int(r['first_fail'])
                total+=1
    print('Cyclic fast-path cases',total)
    assert total==73440
    w=[(0,4),(5,6)]
    for groups,expect in [([0,1,0,1],1),([0,0,1,1],2)]:
        j=list(zip([0,1,2,3],[5,1,5,3],groups))
        assert certificate(w,j,1)[0]==exhaustive(w,j,1)[0]==expect
if __name__=='__main__':verify()

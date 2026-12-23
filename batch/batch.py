"""Paired validation. Standard library only, plus the compiled INET model for --run."""
from certify import *
import os,sys,subprocess
from itertools import combinations
from collections import defaultdict
from random import Random
deltas=(8,12,16,20)
kinds=('block','striped')
def select(ws):
    rng=Random(2027);bins=defaultdict(list)
    for j,w in enumerate(ws):
        p=[profile(x,12) for x in kinds]
        def ok(a):return all(case(w,a,b) for b in combinations(range(6),2))
        # use forward replay, not the suffix test, to stratify at 12 us
        label=('nominal-fail' if not case(w,p[0],()) else
               'both' if ok(p[0]) else 'cyclic-only' if ok(p[1]) else 'neither')
        bins[label].append(j)
    print({k:len(v)for k,v in bins.items()})
    return [(cat,i) for cat in ('nominal-fail','neither','cyclic-only','both') for i in sorted(rng.sample(bins[cat],8))]
def setup(w):
    (a,b),(c,d),(e,f)=w
    intervals=[b-a,c-b,d-c,e-d,f-e,100000-f,40000,860000+a]
    assert sum(intervals)==1000000
    s=(ROOT/'omnetpp.ini').read_text().split('*.ctrl.offset')[0]
    s+='*.ctrl.offset = '+str(-a)+'ns\n*.ctrl.durations = ['+','.join(str(t)+'ns' for t in intervals)+']\n'
    return s
def main():
    run='--run' in sys.argv
    if run:
        inet=Path(os.environ['INET_ROOT'])
        excludes=';'.join((inet/'.nedexclusions').read_text().splitlines())
        ws=list(layout())
        selection=select(ws)
        save('selected','stratum id',selection)
    else:
        ws=list(layout())
        selection=[(a,int(b))for a,b in list(csv.reader((ROOT/'selected.csv').open()))[1:]]
    cases=[(delta,which,mask,[hi if mask>>g&1 else lo for lo,hi,g in profile(which,delta)])for delta in deltas for which in kinds for mask in range(64)]
    assert len(cases)==512
    logdir=ROOT/'logs'
    if run:
        logdir.mkdir(exist_ok=True)
        (ROOT/'trace.txt').write_text(''.join(' '.join(map(str,r))+'\n' for _,_,_,r in cases))
    table=[];errs=[]
    for label,i in selection:
        w=ws[i];ini=setup(w);log=logdir/f'{i}.txt'
        if run:
            (ROOT/'test.ini').write_text(ini)
            (ROOT/'completed.txt').unlink(missing_ok=True)
            p=subprocess.run(['./replay','-u','Cmdenv','-n',f'.:{inet}/src','-x',excludes,'test.ini'],capture_output=True,text=True,cwd=ROOT)
            if p.returncode!=0:raise Exception((p.stdout+p.stderr)[-1000:])
            (ROOT/'completed.txt').replace(log)
        raw=list(map(int,log.read_text().splitlines()))
        assert len(raw)==24*len(cases)
        for j,(delta,which,mask,r) in enumerate(cases):
            sim=[x-1000000*j for x in raw[j*24:(j+1)*24]]
            expected=replay(w+((100000,140000),),r)
            err=max(abs(a-b) for a,b in zip(sim,expected))
            if err:errs.append((i,j,err))
            table.append([label,i,*sum(w,()),delta,which,mask,sum(t<=50000 for t in sim),sum(t<=50000 for t in expected),err])
        print(i,len(raw),len(errs),flush=True)
    save('batch_results','stratum id a1 b1 a2 b2 a3 b3 delta_us mapping mask inet_on_time python_on_time max_abs_error_ns',table)
    print('cycles',len(table),'completions',24*len(table),'max error',max(r[-1] for r in table),'on time completions',sum(r[-3] for r in table),'mismatches',len(errs),errs[:4])
    assert not errs
if __name__=='__main__': main()

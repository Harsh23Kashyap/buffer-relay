from pathlib import Path
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]

def validate(c):
    n,L,H=c['hops'],c['packet_bytes'],c['header_bytes']
    if any(type(v)is not int for v in (n,L,H)) or not 1<=n<=10 or not 1<=H<=L:raise ValueError('invalid path/header/packet')
    qs=c['quantum_bytes']
    if len(qs)!=n+1 or any(type(q)is not int or q<1 for q in qs):raise ValueError('positive allocation quantum required per node')
    if F(c['cap_multiplier'])<1:raise ValueError('cap must retain pure store feasibility')

def rounded(value,q):return (value+q-1)//q*q

@lru_cache(None)
def plan(n,L,H,qs,pattern):
    assert len(pattern)==n-1 and not set(pattern)-{'C','S'}
    starts=[0]
    for role in pattern:starts.append(starts[-1]+(H if role=='C' else L))
    finish=starts[-1]+L;finals=[i for i,role in enumerate(pattern,1) if role=='S']+[n]
    reservations=[]
    for i in range(n+1):
        role='source' if i==0 else 'destination' if i==n else 'cut' if pattern[i-1]=='C' else 'checkpoint'
        acquire=0 if i==0 else starts[i-1]
        if role=='cut':release=starts[i]+L;size=rounded(H,qs[i])
        elif role=='destination':release=finish;size=rounded(L,qs[i])
        else:
            next_final=next(j for j in finals if j>i);release=starts[next_final-1]+L;size=rounded(L,qs[i])
        reservations.append(dict(node=i,role=role,bytes=size,acquire=acquire,release=release))
    times=sorted({t for r in reservations for t in [r['acquire'],r['release']]});active={};events=[];area=peak=0;peak_interval=None
    for k,t in enumerate(times):
        released=[r['node'] for r in reservations if r['release']==t];acquired=[r['node'] for r in reservations if r['acquire']==t]
        for i in released:active.pop(i)
        for i in acquired:active[i]=reservations[i]['bytes']
        duration=times[k+1]-t if k+1<len(times) else 0;size=sum(active.values())
        events.append(dict(time=t,released=released,acquired=acquired,active_nodes=sorted(active),reserved_bytes=size,duration=duration))
        area+=size*duration
        if duration and size>peak:peak=size;peak_interval=[t,t+duration]
    assert not active and sum(r['bytes']*(r['release']-r['acquire']) for r in reservations)==area
    return dict(pattern=pattern,completion_ticks=finish,cut_count=pattern.count('C'),peak_bytes=peak,reserved_byte_ticks=area,earliest_peak_interval=peak_interval,output_start_ticks=starts,reservations=reservations,events=events)

def patterns(n):return [''.join(x) for x in product('CS',repeat=n-1)]
def periodic_patterns(n):return sorted({''.join('S' if i%k==offset else 'C' for i in range(1,n)) for k in range(1,n+1) for offset in range(k)})

def run_case(c):
    validate(c);n,L,H=c['hops'],c['packet_bytes'],c['header_bytes'];qs=tuple(c['quantum_bytes']);plans={z:plan(n,L,H,qs,z) for z in patterns(n)};sf=plans['S'*(n-1)];ct=plans['C'*(n-1)];cap=sf['peak_bytes']*F(c['cap_multiplier']);feasible=[z for z,r in plans.items() if r['peak_bytes']<=cap];periodic=[z for z in periodic_patterns(n) if z in feasible];key=lambda z:(plans[z]['completion_ticks'],plans[z]['reserved_byte_ticks'],z)
    opt=min(feasible,key=key);simple=min(periodic,key=key);t=plans[opt]['completion_ticks'];st=plans[simple]['completion_ticks']
    receipts={k:dict(**r,admissible=r['peak_bytes']<=cap) for k,r in [('store',sf),('cut',ct),('periodic',plans[simple]),('optimal',plans[opt])]}
    return dict(id=c['id'],cap_bytes=str(cap),candidate_count=len(plans),feasible_count=len(feasible),periodic_candidate_count=len(periodic_patterns(n)),periodic_feasible_count=len(periodic),optimal_completion_ties=sum(plans[z]['completion_ticks']==t for z in feasible),verdict='lower' if t<st else 'tie' if t==st else 'higher',receipts=receipts)

def summarize(records):
    return dict(contexts=len(records),lower=sum(r['verdict']=='lower' for r in records),tie=sum(r['verdict']=='tie' for r in records),higher=sum(r['verdict']=='higher' for r in records),all_cut_cap_violations=sum(not r['receipts']['cut']['admissible'] for r in records),optimal_faster_than_store=sum(r['receipts']['optimal']['completion_ticks']<r['receipts']['store']['completion_ticks'] for r in records),optimal_slower_than_all_cut=sum(r['receipts']['optimal']['completion_ticks']>r['receipts']['cut']['completion_ticks'] for r in records),cut_peak_higher_than_store=sum(r['receipts']['cut']['peak_bytes']>r['receipts']['store']['peak_bytes'] for r in records),cut_area_lower_than_store=sum(r['receipts']['cut']['reserved_byte_ticks']<r['receipts']['store']['reserved_byte_ticks'] for r in records),optimal_area_higher_than_periodic=sum(r['receipts']['optimal']['reserved_byte_ticks']>r['receipts']['periodic']['reserved_byte_ticks'] for r in records),maximum_completion_saving_over_periodic=max(r['receipts']['periodic']['completion_ticks']-r['receipts']['optimal']['completion_ticks'] for r in records))

if __name__=='__main__':
    seal=json.loads((ROOT/'seal.json').read_text())
    for path,sha in seal['files'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha
    cohort=json.loads((ROOT/'inputs/cohort.json').read_text());records=[run_case(c) for c in cohort['contexts']];out=dict(schema='checkpoint-results-v1',seal=seal,records=records,summary=summarize(records));(ROOT/'results/study.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out['summary'],indent=2))

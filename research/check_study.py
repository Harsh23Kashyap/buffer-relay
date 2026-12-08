"""Independent byte-clock simulator and bitmask exhaustive optimization checks."""
from pathlib import Path
from functools import lru_cache
from fractions import Fraction as Q
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]

def simulate(n,L,H,qs,pattern):
    sent=[0]*n;starts=[None]*n;acquire=[None]*(n+1);release=[None]*(n+1);acquire[0]=0
    roles=['source']+['cut' if v=='C' else 'checkpoint' for v in pattern]+['destination']
    sizes=[q*((H if roles[i]=='cut' else L)//q+bool((H if roles[i]=='cut' else L)%q)) for i,q in enumerate(qs)]
    owner=0;active={};events=[];occupancies=[]
    for t in range(n*L+1):
        removed=[];added=[]
        # Whole-message ACK hands retained copy to the next checkpoint or destination.
        for j in range(1,n+1):
            if roles[j]!='cut' and sent[j-1]==L and j>owner:
                release[owner]=t;owner=j
                if j==n:release[j]=t
        for j in range(1,n):
            if roles[j]=='cut' and sent[j]==L and release[j] is None:release[j]=t
        for j in range(n+1):
            if release[j]==t and j in active:removed.append(j);del active[j]
        # Eligibility is evaluated from bytes that have arrived BEFORE this tick.
        transmit=[]
        for link in range(n):
            available=L if link==0 else sent[link-1];threshold=0 if link==0 else H if pattern[link-1]=='C' else L
            ready=available>=threshold and sent[link]<available and sent[link]<L
            if ready:
                transmit.append(link)
                if starts[link] is None:
                    starts[link]=t;acquire[link+1]=t
        for j in range(n+1):
            if acquire[j]==t:added.append(j);active[j]=sizes[j]
        if removed or added:events.append(dict(time=t,released=removed,acquired=added,active_nodes=sorted(active),reserved_bytes=sum(active.values())))
        if sent[-1]==L:
            finish=t;assert not active;break
        assert transmit,'deadlock';occupancies.append(sum(active.values()))
        for link in transmit:sent[link]+=1
    else:raise AssertionError('did not finish')
    for i,e in enumerate(events):e['duration']=(events[i+1]['time']-e['time']) if i+1<len(events) else 0
    peak=max(occupancies);first=next(e for e in events if e['duration'] and e['reserved_bytes']==peak)
    rs=[dict(node=i,role=roles[i],bytes=sizes[i],acquire=acquire[i],release=release[i]) for i in range(n+1)]
    return dict(pattern=pattern,completion_ticks=finish,cut_count=pattern.count('C'),peak_bytes=peak,reserved_byte_ticks=sum(occupancies),earliest_peak_interval=[first['time'],first['time']+first['duration']],output_start_ticks=starts,reservations=rs,events=events)

@lru_cache(None)
def metrics(n,L,H,qs,z):
    r=simulate(n,L,H,qs,z);return r['completion_ticks'],r['peak_bytes'],r['reserved_byte_ticks']

def candidate_patterns(n):return [''.join('S' if mask&(1<<(n-2-i)) else 'C' for i in range(n-1)) for mask in range(1<<(n-1))]
def periodic_set(n):
    out=set()
    for step in range(1,n+1):
        for offset in range(step):out.add(''.join('S' if (i-offset)%step==0 else 'C' for i in range(1,n)))
    return sorted(out)

def check_case(c,got):
    n,L,H=c['hops'],c['packet_bytes'],c['header_bytes'];qs=tuple(c['quantum_bytes']);zs=candidate_patterns(n);sv=metrics(n,L,H,qs,'S'*(n-1));cap=Q(c['cap_multiplier'])*sv[1]
    plans={z:metrics(n,L,H,qs,z) for z in zs};admitted=[z for z,v in plans.items() if v[1]<=cap];periods=periodic_set(n);per=[z for z in periods if z in admitted];key=lambda z:(plans[z][0],plans[z][2],z)
    opt=min(admitted,key=key);periodic=min(per,key=key);t,st=plans[opt][0],plans[periodic][0]
    fields=dict(id=c['id'],cap_bytes=str(cap),candidate_count=len(zs),feasible_count=len(admitted),periodic_candidate_count=len(periods),periodic_feasible_count=len(per),optimal_completion_ties=sum(plans[z][0]==t for z in admitted),verdict='lower' if t<st else 'tie' if t==st else 'higher')
    for k,v in fields.items():assert got[k]==v,(c['id'],k,got[k],v)
    for name,z in [('store','S'*(n-1)),('cut','C'*(n-1)),('periodic',periodic),('optimal',opt)]:
        expected=simulate(n,L,H,qs,z);expected['admissible']=expected['peak_bytes']<=cap
        assert got['receipts'][name]==expected,(c['id'],name,[(k,got['receipts'][name].get(k),v) for k,v in expected.items() if got['receipts'][name].get(k)!=v])
    return len(zs)

def verify(inputs,data):
    assert len(inputs['contexts'])==len(data['records'])==648
    checked=sum(check_case(c,r) for c,r in zip(inputs['contexts'],data['records']));rs=data['records']
    summary=dict(contexts=648,lower=sum(r['verdict']=='lower' for r in rs),tie=sum(r['verdict']=='tie' for r in rs),higher=sum(r['verdict']=='higher' for r in rs),all_cut_cap_violations=sum(not r['receipts']['cut']['admissible'] for r in rs),optimal_faster_than_store=sum(r['receipts']['optimal']['completion_ticks']<r['receipts']['store']['completion_ticks'] for r in rs),optimal_slower_than_all_cut=sum(r['receipts']['optimal']['completion_ticks']>r['receipts']['cut']['completion_ticks'] for r in rs),cut_peak_higher_than_store=sum(r['receipts']['cut']['peak_bytes']>r['receipts']['store']['peak_bytes'] for r in rs),cut_area_lower_than_store=sum(r['receipts']['cut']['reserved_byte_ticks']<r['receipts']['store']['reserved_byte_ticks'] for r in rs),optimal_area_higher_than_periodic=sum(r['receipts']['optimal']['reserved_byte_ticks']>r['receipts']['periodic']['reserved_byte_ticks'] for r in rs),maximum_completion_saving_over_periodic=max(r['receipts']['periodic']['completion_ticks']-r['receipts']['optimal']['completion_ticks'] for r in rs))
    assert data['summary']==summary
    return dict(contexts=648,candidate_metrics_checked=checked,distinct_byte_clock_simulations=metrics.cache_info().currsize,selected_receipts=2592,all_candidate_completion_peak_area_and_all_selected_fields_events_optima_ties_checked=True,summary_exact_match=True,method='Independent integer byte-clock forwarding and ACK state machine, bitmask enumeration; no production imports')

if __name__=='__main__':
    inputs=json.loads((ROOT/'inputs/cohort.json').read_text());data=json.loads((ROOT/'results/study.json').read_text())
    for f,sha in data['seal']['files'].items():assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==sha
    result=verify(inputs,data);(ROOT/'results/independent-check.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

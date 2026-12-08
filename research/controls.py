from pathlib import Path
from copy import deepcopy
import json,subprocess,sys,time,hashlib
import study
import check_study as independent
ROOT=Path(__file__).resolve().parents[1]
inputs=json.loads((ROOT/'inputs/cohort.json').read_text());data=json.loads((ROOT/'results/study.json').read_text());known=[]
for n,L,H,qs,z,finish,peak,area in [(2,16,4,(16,1,16),'S',32,32,1024),(2,16,4,(16,1,16),'C',20,36,656),(1,16,4,(16,16),'',16,32,512),(2,16,16,(16,1,16),'C',32,48,1280),(2,16,4,(16,64,16),'C',20,96,1856),(3,16,4,(16,1,1,16),'CC',24,40,800)]:
 r=study.plan(n,L,H,qs,z);assert (r['completion_ticks'],r['peak_bytes'],r['reserved_byte_ticks'])==(finish,peak,area);assert r==independent.simulate(n,L,H,qs,z);known.append(dict(hops=n,packet=L,header=H,quantum=qs,pattern=z,expected=[finish,peak,area],passed=True))
r=study.plan(2,16,4,(16,1,16),'S');assert r['events'][1]==dict(time=16,released=[0],acquired=[2],active_nodes=[1,2],reserved_bytes=32,duration=16);known.append(dict(case='release before acquire at16, no transient48byte peak',passed=True))
c=inputs['contexts'][333];r=data['records'][333];mutants=[]
for kind in ['tail_release','rounding','ack_retention','peak_overlap','optimum_choice','cap_admission']:
 bad=deepcopy(r);v=bad['receipts']['optimal']
 if kind=='tail_release':next(a for a in v['reservations'] if a['role']=='cut')['release']+=1
 elif kind=='rounding':next(a for a in v['reservations'] if a['role']=='cut')['bytes']-=1
 elif kind=='ack_retention':v['reservations'][0]['release']=v['completion_ticks']
 elif kind=='peak_overlap':v['peak_bytes']+=16
 elif kind=='optimum_choice':bad['receipts']['optimal']=deepcopy(bad['receipts']['periodic'])
 else:bad['receipts']['cut']['admissible']=not bad['receipts']['cut']['admissible']
 try:independent.check_case(c,bad)
 except AssertionError:mutants.append(dict(kind=kind,rejected=True))
 else:raise AssertionError('Missed mutant '+kind)
invalid=[]
for key,value in [('hops',True),('header_bytes',65),('quantum_bytes',[1]),('quantum_bytes',[16,-1,16]),('cap_multiplier','1/2')]:
 bad=deepcopy(inputs['contexts'][0]);bad[key]=value
 try:study.run_case(bad)
 except ValueError:invalid.append(dict(field=key,rejected=True))
 else:raise AssertionError('Accepted malformed '+key)
properties=dict(byte_time_scale=0,pure_store_reversal=0,idle_cut_latency_identity=0,store_latency_identity=0,cap_nesting=0)
for c,r in zip(inputs['contexts'],data['records']):
 n,L,H=c['hops'],c['packet_bytes'],c['header_bytes'];qs=tuple(c['quantum_bytes'])
 assert r['receipts']['cut']['completion_ticks']==L+(n-1)*H;properties['idle_cut_latency_identity']+=1
 assert r['receipts']['store']['completion_ticks']==n*L;properties['store_latency_identity']+=1
 for v in r['receipts'].values():
  scaled=study.plan(n,2*L,2*H,tuple(2*q for q in qs),v['pattern']);assert scaled['completion_ticks']==2*v['completion_ticks'] and scaled['peak_bytes']==2*v['peak_bytes'] and scaled['reserved_byte_ticks']==4*v['reserved_byte_ticks'];properties['byte_time_scale']+=1
 reversed_store=study.plan(n,L,H,tuple(reversed(qs)),'S'*(n-1));assert all(reversed_store[k]==r['receipts']['store'][k] for k in ['completion_ticks','peak_bytes','reserved_byte_ticks']);properties['pure_store_reversal']+=1
 if (c['id']-1)%3<2:assert data['records'][c['id']]['receipts']['optimal']['completion_ticks']<=r['receipts']['optimal']['completion_ticks'];properties['cap_nesting']+=1
before=(ROOT/'results/study.json').read_bytes();start=time.perf_counter();run=subprocess.run([sys.executable,str(ROOT/'research/study.py')],capture_output=True,text=True);elapsed=time.perf_counter()-start;assert run.returncode==0 and before==(ROOT/'results/study.json').read_bytes();(ROOT/'analysis').mkdir(exist_ok=True);(ROOT/'analysis/replay.log').write_text(run.stdout+run.stderr)
result=dict(known=known,mutants=mutants,malformed=invalid,properties=properties,replay=dict(byte_identical=True,elapsed_seconds=elapsed,sha256=hashlib.sha256(before).hexdigest()),note='No prescribed production/checker/control failure observed; corruptions and malformed cases are deliberate rejection controls.')
(ROOT/'results/controls.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

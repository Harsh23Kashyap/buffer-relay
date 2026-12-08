from pathlib import Path
from itertools import product
import json
ROOT=Path(__file__).resolve().parents[1]
def generate():
    contexts=[]
    for n,L,H,profile,mult in product([2,3,4,6,8,10],[16,32,64],[1,4,8],['unit','coarse','alternating','middle-coarse'],['1','5/4','2']):
        quantum=[16]
        for i in range(1,n):
            q=1 if profile=='unit' else 16 if profile=='coarse' else (1 if i%2 else 16) if profile=='alternating' else (64 if abs(2*i-n)<=1 else 1)
            quantum.append(q)
        quantum.append(16)
        contexts.append(dict(id=len(contexts)+1,hops=n,packet_bytes=L,header_bytes=H,profile=profile,quantum_bytes=quantum,cap_multiplier=mult))
    return dict(schema='checkpoint-input-v1',contexts=contexts)
if __name__=='__main__':
    (ROOT/'inputs/cohort.json').write_text(json.dumps(generate(),indent=2)+'\n');print('Generated648 contexts; no scores computed.')

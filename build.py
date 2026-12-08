from pathlib import Path
import json,hashlib,shutil
ROOT=Path(__file__).resolve().parent
if __name__=='__main__':
    out=ROOT/'website';(out/'data').mkdir(parents=True,exist_ok=True);xs=json.loads((ROOT/'inputs/cohort.json').read_text());raw=json.loads((ROOT/'results/study.json').read_text());seal=json.loads((ROOT/'seal.json').read_text())
    for f,sha in seal['files'].items():assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==sha
    groups={};rows=[];combined=[dict(config=c,result=r) for c,r in zip(xs['contexts'],raw['records'])]
    for hops in [2,3,4,6,8,10]:
        cases=[x for x in combined if x['config']['hops']==hops];b=json.dumps(dict(schema='checkpoint-group-v1',hops=hops,cases=cases),separators=(',',':')).encode();name=f'data/hops-{hops}.json';(out/name).write_bytes(b);groups[str(hops)]=dict(file=name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
    for c,r in zip(xs['contexts'],raw['records']):rows.append(dict(id=c['id'],hops=c['hops'],packet_bytes=c['packet_bytes'],header_bytes=c['header_bytes'],profile=c['profile'],cap_bytes=r['cap_bytes'],periodic_ticks=r['receipts']['periodic']['completion_ticks'],optimal_ticks=r['receipts']['optimal']['completion_ticks'],cut_peak=r['receipts']['cut']['peak_bytes'],cut_over_cap=not r['receipts']['cut']['admissible'],verdict=r['verdict']))
    data=dict(schema='checkpoint-site-v1',rows=rows,groups=groups,summary=raw['summary'],seal=seal,raw_study_sha256=hashlib.sha256((ROOT/'results/study.json').read_bytes()).hexdigest(),sources=dict(paper='https://doi.org/10.1016/0376-5075(79)90032-1',author_pdf='https://www.lk.cs.ucla.edu/data/files/Kermani/Virtual%20Cut-through%20A%20New%20Computer%20Communication%20Switching.pdf',reprint_metadata='https://doi.org/10.1016/j.comnet.2014.04.006'))
    b=json.dumps(data,separators=(',',':')).encode();(out/'data/index.json').write_bytes(b);sha=hashlib.sha256(b).hexdigest();js=(ROOT/'src/app.js').read_bytes();name='app.'+hashlib.sha256(js).hexdigest()[:16]+'.js'
    for f in out.glob('app.*.js'):f.unlink()
    (out/name).write_bytes(js);shutil.copy2(ROOT/'src/style.css',out/'style.css');(out/'index.html').write_text((ROOT/'src/index.html').read_text().replace('INDEX_SHA',sha).replace('APP_FILE',name));(out/'404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Trace not found</title><h1>This trace page does not exist.</h1><p><a href="/buffer-relay/">Return to Buffer Relay</a></p></html>');print(json.dumps(dict(app=name,index_bytes=len(b),index_sha256=sha,groups=groups),indent=2))

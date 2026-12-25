"""Audit and optionally repair a user-supplied finite JSON case."""
import argparse
import json
from pathlib import Path
from .model import Model, Context
from .audit import audit
from .repair import repair


def run_case(data,search_budget=100):
    model=Model.from_record(data['model']);ctx=Context.from_record(data['context'])
    source=data['source']
    if not isinstance(source,list) or len(source)!=2 or any(not isinstance(p,list) for p in source):
        raise ValueError('source must contain two lists of decision IDs')
    report=audit(model,ctx,*source)
    result=repair(model,ctx,*source,budget=search_budget)
    return {'audit':report.record(),'repair_status':result.status.value,'examined':result.examined,
            'certificate':None if result.certificate is None else json.loads(result.certificate.to_json())}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--search-budget',type=int,default=100)
    p.add_argument('--output');p.add_argument('--certificate');a=p.parse_args()
    try:
        result=run_case(json.loads(Path(a.case).read_text(encoding='utf-8')),a.search_budget)
    except (ValueError,TypeError,KeyError,OSError,IndexError,AttributeError) as e:
        p.exit(2,f'Invalid case: {e}\n')
    raw=json.dumps(result,indent=2,sort_keys=True)+'\n'
    if a.output: Path(a.output).write_text(raw,encoding='utf-8')
    else: print(raw,end='')
    if a.certificate:
        if result['certificate'] is None: p.exit(1,'No verified repair certificate produced\n')
        Path(a.certificate).write_text(json.dumps(result['certificate'],sort_keys=True)+'\n',encoding='utf-8')
    return 0


if __name__=='__main__': raise SystemExit(main())

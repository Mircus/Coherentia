"""Synthetic PV approval example. Costs and evidence are illustrative, not advice."""
from .model import Decision, Model, Context
from .experiment import support


def fixture():
    ds=(
        Decision('technical',(),(('technical','approved'),),10,support(('yield_v1',{'yield_v1'}))),
        Decision('technical_recheck',(),(('technical','approved'),),12,support(('yield_v2',{'yield_v2'}))),
        Decision('finance',(),(('financial','approved'),),5,support(('finance_v1',{'finance_v1'}))),
        Decision('finance_recheck',(),(('financial','approved'),),6,support(('finance_v2',{'finance_v2'}))),
        Decision('approve',(('technical','approved'),('financial','approved')),(('project','approved'),),0,support(('board',{'board'}))),
    )
    ev={'yield_v1','yield_v2','finance_v1','finance_v2','board'}
    model=Model((('project','proposed'),),(('project','approved'),),0,ev,ds,
                (('technical','technical_recheck'),('finance','finance_recheck')))
    old=Context('PV-v1',{'yield_v1','finance_v1','board'},25)
    new=Context('PV-v2',{'yield_v2','finance_v2','board'},25)
    return model,old,new,('technical','finance','approve'),('finance','technical','approve')


def main():
    import argparse,json
    from pathlib import Path
    from .audit import audit
    from .repair import repair
    from .lean_export import repair_source
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',default='results/pv');a=p.parse_args()
    m,old,new,left,right=fixture();before=audit(m,old,left,right);after=audit(m,new,left,right);r=repair(m,new,left,right)
    if not before.valid or after.valid or r.certificate is None: raise RuntimeError('Unexpected PV result')
    cert=r.certificate;out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
    inputs={'model':m.record(),'context':new.record(),'source':[left,right]}
    report={'original':before.record(),'after_change':after.record(),'repaired':audit(m,new,*cert.target).record(),'repair_certificate':json.loads(cert.to_json()),'verification_backend':'python-replay'}
    (out/'verification_inputs.json').write_text(json.dumps(inputs,indent=2,sort_keys=True)+'\n')
    (out/'repair_certificate.json').write_text(cert.to_json()+'\n')
    (out/'experiment.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    (out/'Certificate.lean').write_text(repair_source(m,new,cert),encoding='utf-8')
    print('PV: initial coherence',before.valid,'; after evidence revision',after.valid,'; repaired',audit(m,new,*cert.target).valid)
    print('Cost:',before.constitutional.detail[0]['cost'],'->',report['repaired']['constitutional']['detail'][0]['cost'],'kUSD (synthetic)')
    print('Python replay only; Lean source emitted, not checked.')

if __name__=='__main__': main()

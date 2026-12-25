"""Experiment 001: alternative enterprise architecture histories."""
import json
from pathlib import Path
from .support import SupportWitness, WitnessFamily
from .status import Status
from .model import Decision, Model, Context, execute
from .audit import audit
from .geometry import comparison_globe
from .repair import repair, RepairCertificate


def support(*pairs): return WitnessFamily(tuple(SupportWitness(id,tokens) for id,tokens in pairs))


def fixture():
    # Costs in thousands of USD. Initial baseline facts are stipulated trusted.
    decisions=(
        Decision('migrate',(('db','legacy'),),(('db','modern'),),50,support(('original',{'assessment'}),('independent',{'peer_assessment'}))),
        Decision('managed_migrate',(('db','legacy'),),(('db','modern'),),35,support(('managed_review',{'managed_review'}))),
        Decision('security',(('security','basic'),),(('security','strong'),),40,support(('security_review',{'security_review'}))),
        Decision('release',(('db','modern'),('security','strong')),(('release','ready'),),0,support(('release_review',{'release_review'}))),
    )
    evidence=frozenset({'assessment','peer_assessment','managed_review','security_review','release_review'})
    m=Model((('db','legacy'),('security','basic'),('release','pending')),
            (('db','modern'),('security','strong'),('release','ready')),20,evidence,decisions,(('migrate','managed_migrate'),))
    initial=Context('original',evidence-{'peer_assessment'},120)
    revoked=Context('revised',initial.accepted-{'assessment'},100)
    alternative=Context('independent',revoked.accepted|{'peer_assessment'},100)
    left=('migrate','security','release'); right=('security','migrate','release')
    return m,initial,revoked,alternative,left,right


def run(output=None):
    m,c0,c1,c2,p,q=fixture()
    baseline=audit(m,c0,p,q); changed=audit(m,c1,p,q); alternate=audit(m,c2,p,q)
    result=repair(m,c1,p,q)
    if not baseline.valid or changed.valid or alternate.valid or result.status!=Status.VALID: raise RuntimeError('Unexpected experiment result')
    cert=result.certificate; replay=RepairCertificate.from_json(cert.to_json()).verify(m,c1)
    if replay!=Status.VALID: raise RuntimeError('Repair replay failed')
    repaired=audit(m,c1,*cert.target)
    a,b=map(lambda plan:execute(m,plan),cert.target)
    record={'model':m.record(),'contexts':[c.record() for c in (c0,c1,c2)],
            'original':baseline.record(),'after_change':changed.record(),'alternative_evidence':alternate.record(),
            'repaired':repaired.record(),'examined':result.examined,'repair_certificate':json.loads(cert.to_json()),
            'replay':replay.value,'historical_globular':comparison_globe(m,execute(m,p),execute(m,q)),
            'repaired_globular':comparison_globe(m,a,b), 'verification_backend':'python-replay'}
    if output is not None:
        path=Path(output);path.mkdir(parents=True,exist_ok=True)
        (path/'experiment.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n',encoding='utf-8')
        (path/'repair_certificate.json').write_text(cert.to_json()+'\n',encoding='utf-8')
        (path/'verification_inputs.json').write_text(json.dumps({'model':m.record(),'context':c1.record(),'source':[p,q]},indent=2,sort_keys=True)+'\n',encoding='utf-8')
    return record


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',default='results')
    args=parser.parse_args();r=run(args.output)
    for name in ('original','after_change','alternative_evidence','repaired'):
        print(name+': '+', '.join(f'{k}={v["status"]}' for k,v in r[name].items()))
    print('Cost:',r['original']['constitutional']['detail'][0]['cost'],'->',r['repaired']['constitutional']['detail'][0]['cost'],'kUSD')
    print('Repair:',r['repair_certificate']['moves'],'; replay:',r['replay'])
    print('Results:',args.output)


if __name__=='__main__': main()

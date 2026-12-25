"""Generate Lean source from finite records, or invoke Lean as a separate verifier.
No theorem is claimed checked unless the subprocess exits successfully.
"""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
from .model import Model, Context
from .repair import RepairCertificate, repair
from .geometry import RewriteCertificate, operational
from .model import execute
from .status import Status


def lit(x):
    if isinstance(x,str):
        if any(not 32 <= ord(c) <= 126 for c in x):
            raise ValueError('Lean export v0.2 supports printable ASCII IDs and values only')
        return json.dumps(x)
    if type(x) is int and x>=0: return str(x)
    if isinstance(x,(list,tuple)):
        return '['+', '.join(lit(v) if not isinstance(v,tuple) else '('+', '.join(lit(k) for k in v)+')' for v in x)+']'
    raise ValueError('Unsupported Lean literal')


def pairs(x): return '['+', '.join('('+lit(k)+', '+lit(v)+')' for k,v in x)+']'
def model_expr(m):
    ds=[]
    for d in m.decisions:
        ds.append('{ id := '+lit(d.id)+', pre := '+pairs(d.requires)+', writes := '+pairs(d.writes)+', cost := '+str(d.cost)+', support := '+pairs((w.id,sorted(w.requires)) for w in d.support.witnesses)+' }')
    return '{ initial := '+pairs(m.initial)+', goal := '+pairs(m.goal)+', baseCost := '+str(m.base_cost)+', evidence := '+lit(sorted(m.evidence))+', decisions := ['+', '.join(ds)+'], replacements := '+pairs(m.replacements)+' }'


def context_expr(c): return '{ id := '+lit(c.id)+', accepted := '+lit(sorted(c.accepted))+', budget := '+str(c.budget)+' }'

def args(*xs): return ' '.join(lit(x) for x in xs)

HEADER='import Coherentia.Core\nopen Coherentia\nset_option maxRecDepth 10000\nset_option maxHeartbeats 2000000\n'


def repair_source(m,c,cert):
    if cert.verify(m,c)!=Status.VALID: raise ValueError('Python replay rejected certificate')
    w=RewriteCertificate.from_json(cert.operational_certificate)
    return HEADER+'\ndef m : Model := '+model_expr(m)+'\ndef c : Context := '+context_expr(c)+'\n'+'example : checkRepair m c '+args(*cert.source,*cert.target)+' '+pairs(cert.moves)+' '+lit(w.steps)+' = true := by decide\n'


def verify_lean(inputs,certificate,project):
    data=json.loads(Path(inputs).read_text(encoding='utf-8'))
    m=Model.from_record(data['model']);c=Context.from_record(data['context'])
    cert=RepairCertificate.from_json(Path(certificate).read_text(encoding='utf-8'))
    if cert.verify(m,c,expected_source=data['source'])!=Status.VALID: raise ValueError('Input/certificate binding or replay failed')
    root=Path(project).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/'Certificate.lean';f.write_text(repair_source(m,c,cert),encoding='utf-8')
        subprocess.run(['lake','build','Coherentia.Core'],cwd=root,check=True,timeout=180)
        subprocess.run(['lake','env','lean',str(f)],cwd=root,check=True,timeout=120)
    return 'lean-checked'


def examples_source():
    from .experiment import fixture as enterprise
    from .pv import fixture as pv
    lines=[HEADER]
    for name,fixture in [('Enterprise',enterprise),('PV',pv)]:
        m,c0,c1,*rest=fixture();p,q=rest[-2:]
        w=operational(m,execute(m,p),execute(m,q))[1]
        cert=repair(m,c1,p,q).certificate
        wr=RewriteCertificate.from_json(cert.operational_certificate)
        lines += ['namespace '+name,'def m : Model := '+model_expr(m),'def old : Context := '+context_expr(c0),'def revised : Context := '+context_expr(c1),
                  'def p : History := '+lit(p),'def q : History := '+lit(q),
                  'def w : CoherenceWitness m old p q := ⟨'+lit(w.steps)+', by decide⟩',
                  'example : checkStructural m p q '+lit(w.steps)+' = true := by decide',
                  'example : checkCoherence m revised p q '+lit(w.steps)+' = false := by decide',
                  'example : checkCoherence m old p q [] = false := by decide',
                  'example : checkCoherence m old p q [1] = false := by decide',
                  'def repairedP : History := '+lit(cert.target[0]),'def repairedQ : History := '+lit(cert.target[1]),
                  'def r : RepairWitness m revised p q repairedP repairedQ := ⟨'+pairs(cert.moves)+', '+lit(wr.steps)+', by decide⟩',
                  'example : checkRepair m revised p q repairedP repairedQ [] '+lit(wr.steps)+' = false := by decide',
                  'end '+name,'']
    return '\n'.join(lines)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('inputs',nargs='?');p.add_argument('certificate',nargs='?');p.add_argument('--project',default='formal/lean');p.add_argument('--examples',action='store_true');p.add_argument('--emit')
    a=p.parse_args()
    try:
        if a.examples:
            content=examples_source()
            if a.emit: Path(a.emit).write_text(content,encoding='utf-8')
            else: print(content)
        elif a.inputs and a.certificate:
            if a.emit:
                data=json.loads(Path(a.inputs).read_text(encoding='utf-8'));m=Model.from_record(data['model']);c=Context.from_record(data['context']);cert=RepairCertificate.from_json(Path(a.certificate).read_text(encoding='utf-8'))
                if cert.verify(m,c,expected_source=data['source'])!=Status.VALID: raise ValueError('Input binding failed')
                Path(a.emit).write_text(repair_source(m,c,cert),encoding='utf-8')
                print('Lean source emitted; NOT checked')
            else: print(verify_lean(a.inputs,a.certificate,a.project))
        else: p.error('provide inputs and certificate, or --examples')
    except (ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError) as e:
        p.exit(1,'NOT VERIFIED: '+str(e)+'\n')

if __name__=='__main__': main()

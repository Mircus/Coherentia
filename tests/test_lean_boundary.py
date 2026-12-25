import json
from pathlib import Path
from dataclasses import replace
import pytest
from coherentia import audit, execute, repair
from coherentia.geometry import operational, RewriteCertificate
from coherentia.status import Status
from coherentia.pv import fixture
from coherentia.lean_export import examples_source, repair_source, lit, verify_lean
from coherentia.experiment import run, support
from coherentia.model import Decision, Model


def test_pv_context_and_repair():
    m,old,new,p,q=fixture()
    a,b=audit(m,old,p,q),audit(m,new,p,q)
    assert a.valid and not b.valid and a.operational==b.operational
    for path in b.epistemic.detail:
        assert not next(d for d in path if d['decision']=='approve')['justified']
    r=repair(m,new,p,q)
    assert r.status==Status.VALID and len(r.certificate.moves)==2
    assert all(execute(m,plan).total_cost==18 for plan in r.certificate.target)
    assert r.certificate.verify(m,new,expected_source=(p,q))==Status.VALID
    assert r.certificate.verify(m,old)==Status.STALE


def test_multi_swap_proof_relevant():
    ds=tuple(Decision(i,(),((i,'yes'),),1,support(('axiom',set()))) for i in ('a','b','c'))
    m=Model((),(),0,set(),ds)
    a,b=execute(m,('a','b','c')),execute(m,('c','b','a'))
    s,w=operational(m,a,b)
    assert s==Status.VALID and len(w.steps)==3 and w.verify(m)==Status.VALID
    assert replace(w,steps=w.steps[:-1]).verify(m)==Status.INVALID
    assert operational(m,a,b,budget=0)[0]==Status.UNKNOWN
    assert replace(w,steps=(-1,)).verify(m)==Status.INVALID


def test_formal_examples_are_reproducible():
    path=Path(__file__).resolve().parents[1]/'formal/lean/Coherentia/Examples.lean'
    s=examples_source()
    assert path.read_text()==s
    assert 'namespace Enterprise' in s and 'namespace PV' in s and 'by decide' in s
    assert 'sorry' not in s


def test_export_is_not_verification():
    m,_,new,p,q=fixture();c=repair(m,new,p,q).certificate
    s=repair_source(m,new,c)
    assert 'checkRepair m c' in s and 'by decide' in s
    with pytest.raises(ValueError):repair_source(m,new,replace(c,moves=()))
    with pytest.raises(ValueError):lit('bad\nidentifier')
    assert lit('a"b\\c')=='"a\\"b\\\\c"'


def test_external_verifier_fails_closed(tmp_path,monkeypatch):
    run(tmp_path)
    def missing(*a,**kw): raise FileNotFoundError('lake missing')
    monkeypatch.setattr('coherentia.lean_export.subprocess.run',missing)
    with pytest.raises(FileNotFoundError):verify_lean(tmp_path/'verification_inputs.json',tmp_path/'repair_certificate.json',tmp_path)


def test_wrong_source_rejected_before_lean(tmp_path,monkeypatch):
    run(tmp_path)
    path=tmp_path/'verification_inputs.json';data=json.loads(path.read_text());data['source'].reverse();path.write_text(json.dumps(data))
    def should_not_run(*a,**kw):pytest.fail('Lean called with mismatched inputs')
    monkeypatch.setattr('coherentia.lean_export.subprocess.run',should_not_run)
    with pytest.raises(ValueError):verify_lean(path,tmp_path/'repair_certificate.json',tmp_path)

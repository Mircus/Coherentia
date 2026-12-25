import json
from dataclasses import replace
import pytest
from coherentia import Context, Decision, Model, audit, execute, repair, RepairCertificate
from coherentia.experiment import fixture, support, run
from coherentia.geometry import comparison_globe, operational
from coherentia.verify import verify_files
from coherentia.status import Status


def test_initial_four_axes():
    m,c0,_,_,p,q=fixture();r=audit(m,c0,p,q)
    assert r.valid
    assert r.constitutional.detail[0]['cost']==110
    assert execute(m,p).final==execute(m,q).final


def test_revocation_preserves_structure_and_operational_witness():
    m,c0,c1,_,p,q=fixture();old=audit(m,c0,p,q);new=audit(m,c1,p,q)
    assert new.structural==old.structural and new.operational==old.operational
    assert new.epistemic.status=='invalid' and new.constitutional.status=='invalid'
    assert audit(m,c0,p,q)==old


def test_epistemic_invalidation_propagates_to_release():
    m,_,c1,_,p,q=fixture();r=audit(m,c1,p,q)
    for path in r.epistemic.detail:
        ds={x['decision']:x for x in path}
        assert not ds['migrate']['justified'] and not ds['release']['justified']
        assert ds['release']['blocked_by']==['migrate']
        assert ds['security']['justified']


def test_independent_evidence_restores_only_epistemic_axis():
    m,_,_,c2,p,q=fixture();r=audit(m,c2,p,q)
    assert r.epistemic.status=='valid' and r.constitutional.status=='invalid'


def test_local_budget_does_not_imply_global_budget():
    m,_,c1,_,p,q=fixture()
    assert all(m.base_cost+m.by_id[x].cost<=c1.budget for x in p)
    assert audit(m,c1,p,q).constitutional.status=='invalid'


def test_bounded_repair_and_replay():
    m,_,c1,_,p,q=fixture();r=repair(m,c1,p,q)
    assert r.status==Status.VALID and r.examined==2
    c=r.certificate;assert c.moves==(('migrate','managed_migrate'),)
    assert c.verify(m,c1,expected_source=(p,q))==Status.VALID
    assert RepairCertificate.from_json(c.to_json())==c
    a,b=map(lambda p:execute(m,p),c.target)
    assert a.total_cost==b.total_cost==95 and a.final==execute(m,p).final
    assert audit(m,c1,*c.target).valid


def test_tampering_and_staleness():
    m,c0,c1,_,p,q=fixture();c=repair(m,c1,p,q).certificate
    assert c.verify(m,c0)==Status.STALE
    assert c.verify(replace(m,base_cost=21),c1)==Status.STALE
    assert replace(c,moves=(('security','managed_migrate'),)).verify(m,c1)==Status.INVALID
    assert replace(c,target=c.source).verify(m,c1)==Status.INVALID
    assert c.verify(m,c1,expected_source=c.target)==Status.INVALID
    d=json.loads(c.operational_certificate);d['steps']=[]
    assert replace(c,operational_certificate=json.dumps(d)).verify(m,c1)==Status.INVALID


def test_exhaustion_does_not_claim_impossibility():
    m,_,c1,_,p,q=fixture()
    for n in (0,1): assert repair(m,c1,p,q,budget=n).status==Status.UNKNOWN
    assert repair(replace(m,replacements=()),c1,p,q).status==Status.UNKNOWN
    assert repair(m,replace(c1,budget=1),p,q).status==Status.UNKNOWN


def test_precondition_failure_unknown_other_axes():
    m,c0,_,_,p,q=fixture();r=audit(m,c0,('release','migrate','security'),q)
    assert r.structural.status=='invalid'
    assert [r.operational.status,r.epistemic.status,r.constitutional.status]==['unknown']*3
    assert repair(m,c0,('release',),q).status==Status.INVALID
    with pytest.raises(ValueError):execute(m,('migrate','migrate'))


def test_unsupported_reorder_not_certified():
    d=(Decision('a',(),(('x','1'),),0,support(('a',set()))),Decision('b',(),(('x','1'),),0,support(('b',set()))))
    m=Model((('x','0'),),(('x','1'),),0,set(),d)
    assert operational(m,execute(m,('a','b')),execute(m,('b','a')))[0]==Status.UNKNOWN
    with pytest.raises(ValueError):comparison_globe(m,execute(m,('a','b')),execute(m,('b','a')))


def test_observational_difference_is_invalid():
    m,c0,_,_,p,q=fixture()
    a=execute(m,p);b=execute(m,('managed_migrate','security','release'))
    assert a.final==b.final and operational(m,a,b)[0]==Status.INVALID # cost part of operational comparison


def test_neutral_globular_export():
    m,c0,_,_,p,q=fixture();h=comparison_globe(m,execute(m,p),execute(m,q))
    assert h['dimension']==2 and h['witness']['steps']==[0]
    assert h['source']==list(p) and h['target']==list(q)


def test_export_and_independent_verifier(tmp_path):
    r=run(tmp_path);assert verify_files(tmp_path/'verification_inputs.json',tmp_path/'repair_certificate.json')==Status.VALID
    data=json.loads((tmp_path/'verification_inputs.json').read_text());data['context']['budget']=94
    (tmp_path/'verification_inputs.json').write_text(json.dumps(data))
    assert verify_files(tmp_path/'verification_inputs.json',tmp_path/'repair_certificate.json')==Status.STALE


def test_invalid_model_and_context():
    m,c0,_,_,p,q=fixture()
    with pytest.raises(ValueError):audit(m,Context('bad',{'unknown'},100),p,q)
    with pytest.raises(ValueError):replace(m,replacements=(('migrate','unknown'),))
    with pytest.raises(ValueError):Decision('bad',(),(),-1,support())
    with pytest.raises(ValueError):Decision('bad',('ab',),(),1,support())


def test_model_and_context_roundtrip():
    m,c0,_,_,p,q=fixture()
    assert Model.from_record(json.loads(json.dumps(m.record())))==m
    assert Context.from_record(json.loads(json.dumps(c0.record())))==c0


def test_external_json_case_and_search_budget():
    from coherentia.case import run_case
    m,_,c1,_,p,q=fixture()
    data=json.loads(json.dumps({'model':m.record(),'context':c1.record(),'source':[p,q]}))
    r=run_case(data); assert r['audit']['epistemic']['status']=='invalid' and r['repair_status']=='valid'
    assert RepairCertificate.from_json(json.dumps(r['certificate'])).verify(m,c1,expected_source=(p,q))==Status.VALID
    assert run_case(data,0)['repair_status']=='unknown'
    with pytest.raises(ValueError):run_case({**data,'source':['bad',[]]})


def test_fabricated_trace_refused_by_geometry():
    m,c0,_,_,p,q=fixture();a=execute(m,p);b=execute(m,q)
    forged=replace(a,total_cost=0)
    assert operational(m,forged,b)[0]==Status.INVALID

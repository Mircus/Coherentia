"""Four independent coherence obligations for the bounded decision model."""
from dataclasses import dataclass, asdict
from .status import Status
from .model import execute
from .geometry import operational


@dataclass(frozen=True)
class Obligation:
    status: str
    detail: object


@dataclass(frozen=True)
class Report:
    structural: Obligation
    operational: Obligation
    epistemic: Obligation
    constitutional: Obligation
    @property
    def valid(self):
        return all(getattr(self,k).status=='valid' for k in ('structural','operational','epistemic','constitutional'))
    def record(self): return asdict(self)


def justification(model,ctx,trace):
    """A step needs one accepted local witness and all actual prerequisite writers."""
    ok={}; results=[]
    for id,deps in zip(trace.plan,trace.dependencies):
        f=model.by_id[id].support
        active=f.available(ctx.accepted); blocked=[d for d in deps if not ok[d]]
        ok[id]=bool(active) and not blocked
        results.append({'decision':id,'justified':ok[id], 'available':[w.id for w in active],
                        'missing':{id:sorted(tokens) for id,tokens in f.missing(ctx.accepted)},
                        'blocked_by':blocked})
    return results


def constitutional(model,ctx,trace):
    final=dict(trace.final)
    missing=[(k,v) for k,v in model.goal if final.get(k)!=v]
    return {'cost':trace.total_cost,'budget':ctx.budget,'overrun':max(0,trace.total_cost-ctx.budget),
            'missing_goal':missing,'admissible':trace.total_cost<=ctx.budget and not missing}


def audit(model,ctx,left,right):
    model.check_context(ctx)
    try:
        a,b=execute(model,left),execute(model,right)
    except (ValueError,TypeError) as e:
        u=Obligation('unknown','Structural precondition failed')
        return Report(Obligation('invalid',str(e)),u,u,u)
    status,cert=operational(model,a,b)
    epistemic=[justification(model,ctx,t) for t in (a,b)]
    policies=[constitutional(model,ctx,t) for t in (a,b)]
    return Report(Obligation('valid',{'left':list(a.plan),'right':list(b.plan),'final_left':dict(a.final),'final_right':dict(b.final)}),
                  Obligation(status.value,{'semantics':'exact final state and cost, explicit independent-swap replay',
                                            'certificate':None if cert is None else cert.to_json()}),
                  Obligation('valid' if all(d['justified'] for p in epistemic for d in p) else 'invalid',epistemic),
                  Obligation('valid' if all(p['admissible'] for p in policies) else 'invalid',policies))

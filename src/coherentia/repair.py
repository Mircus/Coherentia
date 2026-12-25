"""Bounded authorized substitution, with replay bound to model and context."""
from dataclasses import dataclass
from collections import deque
import json
from .geometry import RewriteCertificate
from .status import Status
from .audit import audit
from .model import execute


def substitute(pair,old,new,model):
    if (old,new) not in model.replacements: raise ValueError('Unauthorized substitution')
    if any(old not in p or new in p for p in pair): raise ValueError('Substitution must apply to both histories without duplicates')
    return tuple(tuple(new if x==old else x for x in p) for p in pair)


@dataclass(frozen=True)
class RepairCertificate:
    model_digest: str
    context_digest: str
    source: tuple
    target: tuple
    moves: tuple
    operational_certificate: str
    def to_json(self):
        return json.dumps({'version':2,**vars(self)},sort_keys=True,separators=(',',':'))
    @classmethod
    def from_json(cls,raw):
        d=json.loads(raw)
        if set(d)!={'version','model_digest','context_digest','source','target','moves','operational_certificate'} or d['version']!=2:
            raise ValueError('Unknown repair certificate schema')
        for k in ('source','target','moves'):
            if not isinstance(d[k],list) or any(not isinstance(row,list) or any(not isinstance(x,str) for x in row) for row in d[k]):
                raise ValueError('Malformed certificate')
            d[k]=tuple(tuple(row) for row in d[k])
        del d['version']
        if len(d['source'])!=2 or len(d['target'])!=2 or any(len(m)!=2 for m in d['moves']): raise ValueError('Malformed certificate boundaries')
        if any(not isinstance(d[k],str) for k in ('model_digest','context_digest','operational_certificate')): raise ValueError('Malformed certificate string')
        return cls(**d)
    def verify(self,model,context,expected_source=None):
        if model.digest()!=self.model_digest or context.digest()!=self.context_digest: return Status.STALE
        try:
            if len(self.source)!=2 or len(self.target)!=2: return Status.INVALID
            if expected_source is not None and tuple(tuple(p) for p in expected_source)!=self.source: return Status.INVALID
            model.check_context(context)
            initial=tuple(execute(model,p).final for p in self.source)
            pair=self.source
            for old,new in self.moves: pair=substitute(pair,old,new,model)
            if pair!=self.target: return Status.INVALID
            a,b=(execute(model,p) for p in pair)
            if (a.final,b.final)!=initial: return Status.INVALID
            if not audit(model,context,*pair).valid: return Status.INVALID
            cert=RewriteCertificate.from_json(self.operational_certificate)
            if cert.source!=a.plan or cert.target!=b.plan or cert.verify(model)!=Status.VALID: return Status.INVALID
            return Status.VALID
        except (KeyError,ValueError,TypeError,AttributeError,IndexError): return Status.INVALID


@dataclass(frozen=True)
class SearchResult:
    status: Status
    examined: int
    certificate: object = None


def repair(model,context,left,right,budget=100):
    """BFS over authorized paired substitutions; first verified repair in move count.

    No evidence/budget edits, no new operations, no global optimality claim.
    Failure/exhaustion means UNKNOWN, not proof of impossibility.
    """
    if type(budget) is not int or budget<0: raise ValueError('Invalid search budget')
    model.check_context(context)
    if isinstance(left,str) or isinstance(right,str): return SearchResult(Status.INVALID,0)
    source=(tuple(left),tuple(right))
    try: initial=tuple(execute(model,p).final for p in source)
    except (ValueError,TypeError): return SearchResult(Status.INVALID,0)
    q=deque([(source,())]); seen={source}; examined=0
    while q and examined<budget:
        pair,moves=q.popleft(); examined+=1
        report=audit(model,context,*pair)
        if report.valid and tuple(execute(model,p).final for p in pair)==initial:
            cert=RepairCertificate(model.digest(),context.digest(),source,pair,moves,report.operational.detail['certificate'])
            if cert.verify(model,context)==Status.VALID: return SearchResult(Status.VALID,examined,cert)
        for old,new in model.replacements:
            try: candidate=substitute(pair,old,new,model)
            except ValueError: continue
            if candidate not in seen:
                seen.add(candidate);q.append((candidate,moves+((old,new),)))
    return SearchResult(Status.UNKNOWN,examined)

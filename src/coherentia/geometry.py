"""Proof-relevant finite path witnesses. No HyperCat dependency.
Python is the proposal/replay layer; Lean independently checks finite certificates.
"""
from collections import deque
from dataclasses import dataclass
import json
from .model import execute
from .status import Status


def independent(model, x, y):
    a,b=model.by_id[x],model.by_id[y]
    wa,wb=set(dict(a.writes)),set(dict(b.writes))
    return not (wa & (wb | set(dict(b.requires))) or wb & set(dict(a.requires)))


def swap(model, plan, i):
    if type(i) is not int or not 0<=i<len(plan)-1: raise ValueError('Invalid swap index')
    if not independent(model,plan[i],plan[i+1]): raise ValueError('Dependent decisions')
    new=plan[:i]+(plan[i+1],plan[i])+plan[i+2:]
    a,b=execute(model,plan),execute(model,new)
    if a.final!=b.final or a.total_cost!=b.total_cost: raise ValueError('Observation changed')
    return new


@dataclass(frozen=True)
class RewriteCertificate:
    source: tuple
    target: tuple
    steps: tuple
    def to_json(self):
        return json.dumps({'version':2,'source':self.source,'target':self.target,'steps':self.steps},sort_keys=True,separators=(',',':'))
    @classmethod
    def from_json(cls,raw):
        d=json.loads(raw)
        if set(d)!={'version','source','target','steps'} or d['version']!=2: raise ValueError('Unknown rewrite schema')
        if any(not isinstance(d[k],list) for k in ('source','target','steps')): raise ValueError('Malformed witness')
        if any(not isinstance(x,str) for k in ('source','target') for x in d[k]) or any(type(i) is not int for i in d['steps']): raise ValueError('Malformed witness')
        return cls(tuple(d['source']),tuple(d['target']),tuple(d['steps']))
    def verify(self,model):
        try:
            p=self.source;execute(model,p)
            for i in self.steps: p=swap(model,p,i)
            return Status.VALID if p==self.target else Status.INVALID
        except (ValueError,KeyError,TypeError): return Status.INVALID


def operational(model,a,b,budget=256):
    if type(budget) is not int or budget<0: raise ValueError('Invalid swap budget')
    try:
        if any(execute(model,t.plan)!=t for t in (a,b)) or a.final!=b.final or a.total_cost!=b.total_cost:
            return Status.INVALID,None
    except (ValueError,TypeError,KeyError,AttributeError,IndexError):
        return Status.INVALID,None
    q=deque([(a.plan,())]);seen={a.plan};count=0
    while q and count<budget:
        p,moves=q.popleft();count+=1
        if p==b.plan:return Status.VALID,RewriteCertificate(a.plan,b.plan,moves)
        for i in range(len(p)-1):
            try: new=swap(model,p,i)
            except ValueError: continue
            if new not in seen: seen.add(new);q.append((new,moves+(i,)))
    return Status.UNKNOWN,None


def comparison_globe(model,a,b):
    """Neutral 0/1/2-cell interchange record, not a HyperCat object."""
    status,w=operational(model,a,b)
    if status!=Status.VALID: raise ValueError('No certified comparison')
    return {'dimension':2,'source':list(a.plan),'target':list(b.plan),
            'initial':dict(a.states[0]),'final':dict(a.final),'witness':json.loads(w.to_json())}

"""Immutable finite decision model. Costs are integer kUSD in the example."""
from dataclasses import dataclass
import hashlib
import json
from .support import SupportWitness, WitnessFamily


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def identifier(x):
    if not isinstance(x,str) or not x:
        raise ValueError('Expected nonempty ID')
    return x


def facts(values):
    rows=tuple(values)
    if any(isinstance(p,str) for p in rows): raise ValueError('Facts must be pairs, not strings')
    items=tuple(tuple(p) for p in rows)
    if any(len(p)!=2 for p in items): raise ValueError('Facts must be key/value pairs')
    for k,v in items: identifier(k); identifier(v)
    if len({k for k,v in items})!=len(items): raise ValueError('Duplicate fact key')
    return tuple(sorted(items))


def cost(x):
    if type(x) is not int or x<0: raise ValueError('Cost must be a nonnegative integer')
    return x


@dataclass(frozen=True)
class Decision:
    id: str
    requires: tuple
    writes: tuple
    cost: int
    support: WitnessFamily
    def __post_init__(self):
        identifier(self.id); cost(self.cost)
        object.__setattr__(self,'requires',facts(self.requires))
        object.__setattr__(self,'writes',facts(self.writes))
        if not isinstance(self.support,WitnessFamily): raise TypeError('Expected WitnessFamily')
    def record(self):
        return {'id':self.id,'requires':self.requires,'writes':self.writes,'cost':self.cost,
                'support':[(w.id,sorted(w.requires)) for w in self.support.witnesses]}


@dataclass(frozen=True)
class Context:
    id: str
    accepted: frozenset
    budget: int
    def __post_init__(self):
        identifier(self.id); cost(self.budget)
        if isinstance(self.accepted,str): raise TypeError('Expected token collection')
        object.__setattr__(self,'accepted',frozenset(identifier(x) for x in self.accepted))
    def record(self): return {'id':self.id,'accepted':sorted(self.accepted),'budget':self.budget}
    def digest(self): return digest(self.record())
    @classmethod
    def from_record(cls,record): return cls(record['id'],record['accepted'],record['budget'])


@dataclass(frozen=True)
class Model:
    initial: tuple
    goal: tuple
    base_cost: int
    evidence: frozenset
    decisions: tuple
    replacements: tuple = ()
    def __post_init__(self):
        object.__setattr__(self,'initial',facts(self.initial)); object.__setattr__(self,'goal',facts(self.goal)); cost(self.base_cost)
        if isinstance(self.evidence,str): raise TypeError('Expected evidence IDs')
        object.__setattr__(self,'evidence',frozenset(identifier(x) for x in self.evidence))
        ds=tuple(self.decisions)
        if any(not isinstance(d,Decision) for d in ds): raise TypeError('Expected Decision objects')
        if len({d.id for d in ds})!=len(ds): raise ValueError('Duplicate decision')
        object.__setattr__(self,'decisions',tuple(sorted(ds,key=lambda d:d.id)))
        if any(not w.requires<=self.evidence for d in ds for w in d.support.witnesses): raise ValueError('Unknown evidence')
        rs=tuple(tuple(r) for r in self.replacements)
        if any(len(r)!=2 or r[0]==r[1] or any(x not in self.by_id for x in r) for r in rs): raise ValueError('Invalid replacement')
        object.__setattr__(self,'replacements',tuple(sorted(set(rs))))
    @property
    def by_id(self): return {d.id:d for d in self.decisions}
    def check_context(self,ctx):
        if not ctx.accepted<=self.evidence: raise ValueError('Unknown accepted evidence')
    def record(self):
        return {'initial':self.initial,'goal':self.goal,'base_cost':self.base_cost,'evidence':sorted(self.evidence),
                'decisions':[d.record() for d in self.decisions],'replacements':self.replacements}
    def digest(self): return digest(self.record())
    @classmethod
    def from_record(cls,r):
        decisions=tuple(Decision(d['id'],d['requires'],d['writes'],d['cost'],
                                 WitnessFamily(tuple(SupportWitness(id,tokens) for id,tokens in d['support'])))
                        for d in r['decisions'])
        return cls(r['initial'],r['goal'],r['base_cost'],r['evidence'],decisions,r['replacements'])


@dataclass(frozen=True)
class Trace:
    plan: tuple
    states: tuple
    dependencies: tuple
    total_cost: int
    @property
    def final(self): return self.states[-1]


def execute(model,plan):
    """Deterministic state transformer with last-writer provenance for prerequisites."""
    if isinstance(plan,str): raise TypeError('Expected a sequence of decision IDs')
    plan=tuple(plan)
    for id in plan: identifier(id)
    if len(set(plan))!=len(plan): raise ValueError('Repeated decision IDs unsupported in v0.1')
    s=dict(model.initial); writer={}; states=[model.initial]; deps=[]; total=model.base_cost
    for id in plan:
        if id not in model.by_id: raise ValueError(f'Unknown decision: {id}')
        d=model.by_id[id]
        missing=[(k,v) for k,v in d.requires if s.get(k)!=v]
        if missing: raise ValueError(f'{id}: unsatisfied preconditions {missing}')
        deps.append(tuple(sorted({writer[k] for k,v in d.requires if k in writer})))
        for k,v in d.writes: s[k]=v; writer[k]=id
        total+=d.cost; states.append(tuple(sorted(s.items())))
    return Trace(plan,tuple(states),tuple(deps),total)

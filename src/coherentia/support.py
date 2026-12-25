"""Finite positive-support witness families, independent of any domain.

A witness is available iff its required tokens are all in the context. This
models only monotone positive support, not arbitrary logic or epistemology.
Restriction along a subset is inclusion in the opposite direction; old
witnesses can become unavailable, but their historical identities persist.
"""
from dataclasses import dataclass


def _ids(values):
    if isinstance(values, str):
        raise TypeError('Expected a collection of token IDs, not a string')
    result = frozenset(values)
    if any(not isinstance(x, str) or not x for x in result):
        raise ValueError('Expected nonempty string IDs')
    return result


@dataclass(frozen=True)
class SupportWitness:
    id: str
    requires: frozenset

    def __post_init__(self):
        if not isinstance(self.id, str) or not self.id:
            raise ValueError('Invalid witness ID')
        object.__setattr__(self, 'requires', _ids(self.requires))

    def available(self, context):
        return self.requires <= _ids(context)


@dataclass(frozen=True)
class WitnessDelta:
    retained: tuple
    lost: tuple
    gained: tuple


@dataclass(frozen=True)
class WitnessFamily:
    witnesses: tuple

    def __post_init__(self):
        w = tuple(self.witnesses)
        if any(not isinstance(x, SupportWitness) for x in w):
            raise TypeError('Expected SupportWitness objects')
        if len({x.id for x in w}) != len(w):
            raise ValueError('Duplicate witness ID')
        object.__setattr__(self, 'witnesses', tuple(sorted(w, key=lambda x: x.id)))

    def available(self, context):
        tokens = _ids(context)
        return tuple(w for w in self.witnesses if w.requires <= tokens)

    def restrict(self, context):
        """Return a subfamily, without changing witness IDs or requirements."""
        return WitnessFamily(self.available(context))

    def missing(self, context):
        tokens = _ids(context)
        return tuple((w.id, w.requires - tokens) for w in self.witnesses)

    def delta(self, before, after):
        a = {w.id for w in self.available(before)}
        b = {w.id for w in self.available(after)}
        return WitnessDelta(tuple(sorted(a & b)), tuple(sorted(a - b)), tuple(sorted(b - a)))

"""Coherentia: finite decision coherence research prototype, independent of HyperCat."""
from .model import Decision, Context, Model, Trace, execute
from .audit import audit, Report, Obligation
from .repair import repair, RepairCertificate, SearchResult

__version__='0.2.0'

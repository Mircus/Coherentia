<p align="center">
  <img src="assets/Coherentia.png" width="600" alt="Coherentia — a Renaissance-style mathematical printer’s device">
</p>

<h1 align="center">Coherentia</h1>
<p align="center"><strong>Higher coherence for decisions under changing evidence</strong><br>
Research preview · v0.2 · Python 3.10+ · Lean 4.19.0</p>

<p align="center">
  <a href="research/Coherentia_Paper.pdf">Read the short paper</a> ·
  <a href="notebooks/Coherentia_002.ipynb">Explore the notebook</a> ·
  <a href="formal/lean/Coherentia/Transport.lean">Inspect the proofs</a>
</p>

## The square still commutes. Would you sign the release?

One team migrates a database and then runs a security review. A second team reverses the order. In this model the steps are independent. Both routes reach the same state at the same cost.

Then the assessment supporting the migration is withdrawn. The budget falls from $120,000 to $100,000.

**The order of the steps is still interchangeable. Neither route is admissible.** The old migration has lost its supporting evidence, and each route costs $110,000.

Coherentia finds a permitted substitution in this example. A managed migration brings the cost down to $95,000 and has accepted evidence. The checker replays both revised histories, checks that they preserve the original outcomes and verifies that the two steps can still trade places.

[Inspect the decision model](examples/enterprise/verification_inputs.json) · [See the repair certificate](examples/enterprise/repair_certificate.json) · [Read the full experiment](examples/enterprise/experiment.json)

## What makes this higher coherence?

A state tells us where we are. A history records how we got there. A **witness** explains how one history can be transformed into another. Coherentia keeps all three, so the comparison itself can be inspected, challenged and checked again.

In v0.2 a witness is a sequence of swaps of independent adjacent decisions. A repair has a direction. It replaces decisions in both histories and supplies a witness for the revised pair. This finite calculus is the part of the broader research programme implemented here.

### When can we reuse a proof?

The Lean development proves two results for a fixed model and goals. If the new context is valid, keeps all previously accepted evidence and allows at least the old budget, then

- [`transport`](formal/lean/Coherentia/Transport.lean) preserves a successful coherence check with the same swap witness.
- [`repair_transport`](formal/lean/Coherentia/Transport.lean) preserves a successful repair check with the same substitutions and swaps.

Withdrawing evidence breaks a shared assumption of both theorems. Recheck the affected histories. A serialized certificate is bound to its original inputs even when the mathematical witness carries over.

## Replay a certificate

From a terminal with Python 3.10 or later, run the following in a virtual environment.

```sh
git clone https://github.com/Mircus/Coherentia.git
cd Coherentia
python -m pip install -e .
python -m coherentia.verify examples/enterprise/verification_inputs.json examples/enterprise/repair_certificate.json
```

Expected output is `valid`. Python replayed the supplied repair against the supplied model and context. To check the concrete obligations in Lean, install [elan](https://lean-lang.org/install/) and run this from the same directory.

```sh
python -m coherentia.lean_export examples/enterprise/verification_inputs.json examples/enterprise/repair_certificate.json
```

Look for `lean-checked`. The exporter generates Lean source and invokes the pinned toolchain. Lean checks the encoded data. The JSON translation, authenticity of evidence and real-world authority to act remain outside the proof. Bounded search can return `UNKNOWN` when it finds no witness.

[Reproduce both experiments and run the tests](VALIDATION.md) · [Try the photovoltaic approval case](examples/pv/) · [Read the model](docs/MODEL.md)

## Research papers

| Paper | Starting question |
| --- | --- |
| [The Geometry of Coherence](research/Coherentia_Paper.pdf) | Under which changes of context does a witness survive? |
| [The Geometry of Decisions](research/geometry_of_decisions_v02.pdf) | How can we compare directed histories while retaining their evidence? |
| [The Whole That Does Not Yet Exist](research/governance/Governance_v3.pdf) | How do local decisions shape the whole, and how does the whole constrain its parts? |

## Coherentia in a project

Coherentia runs independently. In the proposed **HYRI** platform for project-oriented human–agentic collaboration, Coherentia would check whether a revised plan remains coherent. **Samanvaya** would check who may authorize it. **HyperCat** could supply structured histories. The examples run without these proposed integrations.

[Python implementation](src/coherentia/) · [Lean core](formal/lean/Coherentia/Core.lean) · [Design decisions](docs/ADR-002.md) · [Continuous integration](https://github.com/Mircus/Coherentia/actions)

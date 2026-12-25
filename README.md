# Coherentia v0.2 — independent contextual coherence laboratory

**Research preview · 25 December 2026.** The finite checker, both examples and two transport theorems built locally with Lean 4.19.0. See [validation and limits](VALIDATION.md).

## Read the research

- [The Geometry of Coherence](research/Coherentia_Paper.pdf) — a three-page introduction to the two [transport proofs](formal/lean/Coherentia/Transport.lean).
- [The Geometry of Decisions](research/geometry_of_decisions_v02.pdf) — the broader research programme on directed histories and contextual certification.
- [The Whole That Does Not Yet Exist](research/governance/Governance_v3.pdf) — bidirectional governance and [finite experiments](research/governance/anc/verify_governance.py).

## What is checked?

Coherentia asks not only whether two computational histories can be transformed into one another, but whether a particular transformation is justified and admissible under a declared context of evidence and policy. A common endpoint does not suffice. Histories and their witnesses remain data, not merely a proof-irrelevant proposition.

## Where Samanvaya fits

[Samanvaya](https://github.com/Mircus/Samanvaya) evaluates mandates, obligations and proposed actions. Coherentia checks whether two histories or a repair satisfy explicit comparison rules in a stated context. Both can check a budget. Neither a successful comparison nor a repair proposal confers permission to execute.

For example, a repair can meet the budget and preserve the final facts, while the person proposing it lacks authority to sign. Conversely, two approved edits can conflict when combined. Bidirectional governance is studied here. A future adapter could exchange the authorized policy revision, evidence references and proposed actions with Samanvaya, then return a witness or a diagnostic for a fresh authorization decision. No live adapter is included.

## Architecture

```text
External decision data / optional HyperCat export
                   |
         Coherentia case format (JSON)
                   |
       Python audit & bounded search  [untrusted proposal]
                   |
    explicit swap / directed repair certificate
                   |
      Lean finite checker and proof obligations
                   |
   kernel-checked result (only after successful Lean run)
```

* **HyperCat** assembles and exports hyperdata; no runtime dependency, no installation or extension required.
* **Hyperden** may store histories, evidence and certificates; it is not required.
* **Coherentia** defines the decision semantics, contextual admissibility, obstructions and repair. Lean is the intended formal verification authority. Python is a convenience layer for search, audit diagnostics, and serialization, not a substitute for formal verification.
* **ComputationalPathsLean** is the preferred reuse candidate; the optional probe in `formal/upstream_probe/` is not yet a verified integration. See the compatibility gate and ADR. The finite core is deliberately small and standalone.

## Quick start (Python 3.10+)

```sh
python -m pip install -e '.[dev]'
python -m pytest -q
python -m coherentia.experiment --output results/enterprise
python -m coherentia.pv --output results/pv
python -m coherentia.verify results/enterprise/verification_inputs.json results/enterprise/repair_certificate.json
python -m coherentia.verify results/pv/verification_inputs.json results/pv/repair_certificate.json
```

`valid` from the Python verifier means replay passed under the finite Python model, not Lean verification. Unknown or exhausted search is not a proof of incoherence. The external JSON runner remains available:

```sh
python -m coherentia.case examples/pv/verification_inputs.json --search-budget 100 --output case_result.json --certificate case_certificate.json
```

## Lean verification

Install elan from the official Lean documentation (https://lean-lang.org/install/). The small local Lean project pins Lean **4.19.0**, with no Mathlib or HyperCat dependency. A separate upstream probe follows its own toolchain.

From this repository root:

```sh
cd formal/lean
lake build
cd ../..
python -m coherentia.lean_export results/enterprise/verification_inputs.json results/enterprise/repair_certificate.json
python -m coherentia.lean_export results/pv/verification_inputs.json results/pv/repair_certificate.json
```

The exporter binds the input model, context and expected source to the JSON certificate, replays it, writes a Lean source file with concrete model/context/history data, and invokes `lake build Coherentia.Core` and `lake env lean`. It prints `lean-checked` only if both subprocesses succeed. Missing Lean, a timeout, rejection or failed compilation exits nonzero. `--emit output.lean` emits source only and is **not** a verification result. IDs and values in this exporter must be printable ASCII; unsupported characters fail closed. The CI workflow includes Python checks and a separate Lean build and replay job; CI has not yet been run.

`formal/lean/Coherentia/Core.lean` defines the finite model, explicit swap calculus, context checker and directed repair checker. `Examples.lean` contains positive and negative closed `by decide` obligations, including explicit witness structures. Rebuild the fixture file with:

```sh
python -m coherentia.lean_export --examples --emit formal/lean/Coherentia/Examples.lean
```

The source has no intentional `sorry` or new axiom declarations. Successful checking would verify the specified concrete Boolean predicates, not arbitrary HoTT, the truth of evidence or the correctness of every Python implementation. The formal checker checks the actual literal data, not the SHA-256 serialization algorithm. File hashes bind the Python certificate inputs but do not authenticate them.

## Two worked experiments

| Case | Original | Changed context | Repair |
|---|---|---|---|
| Enterprise architecture | independent migration and security steps; 110 kUSD | assessment revoked, budget reduced to 100 | authorized managed migration; 95 kUSD |
| Photovoltaic approval | technical-first and financial-first; 15 kUSD | both evidence revisions invalidate old approvals | authorized rechecks; 18 kUSD, under 25 kUSD |

All monetary figures are synthetic. The old structural witness persists while its contextual justification fails. Repair is a directed substitution of decisions, not a homotopy that pretends the old and new evidence are identical. The PV rechecks are independent only in this stipulated example. A financial approval that depends on a particular technical estimate must encode that prerequisite explicitly; it cannot commute past the dependent technical step.

See `examples/enterprise/` and `examples/pv/` for actual Python-produced reports, verification inputs, repair certificates and uncompiled Lean sources. The notebook is a convenient local demonstration, not a substitute for CI.

## Repository contents

```text
src/coherentia/        Python model, audit, bounded witness/repair search, export
formal/lean/           Lean-native checker and generated proof obligations
formal/upstream_probe/ ComputationalPathsLean API compatibility experiment
examples/              Enterprise and PV cases and replay certificates
notebooks/             Independent Python walkthrough
research/              Papers, editable sources and finite governance experiments
.github/workflows/     Python and Lean CI
```

Read `docs/ADR-002.md`, `docs/MODEL.md` and `VALIDATION.md` before treating any output as formally certified. v0.1 certificates are intentionally not accepted by v0.2. Re-run the original cases to obtain new certificates. The old operadic and simplicial exports remain in the archived v0.1 project; they have not been ported to this independent kernel. The new neutral 2-cell export is not a HyperCat object; an interoperability adapter can be added without contaminating the core.

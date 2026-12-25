# ComputationalPathsLean reuse gate

Candidate: https://github.com/Arthur742Ramos/ComputationalPathsLean (MIT; verify exact revision/license locally).

Use a reviewed, immutable release/commit; e.g. inspect the published `v0.4.1` release before choosing it. The current main README reports Lean/Mathlib 4.33.0, whereas this core pins Lean 4.19.0. Do not mix toolchains. The probe runs in the upstream checkout's own environment. `probe.py` is an unrun API smoke test, not an adapter or a proof of compatibility. A missing import/API is a failed probe; inspect the selected revision before changing it.

```sh
git clone https://github.com/Arthur742Ramos/ComputationalPathsLean.git ../ComputationalPathsLean
# Select and record a reviewed commit before probing; no floating dependency in Coherentia.
python formal/upstream_probe/probe.py ../ComputationalPathsLean
```

The current upstream README describes trace-carrying `Path` values with an ambient equality proof and explicitly warns that its rewrite quotient reduces to ambient equality. In Coherentia `p` and `q` are distinct histories; do not assert `p = q` in Lean. The target of an upstream bridge must be a proof-relevant rewrite presentation of the domain or a path in observations enriched with the original history witness. An observation equality alone loses evidence and approvals.

Next: pin compatible revision/toolchain; map a single independently guarded swap to upstream raw rewrite syntax; establish boundary preservation and soundness relative to our finite checker; test dependent and revoked-evidence cases; only then adopt upstream proof combinators. Do not use unrestricted quotienting, new axioms, or unchecked coercions to manufacture a bridge. The finite kernel remains independently useful.

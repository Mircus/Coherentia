# Finite model and status semantics

States are finite maps of nonempty string keys to nonempty values. Each uniquely identified decision has preconditions, writes, integer nonnegative cost, and alternative support witnesses (sets of evidence IDs). Histories contain distinct decision IDs. Execution tracks actual last writers of prerequisite facts for Python diagnostic purposes. Initial facts are stipulated trusted. A context consists of an ID, accepted evidence set and nonnegative budget.

Four audit obligations:

1. Structural: execute each history without missing preconditions or malformed IDs.
2. Operational: same final state and total cost; a finite replayable sequence of independent adjacent swaps. Independence forbids overlapping writes and cross read/write interference. Python searches with a default bound of 256 visited histories. No witness found is UNKNOWN, not proof of inequivalence; a different observation is INVALID.
3. Epistemic: each step has an available support witness and every actual predecessor is justified. Lean checks support for every step, equivalent to the aggregate obligation in this finite positive-support setting. Evidence acceptance is externally stipulated, not evidence truth. Explicit dependencies must be in model preconditions.
4. Constitutional: all target facts hold and total cost fits budget. This is a narrow policy fragment, not general governance.

A neutral comparison record contains dimension 2, source and target histories, initial and final facts, and the explicit rewrite certificate. There is no automatic equivalence simply because two histories end at the same state. The context can change without editing the historical record; the old certificate is stale if its bound input context changes.

Directed repair is BFS over authorized paired substitutions. It preserves each original final state but may change cost and justification; the new paths must satisfy all obligations and have a replayable swap witness. It returns the first accepted candidate in bounded BFS order, not a globally optimal repair. A bound or exhausted search yields UNKNOWN. Evidence or policies are not silently modified.

Certificate schema v2 binds model/context digests, source and target, moves and a JSON rewrite certificate. The Python verifier rejects stale, tampered, or wrong-source certificates. The Lean exporter supplies separately validated literal inputs and certificates, then invokes the Lean checker. Lean checks the semantics, not Python SHA-256 or an external signature. The audit is relative to the finite definitions; no claim about unmodeled real-world conditions, full HoTT, or arbitrary higher homotopies.

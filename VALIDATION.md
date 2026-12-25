# Local verification, 25 December 2026

Run from a clean repository root with Python 3.12, pytest and the Lean 4.19.0 toolchain installed.

~~~sh
python -m pip install -e ".[dev]"
python -m pytest -q
python -m coherentia.experiment --output results/enterprise
python -m coherentia.pv --output results/pv
python -m coherentia.verify results/enterprise/verification_inputs.json results/enterprise/repair_certificate.json
python -m coherentia.verify results/pv/verification_inputs.json results/pv/repair_certificate.json
cd formal/lean
lake build
lake env lean Check.lean
cd ../..
python -m coherentia.lean_export results/enterprise/verification_inputs.json results/enterprise/repair_certificate.json
python -m coherentia.lean_export results/pv/verification_inputs.json results/pv/repair_certificate.json
python research/governance/anc/verify_governance.py
~~~

23 Python tests passed. Both synthetic cases replayed in Python and generated Lean certificate checks passed. The default Lake target compiles Core, Examples and Transport. Check.lean reports propext and Quot.sound for each transport theorem. The earlier governance experiment is a separate Python finite enumeration, covering 90 settings and 98,304 history-setting pairs.

The proofs cover the formal predicates in the finite Lean model. They assume a fixed model, valid destination context, positive evidence requirements, inclusion of accepted evidence and a nondecreasing budget. JSON binding and source generation remain outside the proof. The code does not authenticate evidence, prove Python equivalent to Lean, implement full HoTT or integrate Samanvaya. Hosted CI results are separate from this local verification.

# Testing and tooling

- `run_tests.py --mode quick|normal|full` (quick ≤60 s, normal ≤5 min, full
  only on explicit request); protocol: `docs/testing-protocol.md`.
- `corpus_paths.CORPUS_ROOT` resolves reference corpora at `../X` or
  `../isimotor/X` for tests and stock-template lookups; corpus-backed tests
  skip with a reason when their corpus is absent.
- Validators: `validate_gtr2_tree`, `validate_hat`, `validate_ani`,
  `validate_ani_assets`, `validate_materials`, `validate_conversion`.
- Dashboard: `conversion_status.py` with `--runtime-results` acceptance report.
- Sandbox: `runtime_sandbox.py` — real directories for every mutable path,
  symlinks only for untouched stock files.

Sources: module docstrings and the documentation files listed above.

# Physics compatibility summary (source vs stock GTR2)

Generated from local corpus envelopes; values require unit/range
review before rescaling (no silent equivalence is assumed).

| Category | Source files | Target files | Shared/Source keys | Out-of-range keys | Status |
|---|---:|---:|---:|---:|---|
| dmg | 231 | 26 | 76/150 | 63 | shared key names only; direct copy requires unit/range review |
| eng | 489 | 30 | 30/111 | 28 | shared key names only; direct copy requires unit/range review |
| grb | 286 | 25 | 2/3 | 2 | shared key names only; direct copy requires unit/range review |
| hdc | 287 | 44 | 235/532 | 217 | shared key names only; direct copy requires unit/range review |
| hed | 196 | 1 | 11/11 | 10 | shared key names only; direct copy requires unit/range review |
| sp | 325 | 26 | 3/3 | 0 | shared key names; no out-of-range scalar values observed |
| tyr | 291 | 15 | 36/75 | 31 | shared key names only; direct copy requires unit/range review |

Out-of-envelope keys are reported as warnings, not as proven unit conversions; see `physics_compat_report.py --json` for per-key source/target ranges and source-only keys.

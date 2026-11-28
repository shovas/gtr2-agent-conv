# Knowledge changelog

- 2026-11-28: created `INDEX.md`, `SUMMARY.md`, `SOURCES.md` and topic docs from
  verified project findings. Condensed `AGENTS.md` from ~33 KiB to ~5.5 KiB,
  moving detailed corpus notes, licensing caveats and `../rfactortools` facts
  into `SOURCES.md`.
- 2026-11-28: refreshed SUMMARY with RaceGMT tree conversion, ANI audits, Wine/Proton limits and the 32-bit-loader to-do; topic docs stay authoritative.
- 2026-11-28: reviewed new `../tiw-agent-linux-folder/linux/` reference (external working GTR2/VR stack; native d3dx9 requirement, GE-Proton prefix builder). Documented in `SOURCES.md`, `docs/corpus-reference.md`, `docs/wine-runtime-guide.md`, `topics/runtime-wine.md` and `SUMMARY.md` with explicit "not reproduced locally" caveat; no third-party files copied.
- 2026-11-28: HAT midpoint caches shown **not** to be record-table subdivision vertices (nearest record ~0.66 m; 3-8% matching), and local quadratic surface fits do not beat endpoint averages. Consolidated in `docs/open-issues-research.md`, `docs/negative-results-index.md`, `docs/format-findings.md` and `topics/hat.md`; `generate_hat_skeleton()` now generates midpoint fields.
- 2026-11-28: bounded six-item whole-game batch (3 tracks, 3 cars) converted 6/6 with 0 failures; 4,348 meshes, 1,501 textures, 1,215 materials, 175 RaceGMT meshes, 0 physics warnings. Cluster analysis: 41/50 car unresolved mesh refs were commented-out CAS lines (converter defect, fixed) and 8 were `<n>` style tokens (now handled); remaining F3000 `DRIVER_HELMET_FPVISOR.gmt` is genuinely ambiguous in the source corpus. Track refs `stlit.tga`/`ptlit.tga` are active material/stage references absent from both corpora — genuinely missing content, not unused stages.

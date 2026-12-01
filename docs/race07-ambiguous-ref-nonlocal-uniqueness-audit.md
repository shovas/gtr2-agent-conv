# Race07 ambiguous-ref non-track-local uniqueness audit (2026-12-01)

Read-only audit for non-track-local uniqueness signals among ambiguous
genuine-or-mixed unresolved refs. Source: `docs/race07-unresolved-ref-context.json`
(regen 2026-12-01, validated 158/211). Candidates: exact/stem image matches in
GTR2Steam, Race07Complete, GTLSteam, RF1Vanilla GameData loose files.

## Source-family uniqueness (loose-walk ambiguous set)

- Ambiguous refs scanned (loose walk): **71**
- All candidates in Race07Complete only (multi-hash): **71/71**
- Refs with exactly one Race07 hash but other-corpus hashes: **0**
- Refs with differing candidate dims/fourcc/bytes tuples: **70/71**

Interpretation: no cross-corpus source-family uniqueness signal. Candidate
differences are mostly real (different dimensions/formats/sizes), but no
reporting-track-local or source-family evidence selects a unique candidate.

## Archive-only ambiguous refs (from prior audit)

5 refs (`barfence2.dds`, `image5.dds`, `sandedge1.dds`, `skid_brake7.dds`,
`weed_02b.dds`) are ambiguous_exact only because of GTR2 archive hits; all their
candidates are GTR2-only and none are reporting-track-local. No uniqueness signal.

## Conclusion

No safe automatic resolver change. Ambiguous refs remain evidence-blocked;
resolution requires track/material-specific evidence or external texture packs.

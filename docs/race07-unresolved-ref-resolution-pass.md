# Race07 unresolved-ref top resolution pass (read-only)

Date: 2026-11-30
Scope: top stale-report genuine unresolved refs (instances>=2, 30 refs) from
`docs/race07-unresolved-ref-context.json`. Split-boundary artifacts excluded.

Roots searched (filename walk, SHA256 dedupe): GTR2Steam/GameData,
Race07Complete/GameData, GTLSteam/GameData, RF1Vanilla/GameData.

## Result

No ref in this set is uniquely resolvable by basename or stem alone across
these corpora. Refs are either missing or ambiguous (multiple distinct hashes).

| Ref | inst | exact files | unique exact | stem files | unique stem | Classification |
|---|---:|---:|---:|---:|---:|---|
| banner.dds | 6 | 0 | 0 | 0 | 0 | missing |
| cone.dds | 4 | 6 | 4 | 6 | 4 | ambiguous |
| line_01.dds | 4 | 0 | 0 | 0 | 0 | missing |
| line_02.dds | 4 | 0 | 0 | 0 | 0 | missing |
| line_03.dds | 4 | 0 | 0 | 0 | 0 | missing |
| ambulance.dds | 3 | 4 | 3 | 4 | 3 | ambiguous |
| asphalt_tem.dds | 3 | 2 | 2 | 2 | 2 | ambiguous |
| border01.dds | 3 | 3 | 3 | 3 | 3 | ambiguous |
| copy.dds | 3 | 0 | 0 | 0 | 0 | missing |
| 1.dds | 2 | 0 | 0 | 0 | 0 | missing |
| 2.dds | 2 | 0 | 0 | 0 | 0 | missing |
| autocampers.dds | 2 | 2 | 2 | 2 | 2 | ambiguous |
| conifer03h.dds | 2 | 2 | 2 | 2 | 2 | ambiguous |
| conifer14.dds | 2 | 11 | 10 | 11 | 10 | ambiguous |
| conifer_wall_back01.dds | 2 | 2 | 2 | 2 | 2 | ambiguous |
| conifer_wall_id4.dds | 2 | 4 | 4 | 4 | 4 | ambiguous |
| conifer_wall_id5.dds | 2 | 2 | 2 | 2 | 2 | ambiguous |
| d.dds | 2 | 0 | 0 | 0 | 0 | missing |
| grass_01.dds | 2 | 13 | 12 | 13 | 12 | ambiguous |
| sand_03_c.dds | 2 | 0 | 0 | 0 | 0 | missing |
| stuff_2.dds | 2 | 2 | 2 | 2 | 2 | ambiguous |
| tent001.dds | 2 | 2 | 2 | 2 | 2 | ambiguous |
| tent002.dds | 2 | 2 | 2 | 2 | 2 | ambiguous |
| tent003.dds | 2 | 2 | 2 | 2 | 2 | ambiguous |
| tent005_1.dds | 2 | 2 | 2 | 2 | 2 | ambiguous |
| track_asphalt.tga | 2 | 0 | 0 | 5 | 5 | ambiguous stem-only |
| tree02.dds | 2 | 30 | 25 | 30 | 25 | ambiguous |
| tree05_bark.dds | 2 | 9 | 4 | 9 | 4 | ambiguous |
| tree09.dds | 2 | 16 | 13 | 16 | 13 | ambiguous |
| tree13_branch.dds | 2 | 11 | 10 | 11 | 10 | ambiguous |

## Evidence notes

- `banner.dds`, `line_01-03.dds`, `copy.dds`, `1.dds`, `2.dds`, `d.dds`,
  `sand_03_c.dds`: no exact/stem candidates in searched corpora. These remain
  missing under local evidence.
- Ambiguous refs have multiple distinct payload hashes; selecting one without
  material/track context would be unsafe.
- `track_asphalt.tga`: no exact `.tga`, but 5 distinct `.dds` stem candidates
  (Gothenburg, Gothenburg_10, Pau, Valerbanen, ...), so stem-only resolution is
  ambiguous.

## Full regenerated genuine-set extension (2026-12-01)

`docs/race07-unresolved-ref-context.json` was regenerated from the current
stale whole-game report (`${TMPDIR:-/tmp}/opencode/race07_whole/conversion-report.json`)
and converted GTR GMT scans. Validation: report distinct 158 / instances 211 ==
regen distinct 158 / instances 211; no missing/extra refs; 2 mixed refs
(`2.dds`, `d.dds`) have both bounded and unbounded-only track instances.

The same basename/stem SHA256-deduped walk was run over the 119
genuine-or-mixed refs (refs with at least one bounded converted-GMT context;
same 4 roots: `GTR2Steam/GameData`, `Race07Complete/GameData`,
`GTLSteam/GameData`, `RF1Vanilla/GameData`). Classification by exact filename
first, then stem with image extensions:

| Class | Refs | Notes |
|---:|---:|---|
| missing | 43 | no exact/stem image candidate in searched corpora or GTR2/GTL/RF1 archives |
| ambiguous_exact | 62 | multiple distinct exact-name payload hashes (includes 5 found in GTR2 archives) |
| ambiguous_stem | 14 | no exact-name match; multiple distinct stem hashes |
| unique_exact / unique_stem | 0 | no safe automatic resolver candidate |

This confirms the top-30 result extends to the regenerated genuine set:
**0/119 refs are uniquely resolvable by basename or stem alone**. The 39 pure
split-artifact refs are unbounded-only in converted GMTs and are excluded from
this resolver check. Track/material-context evidence or external packs remain
required for any safe resolution.

*Update 2026-12-01:* in-archive scan of GTR2/GTL/RF1 GameData MAS/GTR/GTL
archives (1,195 archives, 0 errors) found 5 of the prior loose-walk-missing refs
in GTR2 archives (`barfence2.dds`, `image5.dds`, `sandedge1.dds`,
`skid_brake7.dds`, `weed_02b.dds`), all with multiple distinct SHA256s; they are
reclassified as `ambiguous_exact`, not resolvable.

## Conclusion

Top unresolved refs remain unresolved for evidence-based reasons: missing
locally or content-ambiguous. No safe automatic basename/stem resolver change is
justified by this pass. Next step would require track/material-context evidence
or external shared texture packs.

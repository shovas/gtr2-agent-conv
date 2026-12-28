# Category completion tracking plan

Status: **CT2 geometry identity pilot complete for one ATLN MAS archive
(2026-12-27); 465/465 member outcomes joined and stored in a versioned scoped
snapshot, all 465 converted outputs read back and parsed with nonempty meshes.
CT3 report ingestion is active; SCGT root geometry is now covered at 13,293/13,293
across 30 MAS archives. A non-SCGT F1 2000 archive scope also passes exact join
at 1/1. F12000 now has a root-wide exact denominator of 25,392 geometry records;
all **25,392/25,392** are assessed and complete at the offline structural gate
across 53 MAS archives. This is physical geometry conversion evidence, not full
vehicle package or runtime validation. F12001's exact root geometry scope is
now **11,365/11,365 complete** at the offline structural gate. SCGT, F12000,
and F12001 together contribute **50,050/570,541 (8.77%)** assessed geometry
records. F12002's exact root geometry scope is also **13,100/13,100 complete**
at the offline structural gate across 36 MAS archives. SCGT, F12000, F12001, and
F12002 together contribute **63,150/570,541 (11.07%)** assessed geometry
records. Nested/archive-only pilots remain excluded from that numerator.
Project-wide completion remains not measured.
Broader simulator/category coverage remains open under CT5.** This is a
reporting side project. C1–C3 file discovery,
classification, and category inventory are already complete for the readable
census; this plan covers C4 outcome measurement and reporting only.

## Goal

Give each physical file category a defensible view of how much source content
has a known disposition and how much has reached its category-specific GTR2
completion gate. Preserve separate logical measures for cars, tracks, talent,
and references when their units differ from physical files.

The report must never turn missing evidence into a failed conversion or treat
an aggregate output count as proof that particular source records converted.

## Metrics and outcome contract

Keep these measures distinct for each category, title, and source-root scope:

1. **Inventory records** — the census denominator from the exclusive physical
   category. A shared source root is counted once in project-wide totals, even
   when it appears in multiple product views.
2. **Outcome assessment coverage** — source records with a validated,
   identity-linked terminal outcome divided by census records in scope. This
   measures evidence coverage, not conversion success.
3. **Conversion completion** — records meeting the category's accepted GTR2
   completion gate divided by records established as applicable to that gate.
   Publish numerator and denominator with the percentage. If applicability or
   evidence coverage is not established, show `Not measured` rather than 0%.
4. **Disposition counts** — exclusive counts for `complete`, `partial`,
   `source_invalid`, `source_missing`, `unsupported`, `blocked`, and
   `not_assessed`. A record gets one current outcome; evidence history remains
   in its source report.

`complete` means the named gate passed; `partial` means work was performed but
the gate did not pass. `unsupported` and `blocked` are assessed outcomes but do
not count as complete. `not_assessed` means no reliable outcome is connected.
Applicability (`applicable`, `not_applicable`, `unknown`) is a separate field;
only applicable records enter the completion denominator. If a missing source
unit has no census record to join, report it in the logical-unit view or an
explicit inventory gap, not as a fabricated physical-file outcome.

An outcome row must carry the census `record_id` (or enough canonical identity
fields to resolve it exactly), category, product/source-root scope, outcome,
category-specific gate, source report path and SHA-256, report timestamp,
adapter/schema version, and optional target output identities. Names alone,
basenames, totals, or material-reference counts do not establish a join.

The canonical physical identity is `(root_id, relative_path)` as emitted by
`file_inventory.py`; archive members use the archive-relative path plus member
name. Do not join by content hash unless a future deduplication design explicitly
changes the denominator. Reject duplicate outcomes, unknown IDs, category
mismatches, scope mismatches, and stale inventory hashes. Keep source-root
completeness separate from conversion outcome completeness.

## Category completion gates

Finalize these gates with converter owners before ingesting outcomes. The
candidate units below are deliberately not interchangeable.

| Category | Candidate unit and success gate | Important boundary |
|---|---|---|
| `geometry_mesh` | One source mesh record; converted, written, and structurally validated in the target package | Output mesh count can differ from source-file count; join each input record |
| `texture_material` | Physical texture record packaged/readable by GTR2, plus a separate active-reference closure measure | Active material references are not physical texture files |
| `animation_camera` | One source asset parsed and converted or preserved in a target-consumable form | Runtime use and visual correctness remain separate evidence |
| `audio_config` | One config parsed/adapted and all required references resolved | Count files and referenced audio separately |
| `audio_media_bank` | One media/bank record readable or validly carried into target package | Archive members and bank containers are separate physical records |
| `ui_menu` | One asset decoded/adapted and wired into a supported target path, or explicitly unsupported | A readable image is not proof of UI integration |
| `video_presentation` | One file validated and either target-compatible/carryover or explicitly unsupported | May have no active GTR2 presentation path |
| `replay_telemetry` | One record parsed/adapted into the supported target replay or telemetry path | Replay frames, files, and sessions are different units |
| `documentation_localization` | One record assigned a documented disposition; conversion success is reported only for a defined target use | Retained documentation must not inflate playable-content completion |
| `configuration_other` | One record assigned a subtype contract and a validated target disposition | Split by subtype before reporting a single conversion percentage |
| `archive_container` | Container indexed and members handled according to a declared extraction/carryover policy | Container handling is not equivalent to converting every member |
| `runtime_dependency` | Dependency identified and compatible target dependency present/verified | Platform compatibility and client acceptance are separate gates |
| `other_unclassified` | No conversion score until category is resolved; retain as unclassified inventory debt | Never count unknown content as complete or failed |

The completion gate may be structural/offline for an initial metric. Semantic,
package-closure, and runtime gates must be separate fields when available; a
category's percentage must name which gate it measures. Do not label offline
validation as runtime acceptance.

## Ordered work packages

### CT1 — Audit evidence and lock category contracts

- Inventory existing converters and archived reports by category. Mark each
  source as `identity_level`: exact record identity, deterministic resolvable
  identity, aggregate-only, or no evidence.
- For each category, record its denominator unit, applicability rule, accepted
  outcome states, success gate, source-root scope, partial-inventory behavior,
  and authoritative report producer.
- Identify every report that currently has counts but no source-record mapping.
- **Done when:** all 13 categories have a reviewed contract or an explicit
  `not measurable yet` reason and reconsider condition; no aggregate count is
  presented as file-level evidence.

### CT2 — Add a stable outcome export and exact-join pilot

Progress 2026-12-27: `track_to_gtr2.convert_mas()` now emits a per-data-member
outcome row with archive entry index, source member, disposition, and target
member where one exists. The SCGT caller supplies the stable census root ID and
root-relative source archive path; IDs use
`root_id|member|archive_relative_path|member_index`. A synthetic MAS regression
confirms failed, copied, and extracted outcomes are identical for serial and
parallel modes. A limited read of `SportsCarGtUsa/Mas/atln.mas` (limit 1)
exported one converted and 464 `skipped_by_limit` rows; all **465/465** IDs
matched that archive's census records. A full conversion of this archive then
emitted 465 converted rows and 465 output members. All IDs were unique, all
465 matched census rows and `geometry_mesh` categories, and source member names
matched; every converted target member was present in the output archive. This
closes the exact identity/output pilot for one archive, not root-wide ATLN4
completion. The remaining gate is a normalized exact-join conservation
validator with duplicate, unknown-ID, category/root mismatch, missing-outcome,
and output-evidence regressions before reporting category completion.

CT2 result 2026-12-27: `progress_outcomes.validate_exact_join()` now validates
normalized outcome rows against census `record_id`s, accepting the census's
`primary_category` field directly. It rejects duplicate/unknown IDs, census and
outcome root/category mismatches, gate mismatches, stale inventory/source
report hashes, missing rows, invalid provenance/timestamps, mixed contract versions, and
complete rows whose target outputs are absent from the archive manifest or
lack category-gate validation evidence. It conserves disposition counts and
recomputes assessment coverage plus complete/applicable-assessed counts without
turning `not_assessed` into a failed conversion. The real ATLN pilot used the
2026-12-27 classified census SHA-256
`b5c4bba278a377f98115a483cc3c2e0734aac6d038ce2e7d57eb6b25cfa0418c`: 465 census
rows, 465 current conversion outcomes, 465/465 output members read back, and
465/465 output GMTs parsed with nonempty mesh arrays. The exact-join result is
100% assessed and 465/465 complete at `offline_structural_validation` for this
archive only. The raw member-outcome report and normalized snapshot are now
persisted under `progress/outcomes/`; the converted target archive itself was
temporary. No wider-root or project-wide completion claim follows.

- Start with `geometry_mesh` in one fully inventoried, bounded source root with
  recent conversion evidence. SCGT ATLN4 is a candidate because the package has
  detailed conversion and closure reports; first verify that its source inputs
  can be named at census-record granularity. If they cannot, add source identity
  fields to the converter report before attempting the join.
- Export one outcome per source mesh record, including records converted,
  copied, skipped, failed, and not reached. Map converter outcomes to the
  contract states without assuming that one input equals one output mesh.
- Join to the census and prove: every joined ID exists once; category and root
  match; no census record is silently dropped; outcome counts partition the
  assessed set; generated target outputs have evidence links.
- **Done when:** pilot `assessment coverage` and `conversion completion` can be
  independently recomputed from the exported rows, and a deliberately malformed
  or duplicate join is rejected.

### CT3 — Store normalized outcomes and report the measures

- Non-SCGT archive pilot (2026-12-27): F1 2000
  `SEASON00/TRACKS/MONZA/MONO.MAS` contains one `CLOUDS.VRL`. The shared build
  identity export produced `F12000|member|SEASON00/TRACKS/MONZA/MONO.MAS|0`; the
  exact census join found one `geometry_mesh` row, and the output
  `MONO.gtr::CLOUDS.gmt` read back with one mesh. Persisted scope snapshot
  `progress/outcomes/f12000_mono_geometry_v1.json` and raw report
  `progress/outcomes/source_reports/f12000_mono_member_outcomes_v1.json` validate
  as 1/1 assessed, 1/1 complete for `offline_structural_validation`. The scope
  remains separate from global root totals. This pilot does not establish the
  F12000 root denominator or cover reused/embedded archives.
- Non-SCGT archive-subset follow-up (2026-12-27): converted
  `SEASON00/TRACKS/MONZA/MONT.MAS` (125 geometry members) and
  `SEASON00/TRACKS/INDIAN~1/INDT.MAS` (137) directly with exact `F12000`
  member identities. All **262/262** census rows joined once and all **262/262**
  target GMTs read back and parsed with nonempty meshes. The persisted
  `f12000_track_subset_geometry_v1.json` is an `archive_subset` scope, separate
  from the 1-record MONO archive pilot and excluded from global root totals.
  The current F12000 classified census has **25,392 geometry records across
  53 MAS archives**; this subset covers 262 records and is not root-wide.
  This run did not use `track_to_gtr2.build(content_dir=...)`: no archive was
  reused, so its 262/262 result does not include reused outputs. The shared
  builder now exports exact member IDs for `content_dir` reuse as
  `reused_unverified` with `member_outcomes_status=not_assessed`; this preserves
  denominator accounting without claiming the existing target matches those
  source bytes. A distinct source archive with a colliding MAS filename is
  also surfaced under `archive_aliases` with exact member IDs and
  `same_name_unverified` / `not_assessed` dispositions. This accounts for its
  physical rows but does not establish which content the shared target archive
  contains. Do not infer F12000 root completion or reused-output validity from
  this subset.
- `progress_outcomes.validate_snapshot()` now validates a versioned, scoped
  snapshot envelope and recomputes measures from its rows against the census
  and source-report hash manifest. `write_snapshot()` validates before an
  atomic JSON replacement, and `load_snapshot()` rechecks the current inventory
  hash when reading. `progress_sync.py` now loads snapshots against their
  exact root/archive census rows and verifies report hashes; text/Markdown/JSON
  expose the resulting scope as a separate evidence row, excluded from global
  census totals. Scope rows carry their product/root mapping and honor product
  and category filters. SCGT's entire root geometry category now has an exact
  13,293-record denominator across 30 archive scopes; other products and the
  project-wide category denominator is still mostly unassessed. Global category
  assessment now accepts only exact root/category scopes and deduplicates by
  root ID; the nested ATLN scope does not inflate the root result. Project-wide
  completion remains unmeasured until full denominator coverage.
- Preserve the source report hash, timestamp, inventory hash, category contract
  version, and exact denominator scope in stored snapshots.
- Validate count conservation and duplicate/unknown identity guards at load
  time. Keep per-product shared-root views from inflating unique-root totals.
- Render category, product, and project views with records, assessed count,
  assessment coverage, applicable count, completed count, conversion
  completion, explicit dispositions, and inventory completeness.
- Keep `Not measured`, zero records, and a measured 0% completion distinct in
  both text/Markdown and JSON.
- **Done when:** an independent recomputation from outcome rows matches report
  numbers, filters preserve global unique-root totals, and tests cover exact
  joins, duplicate outcomes, stale hashes, missing outcomes, partial roots, and
  denominator conservation.

### CT4 — Extend adapters by evidence readiness

After CT2/CT3 pass, integrate categories in this order:

1. `texture_material`, keeping physical texture records separate from active
   texture-reference closure.
2. `animation_camera` and `audio_config` / `audio_media_bank`.
3. `configuration_other`, after subtype-specific contracts are defined.
4. `ui_menu`, `video_presentation`, and `replay_telemetry`.
5. `runtime_dependency`, `archive_container`, and
   `documentation_localization` using disposition/compatibility gates where
   conversion itself is not meaningful.
6. `other_unclassified` remains unscored until classification evidence resolves
   the record.

Reuse audited reports where they contain exact source identities. Where they
only contain counts, add identity export at the producer or keep the category
unmeasured; do not rerun conversions solely to make historical aggregates look
like per-file evidence.

### CT5 — Reconcile breadth and publish limitations

- Run adapters across all available roots, retaining partial/opaque inventory
  state and missing-corpus status.
- Audit representative success and failure cases per converter family; compare
  report totals to source records and generated target manifests.
- Publish coverage for every category, even when the value is explicitly
  unmeasured, with the exact reason and reconsider condition.
- **Done when:** each applicable category has a reproducible denominator,
  source-linked outcome coverage, a named completion gate, and verified
  numerator/denominator; categories without sufficient evidence remain visibly
  unmeasured instead of receiving invented percentages.

## Data model and safeguards

Recommended outcome row:

```json
{
  "record_id": "root-id|member|archive.mas|42",
  "category": "geometry_mesh",
  "outcome": "complete",
  "method": "converted",
  "applicability": "applicable",
  "gate": "offline_structural_validation",
  "source_report": "conversion-reports/example.json",
  "source_report_sha256": "<lowercase sha256>",
  "inventory_sha256": "<classified census sha256>",
  "contract_version": 1,
  "target_outputs": ["GameData/Locations/Example/EXAMPLE.gtr"]
}
```

Use a source-root-relative identity in stored data; absolute workstation paths
are not stable provenance. Keep evidence rows separate from summary percentages
so that every reported value can be rebuilt and audited.

Required checks:

- outcome identity uniqueness and exact census membership;
- exclusive category agreement and root-scope agreement;
- one outcome per in-scope physical record per gate/version;
- assessed + `not_assessed` equals the in-scope record count;
- completion numerator is a subset of applicable, assessed records;
- no product-view shared root is counted twice in unique-root totals;
- inventory partiality and unsupported archive wrappers stay visible;
- filtered text, Markdown, and JSON agree on all numerator/denominator values.

## Current constraint

The published report shows 908,189 physical census records. Geometry assessment
is 63,150/570,541 (11.07%) from exact SCGT, F12000, F12001, and F12002 root scopes; all other
physical categories currently have zero linked root assessment coverage. The
CT2 ATLN and F12000 archive-subset pilots remain separate evidence views and do
not inflate project totals.
Other archived conversion evidence still includes aggregate package counts and
reference-closure counts that cannot be promoted to per-file evidence without
producer-side identity mapping. Further CT3 work is extending exact root
coverage, not changing the percentage formula or reclassifying the census.

## Links

- [Progress reporting protocol](progress-reporting.md)
- [Progress-report hierarchy and C1–C5 design](progress-reporting-hierarchy-plan.md)
- [Physical category inventory index](../knowledge/INDEX.md)

# Reiza SCE/AMS full track material closure

Status: **observed offline on four selected layouts, 2026-12-29**. This is not
family-wide material coverage or runtime playability. The live queue and
reconsideration conditions are in `../../docs/current-mission.md`.

## Reproducible scope and results

`track_audit_harness.py --full-material-closure` regenerated each package
serially (`--jobs 1`, 300 s cap) from its read-only location and audited all
TRK-referenced GMT materials. The first Ortona invocation mistakenly pointed
`--content-dir` at the read-only source; a permission error stopped it before
a report. Corrected runs omitted that writable-output option and used private
scratch. All four had zero converter failures, zero structural audit problems,
all referenced GMTs parsed, and `review` status due to full-material residuals.
Archived JSON and logs are under `../gtr2-project-archive/conversion-reports/tracks/`
relative to project root.

| Source/layout | GMTs parsed | Active refs resolved | Missing texture names (slots) | Unproven stage-2 names | Stage-sequence diagnostics |
|---|---:|---:|---|---:|---:|
| StockCarExtreme/Ortona/Ortona1 | 653/653 | 6,166/6,208 | FENCEB.DDS (36), FLOODLIGHT_GLOW.DDS (6) | 3 | 37 |
| StockCarExtreme/Salvador/SalvadorStockCar | 883/883 | 8,018/8,108 | BIGRADIO.DDS (4), CEMENT_WHITE2.DDS (4), GRASS_MULTE.DDS (80), RED-BRICKS.DDS (2) | 1 | 83 |
| Automobilista/Velopark/Velopark1 | 997/997 | 8,089/8,191 | CEMENT_NATURAL.DDS (102) | 10 | 118 |
| Automobilista/Caruaru/Caruaru | 653/653 | 6,031/6,079 | BLUE_WHITE_WOOD.DDS (6), FENCEPOLEC_B.DDS (2), FLOODLIGHT_GLOW.DDS (38), ROADDETAIL_DX8.DDS (2) | 7 | 106 |

Report filenames:
`sce_ortona1_full_material_closure_20261229.json`,
`sce_salvadorstockcar_full_material_closure_20261229.json`,
`ams_velopark1_full_material_closure_20261229.json`, and
`ams_caruaru_full_material_closure_20261229.json`. All four have zero shader
stage capacity/bounds overflow. A stage-sequence diagnostic is a heuristic
role mismatch; it is not proof that reordering texture slots is safe.

## Source attribution and mapping limits

Read-only MAS table/payload inventories found the missing exact names absent
from each named location's source archives. Across all 140 SCE location MAS
tables (zero read errors), Ortona's FENCEB has 21 sibling occurrences spanning
seven decoded hashes, and FLOODLIGHT_GLOW has eight occurrences/two hashes.
Salvador's BIGRADIO copies are byte-identical but no same-object provenance
links them; CEMENT_WHITE2 has two sibling hashes, GRASS_MULTE one other
location, and RED-BRICKS no SCE exact copy. Formula Truck aliases for the
last two are fidelity approximations specific to that corpus.

Across all 258 AMS location MAS tables (zero read errors), Caruaru's
BLUE_WHITE_WOOD, FENCEPOLEC_B, FLOODLIGHT_GLOW and ROADDETAIL_DX8 each have
two or three distinct sibling payload hashes; none occurs in Caruaru's three
local archives. Near names in Caruaru (`FENCEPOLEC`, `FLOODLIGHT_AO`,
`ROADDETAIL`) lack proven equivalent roles. Velopark1 repeats the prior
Velopark2 102-slot CEMENT_NATURAL gap: 32 copies across 21 decoded hashes in
other AMS locations, none in Velopark; see
`ams_velopark2_texture_gap_inventory_20261227.json` and
`../../docs/negative-results-index.md`.

The three Ortona `TERRAINV2EUD` stage-2 occurrences were inspected from
`StockCarExtreme/GameData/Locations/Ortona/OrtonaMesh.MAS` members
`GRASS01.GMT`, `GRASS35.GMT`, `GRASS36.GMT` (type-1 MAS member payload,
decrypted in memory with `isi_crypt.decrypt_bytes(skip=4)`, parsed with
`gmt_format`). Their `GRASSB` material records are each 2,520 bytes, stage
names `L0DIFFUSET0/L1DIFFUSET0/TERRAINV2EUD`, nine active DDS slots and
stage-tail shape `[[1,1],[2,7],[0,0]]`. In the same GRASS01 member, adjacent
`GRASSA` uses the documented no-go `TERRAINV2E` with identical shape and
first eight texture slots; the ninth is GRASS_DIFFD versus GRASSB's
GRASS_ROCKFACE. GRASS01 material-0 GMT-relative offset is `0xc4da`, L2 name
`0xc782`, first texture `0xc8a6`; GRASS35 material-1 offsets are
`0xd97c/0xdc24/0xdd48`; GRASS36 material-1 offsets
`0xcb9a/0xce42/0xcf66`. Source compressed entry offsets are
39,029,226 / 39,660,494 / 39,704,515 respectively. No exact target for
this nine-texture shape exists in the proven catalog
(`gsc_stage_compat.py`, `docs/negative-results-index.md`), so a nearest-name
shader rename is unsupported.

The four cases show distinct source-local gaps plus unproven shader shapes.
They do not justify copying arbitrary same-name files, inferring a common
resolver bug, or promoting 70 SCE/122 AMS AIW-bearing layouts to full
material closure. Reopen a specific name with an attributed local payload,
controlled material-role evidence, or an exact-shape target shader validated
in GTR2. A larger sweep should answer a new measured coverage question or
follow a shared fix; it is not itself a repair.

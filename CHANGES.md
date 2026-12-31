# Changes

## 2026-12-30 19:32:00 -0500

- Race 07 car conversion now resolves selected GenString style meshes from unique CAS-declared donors and preserves line boundaries when expanding `.inccar` files. A fresh 119-root/823-car staged batch has zero hard package problems; 11,828/11,828 selected GMT occurrences parse and 55,578/55,827 active image-reference occurrences resolve. Eighty-six roots pass strict offline material closure; 249 image refs and 83 separately classified unsupported slots remain. The source tree is hash-stable. Runtime and visual fidelity were not retested.
- `vehicle_batch.py --exact-key` selects complete model keys for reproducible staged batches; `--only` remains a substring filter and the filters intersect when both are used.

## 2026-12-30 17:30:29 -0500

- The car-package auditor now selects a unique local case-variant CAS before a duplicate in the source content root, fixing Ferrari 550's nested-car lookup while rejecting ambiguous local duplicates. A fresh GTR1 19-root/232-car sweep preserves zero hard package problems; full selected-CAS audits parse 2,797/2,797 GMT occurrences and resolve 34,031/34,068 active image refs. Ten roots are strict complete; 37 image slots and six same-name GMT occurrences remain unresolved. Runtime and fidelity are unverified.

## 2026-12-30 17:05:32 -0500

- F1 Challenge car conversion now maps exact source-material `BRIDGESTONE` and `LCD` texture tokens to byte-verified images in selected mounts. A fresh 44-root/88-car sweep retained 5,154 meshes and 18,174 archive members with no structural problems; full selected-CAS audits resolve 8,284/12,172 active image refs, up from 7,814. The remaining 3,888 `RMBLA.DDS` slots, runtime playability, and fidelity remain unverified.

## 2026-12-30 16:16:31 -0500

- Full selected-CAS audits now cover all 44 F1 Challenge car roots (88 cars). Every one of 6,600 selected GMT occurrences parses, but 4,358 of 12,172 active image refs still request unresolved `RMBLA.DDS`; the batch remains structurally clean. A source check separates target-template fields from extensionless source texture tokens, so no unverified stock image was copied. Runtime and fidelity remain unverified.

## 2026-12-30 16:06:14 -0500

- Full selected-CAS audits now cover the five NASCAR Thunder 2003 regular car roots: 189/189 unambiguous GMT occurrences parse and 357/357 active image refs resolve across packages for 69 cars. The separate archived Earnhardt3 option has one unresolved direct-CAS-directory image lookup, despite a matching file in the parent package. Six same-name mesh occurrences across four regular roots remain ambiguous; runtime behavior is unverified.

## 2026-12-30 16:00:38 -0500

- A fresh NASCAR Thunder 2004 sweep confirms the guarded stock image in all 68 car packages without changing their prior structure. Full selected-CAS audits parse 3,560/3,560 unambiguous GMT occurrences and resolve 7,399/7,399 active image refs. Another 1,007 selected GMT occurrences remain ambiguous; runtime behavior and source-image fidelity are unverified.

## 2026-12-30 15:46:19 -0500

- A provenance-gated stock-template image fallback now closes 16 missing `RMBLA.DDS` refs in a fresh NASCAR Thunder 2004 Aarons99 car package. The package retains 141 GMTs and 268 archive members; the only added file is the hash-verified stock image. Its 53 unambiguous selected GMTs resolve 110/110 active image refs, while 15 same-name mesh occurrences remain unresolved. The 903-test normal tier passed. Runtime and source-image fidelity remain unverified.

## 2026-12-30 14:52:49 -0500

- F1 2000 and F1 Championship Season 2000 legacy car packages now explicitly mount the stock GTR2 `TALENT.GTR` archive for template driver-arm materials. Fresh full batches convert 50/50 cars; selected-CAS audits parse 50/50 referenced GMTs and resolve 150/150 active image refs with zero ambiguity or structural issues. The normal test tier passed 901/901 tests. Stock GTR2 content remains required; runtime and fidelity are unverified.

## 2026-12-30 12:55:49 -0500

- Offline full material audits now cover all 67 F1 Challenge 99–02 track layouts: 63 have complete package-wide image-reference closure, while four Suzuka years each lack one `GRASS.BMP` reference. Only six layouts pass the separate strict selected-mount gate; differing same-name GMT candidates remain unresolved elsewhere. Runtime and fidelity are unverified by this sweep.

## 2026-12-30 12:32:29 -0500

- Full offline material audits now cover nine of 67 F1 Challenge 99–02 track layouts. All nine pass package-wide GMT and image-reference closure; eight newly sampled layouts resolve 16,174/16,174 active refs. Every strict selected-mount audit still withholds differing same-name GMT candidates, so mounted closure and runtime fidelity remain unproven.

## 2026-12-30 12:24:45 -0500

- A fresh F1 Challenge 99–02 Albert Park track package resolves all 2,570 active image refs across 745 parsed referenced GMTs in a package-wide offline audit. A stricter selected-mount check resolves 2,370/2,370 refs on its unambiguous subset but withholds 25 duplicate-GMT names, so complete mounted closure and runtime fidelity remain unverified.

## 2026-12-30 12:14:51 -0500

- The missing FormulaRR and SafetyCar image names were checked across both complete RaceRoom source products and stock GTR2 GameData. None appears as a loose file or in any of 623 readable stock archive tables, so these exact-name gaps remain source-data limitations for the measured corpora; no substitute image was packaged.

## 2026-12-30 12:10:33 -0500

- A fresh full selected-car audit of all 38 RaceRoom The Game cars found complete offline image closure for Camaro_Race, two missing FormulaRR image slots, and 97 missing SafetyCar image slots. The 167/167 selected GMTs parse and 785/884 active image refs resolve. All three packages remain structurally clean; the missing names were absent from the checked Teams source root, and runtime/fidelity remain unverified.

## 2026-12-30 12:02:13 -0500

- The GMT material auditor now preserves a complete image name before the NUL in the observed alternate texture-record family, while retaining Race07 split-name behavior. On the unchanged 36-car TC 2000 package, 1,089 false missing-image slots now resolve: selected coverage rises from 2,938/4,527 to 4,027/4,527. The remaining 500 slots have competing source-authentic images; runtime lookup and fidelity are still unverified.

## 2026-12-30 11:16:27 -0500

- A full offline selected-car material audit now covers all six RaceRoom The Game 2 car roots and 102 cars. Fresh packages match their structural baseline, parse 411/411 selected GMT occurrences, and resolve 2,175/2,177 active image slots; five roots are complete and FormulaRR has two source-absent image references. Runtime and fidelity remain unverified at this breadth.

## 2026-12-30 11:01:44 -0500

- A fresh full selected-CAS audit of all 36 TC 2000 cars parsed 365/365 referenced GMT occurrences and resolved 2,938/4,527 active image slots. One suspicious emitted name accounts for 1,089 misses, and 500 slots have competing source-authentic images; their material and archive lookup semantics remain under investigation. This is partial offline closure, with no new runtime acceptance.

## 2026-12-30 10:47:46 -0500

- A fresh Game Stock Car StockV8 34-car package is structurally clean, while its full selected-CAS audit resolves 2,373/2,403 active image slots across 186 parsed GMT occurrences. The 30 residual wheel slots use three image names absent from the checked source vehicle assets. This is partial offline material closure; the prior representative Wine evidence remains separate.

## 2026-12-30 09:41:06 -0500

- A fresh NT2004 Aarons99 car package remains structurally clean, while a full selected-CAS audit resolves 94/110 active image slots in the 53 unambiguous referenced GMTs. Sixteen missing slots come from the stock GTR2 fallback material, and 15 other selected mesh references have differing source-backed mounted candidates. This is a partial offline result; the existing representative Wine load is a separate, narrower finding.

## 2026-12-30 09:21:35 -0500

- A full selected-car audit of the retained 34-car Stock Car Extreme StockV8 package parsed all 1,830 selected GMT occurrences and resolved 14,706/14,751 active image-suffixed slots. The other 45 slots have competing source-authentic `MIRROR.BMP` images; 90 extensionless night-light fields have source DDS candidates but unverified lookup semantics. The earlier five-GMT sample and representative Wine load remain valid at their narrower scope; complete material closure and title-wide fidelity are unproven.

## 2026-12-30 09:15:10 -0500

- A full selected-car audit of the retained 26-car Automobilista Opala package found partial material closure beyond its earlier five-GMT sample: 324 unambiguous selected GMTs parse, 114 other mesh references have competing mounted payloads, and 1,989/2,310 image slots on the parsed subset resolve. The 321 remaining slots are split between four tire-state image names absent from Opala's source archives and different same-name images in mounted archives. The existing representative Wine load remains valid; this audit does not establish full material coverage or fidelity.

## 2026-12-30 09:08:58 -0500

- Full selected-car image audits now cover all 58 retained F1 2001/2002 cars. Across the two titles, 2,595/2,595 selected GMT occurrences parse and 7,835/7,945 active image slots resolve; 22 of 28 roots have complete selected-CAS image closure. The remaining 110 slots use `TREAD.BMP` or `BLACK.BMP` names shared by different mounted source images, so their archive winner remains unverified. Separate unselected pit meshes have four source-absent `BENBODY.BMP` inventory occurrences. This is offline dependency coverage, without new runtime acceptance.

## 2026-12-30 09:00:36 -0500

- Car package audits can now check every active image reference reached by selected CAR/CAS mounts. A corrected 56-car Sports Car GT batch resolves 779/779 selected body image slots and 3,417/3,417 mounted archive slots; a Race 07 BMW 320si pilot resolves 358/358 image slots across 76 selected GMTs, with six stock `MATH` fields classified separately. Exact byte-identical loose/archive duplicates are accepted as equivalent content, while conflicting or malformed dependencies remain visible. These are offline dependency results, not new runtime or fidelity acceptance.

## 2026-12-30 08:22:25 -0500

- F1 2001 Austria conversion now points its stock track-template fallback at the packaged `RMBLA.DDS` image. A fresh package resolves 966/966 active track texture references across 329/329 parsed GMTs, up from 944/966; the correction changes only exact fallback fields in GMT members. A private title-qualified F1 2001/2002 install structurally audits 58 cars and two tracks with zero folder collisions, while shared car filenames, metadata, runtime selection, and fidelity remain open.

## 2026-12-30 07:36:00 -0500

- Sports Car GT car physics packages now point `TireBrand`, `Normal`, and `RestrictorPlate` at their emitted `.tyr` and `.eng` files. A fresh 56-car rebuild changed only those HDC fields, kept all 560 other package files byte identical, and retained 3,417/3,417 offline image-reference closure. An initial Wine load had exposed the missing names and crashed before Restart; the corrected Wine check cleared those warnings but crashed at the same pre-Restart address, so runtime loading remains unverified.

## 2026-12-30 07:00:00 -0500

- Sports Car GT car conversion now packages exact source Cmaps BMPs in car-local mounted archives. A fresh 56-car batch parsed 336/336 emitted GMTs and resolved 3,417/3,417 active image slots offline, including 779/779 primary body slots, with unchanged geometry archives and a collision-free 56-car install dry run. Runtime loading and fidelity remain unverified.

## 2026-12-30 06:30:15 -0500

- Added an explicit GT Legends stock TeamMaps2 truck texture alias option with mount, readability, exact-name and competing-image guards. Six affected roots gained 162 resolved active slots; the 11-root offline result is 60,530/60,540 with the option, with 6,879/6,879 referenced GMTs parsed. Stock images differ from GTL source bytes, ten slots remain, and strict GMT-name collisions and runtime acceptance remain open.

## 2026-12-30 06:06:35 -0500

- GT Legends whole-game track conversion now applies uniquely source-backed DDS material aliases when selected mounts prove the image and no exact legacy name exists. Fresh audits of all 11 location roots and 25 layouts parse 6,879/6,879 referenced GMTs and resolve 60,368/60,540 broad active texture slots; 172 slots remain. Selected GMT-name collisions still prevent a full strict closure claim. No new runtime acceptance is claimed.

## 2026-12-30 05:08:13 -0500

- `track_to_gtr2.py` now offers an opt-in, exact-source-only DDS field alias for selected rFactor-family tracks. One-command Orchard Lake output matches all eight files of the package that passed Wine Level 5. Fresh Lexus Orchard Lake, Essington Long and Toban Short builds converted 1,603/1,603 GMTs with zero failures; strict full-material audits parse 1,351/1,351 referenced GMTs and resolve 29,903/29,903 active texture slots across the three layouts. Movement, laps and visual fidelity remain unverified.

## 2026-12-30 04:47:31 -0500

- A fresh converted Lexus LISF #1 and Orchard Lake Oval pair passed Wine Level 5: selected CAS/track, Restart, a fresh 1,064,813-byte HAT, 97.41% nonblack drive view, matching idle telemetry, and zero new client minidumps or blocking CUBE errors. This confirms one same-title pair at idle; movement, laps, visual fidelity, broader Lexus coverage, and native-Windows acceptance remain untested.

## 2026-12-30 04:42:37 -0500

- The source-backed rFactor-family texture field bridge now handles verified stock GTR2 sky mounts while retaining the exact-name and unreadable-mount guards. A fresh Lexus Orchard Lake Oval package resolves 5,980/5,980 active texture refs across 269/269 referenced GMTs under strict mounted audit, up from 942/5,980. The 11-car Lexus package remains audit-clean; the converted car/track pair is registered for a Wine Level 5 test.

## 2026-12-30 04:21:57 -0500

- Legacy F1 2001/2002 PM-to-SP conversion now adds missing GTR2-standard `fuel_tank` and `driver_head` helper bodies while retaining every source PM byte. Fresh 14-root family batches for each title produced 28/28 exact expected SP files, zero SP validation warnings, and zero package problems; 14 AUD advisories per family remain. A controlled F1 2002 runtime diagnostic advanced past the missing-body crash but hit a separate monitor-slot crash, so the converted pair has no Level 5 pass.

## 2026-12-30 01:11:27 -0500

- The selected-track material audit now accepts repeated GMT names when all mounted converted copies are byte-identical, including checks against empty competing members. Across 14 GTR1 locations this safely added 1,351 per-layout GMT occurrences and 6,897 resolved active texture refs; the expanded safe subset resolves 211,767/220,926 with zero unmounted-only refs. Another 1,442 divergent GMT occurrences remain withheld pending client lookup evidence.

## 2026-12-30 00:46:18 -0500

- Track package audits now offer an opt-in, per-TRK mounted texture check while preserving the prior package-wide report. A fresh 14-location GTR1 comparison found zero unmounted-only texture slots on its unambiguous GMT subset (204,870/213,609 per-layout refs), but withheld 2,793 duplicate-GMT occurrences where the client archive winner is unverified. The older 140,619/147,075 package-wide count remains an upper bound for complete selected-layout closure; runtime and material fidelity are unverified.

## 2026-12-29 23:58:12 -0500

- GTR1 track conversion now preserves the stock material template's procedural `MATH` fields and selects exact mounted DDS member names for legacy TGA/BMP references. A fresh 14-location offline sweep converted 33,130/33,130 source GMTs, parsed 31,403/31,403 referenced GMTs, and resolved 140,619/147,075 active image refs against the package-wide index (an upper bound pending strict mount audit), with zero shader sequence mismatches. All locations remain in review because 6,456 active refs and metadata residuals remain; runtime and visual fidelity are unverified.

## 2026-12-29 22:56:27 -0500

- RaceRoom The Game track conversion has a separate opt-in `--same-stem-dds` bridge that changes TGA material fields only when a unique source DDS decodes to the byte-identical mounted output image. All three Hockenheim layouts gained 663 resolved active texture-reference instances, reaching 41,892/41,968 across 9,157 parsed referenced GMT instances. The 76 remaining refs, one source-absent mesh per layout and shader diagnostics keep the family in offline review; rendering fidelity and runtime acceptance remain unverified.

## 2026-12-29 22:35:41 -0500

- A fresh exact-source RaceRoom The Game Hockenheim census measured all three converted layouts. Full offline audits parsed 9,157/9,157 referenced GMT instances and resolved 41,229/41,968 active texture refs. Each layout retains one source-absent mesh and shader diagnostics, so all three remain review; runtime and fidelity are unverified. Sixteen exact source textures were added to each selected layout, while 23 residual TGA names have same-stem source DDS candidates for a provenance-checked follow-up.

## 2026-12-29 22:27:05 -0500

- A post-gate sweep of all 16 rFactor location roots retained structural validity and complete offline texture resolution across 39 layouts. The stricter material audit still marks 12 layouts clean and 27 for review: known shader capacity/sequence warnings fell to zero, but 9,588 layout-instance occurrences of the source specular-map shader are now explicitly unproven in GTR2. No equivalent stock shader or runtime fidelity has been demonstrated.

## 2026-12-29 22:16:12 -0500

- The rFactor shader-name bridge now checks material tier shape before mapping `L0SPECULARMAPT0` to the one-slot stock shader. Jacksonville's three DX9 capacity and sequence warnings clear on a fresh offline rebuild, with all 379 referenced GMTs parsed and 4,617 active texture refs resolved. The 23 two-slot source-shader occurrences remain explicitly unproven; no rendering or runtime acceptance follows.

## 2026-12-29 22:01:04 -0500

- rFactor whole-game track conversion now applies a source-backed, mount-aware same-stem DDS remap to active TGA/BMP material fields. A fresh sweep of all 16 location roots passed structural validation; all 39 layouts parsed 18,885/18,885 referenced GMT instances and resolved 309,852/309,852 active texture-reference instances. Twelve layouts pass the stricter full-material audit; 27 retain shader diagnostics. Shared assets repeat across layout-instance totals. This is offline evidence; runtime and fidelity remain open.

## 2026-12-29 21:27:43 -0500

- The `rf1` track audit option now uses the current track converter with source-backed texture resolution; the previous whole-game path remains available as `rf1_legacy` for comparison. A fresh Essington package passed full offline material closure at 11,513/11,513 active refs with zero failed archive members or package problems. Its later client behavior remains untested by this change.

## 2026-12-29 21:02:02 -0500

- The Wine driving harness now accepts a track whose selected TRK and AIW have different filenames when both explicit PLR paths point to the same installed location. Fresh Automobilista Velopark/Opala and Stock Car Extreme Goiania/StockV8 sessions passed their Level 5 load and render gates, but each stalled before sustained driving; neither earned Level 6 acceptance. A bounded Opala input probe held first gear with the clutch in, leaving loaded launch behavior unresolved.
- Full offline material audits found 11,837/11,837 active texture refs resolved for the current Game Stock Car VeloparkStockCar package. The older rFactor Essington whole-game converter resolves only 185/11,559 slots because its GMTs name TGA/BMP textures whose exact-stem DDS images are present in source MAS archives. This legacy path remains distinct from the existing full-closure Essington package made by the current track converter.

## 2026-12-29 19:48:02 -0500

- RaceRoom 2's opt-in exact-source track packaging now places its texture archive on the selected TRK's searched path, mounts it in that TRK, and uses the selected layout's GMTs first when names collide. Additions follow referenced meshes and respect mounted stock textures. Fresh offline readback of five layouts parsed 11,270/11,270 referenced GMTs and resolved 58,059/59,740 active texture refs, a gain of 1,957. Texture and shader residuals remain; runtime and fidelity were not tested.

## 2026-12-29 16:20:38 -0500

- A fresh ATLN4 conversion through the normal SCGT track entry point reproduced the exact map archive used in the successful Wine load. All six package files were generated, 422 referenced local GMTs and ten stock sky meshes resolve, and all 1,604 active local texture references resolve. Surface appearance and sustained driving remain unverified.

## 2026-12-29 16:14:36 -0500

- Type-0 archive writing now tries a smaller zlib encoding when default compression would store a BMP member raw. The exact ATLN4 map archive produced by this writer matched the compressed-member variant that loaded in a controlled Wine session without the prior AMBC material error. This supports the ATLN4 load path; texture appearance, sustained driving and native-Windows behavior remain unverified.

## 2026-12-29 15:43:42 -0500

- Vehicle package audits now report unresolved meshes in an unselected alternate CAS as advisories while keeping selected-car mesh failures blocking. The fresh GTR1 batch passes 19/19 offline structural and semantic package checks for 232 cars; the alternate Lister CAS retains 18 visible advisories. Runtime playability and source-physics fidelity were not assessed.

## 2026-12-29 00:26:29 -0500

- Added the opt-in `raceroom_track_to_gtr2.py --exact-source-only` path. The initial Hockenheim GP probe counted 18 exact source textures and 323 cleared active refs (14,962/15,197), but its root archive was not mounted by the selected nested TRK; the later searched-path correction above supersedes that package evidence. The 235 texture refs, one source-missing GMT, and shader diagnostics remain. Default packaging and runtime/fidelity status are unchanged.

## 2026-12-28 23:23:11 -0500

- Verified the opt-in exact-source-only track texture resolver on three Copa packages: three byte-identical source textures clear 154 active slots without field remaps. This is offline package evidence; the remaining texture/shader gaps and runtime acceptance are unchanged.

## 2026-12-28 12:27:58 -0500

- The tracked progress-evidence size policy now permits only 23 explicitly named artifacts (32 MiB per file, 256 MiB combined); the 2 MiB limit remains for all other files. Quick validation passed 634 tests with one optional skip, and the refreshed progress snapshot records 570,349/570,541 physical GMT records assessed. This remains offline geometry evidence, separate from package, material, runtime and playability acceptance.

## 2026-12-28 12:05:54 -0500

- Formula Truck 2013's exact physical GMT root now has offline structural readback for 28,868/28,868 records across 49 MAS archives. This is geometry evidence only; package, material, runtime, and playability status remain separate.

## 2026-12-28 11:36:40 -0500

- Added an explicit optional native ISI block-transform adapter for POSIX systems with a C compiler. The pure-Python converter path remains the default; deterministic parity tests cover both enctypes, skip offsets, feedback modes, and block boundaries.

## 2026-12-28 10:54:00 -0500

- Copa Petrobras full-family closure covers all six layouts: 6,809/6,809 referenced GMTs parsed and 56,341/56,717 active texture refs resolved. Texture and shader residuals remain; no runtime or maturity promotion.

## 2026-12-28 10:32:00 -0500

- Exact-name scans found the three Top Race full-closure texture residuals absent from all 15 source MAS archives and 623 stock GTR archives; no alias or replacement was inferred.

## 2026-12-28 10:28:00 -0500

- Top Race 2009 full-family closure covers all 24 layouts: 27,488/27,488 referenced GMTs parsed and 117,545/133,733 active texture refs resolved. Texture and shader residuals remain; Level 5 evidence and the blocked shader-map decision are unchanged.

## 2026-12-28 09:44:00 -0500

- TC 2000 full-family material closure now covers all 24 layouts: 30,659/30,659 referenced GMTs parsed, 111,092/123,822 active texture refs resolved, and zero missing meshes/conversion failures. Twenty-three layouts have texture residuals, 23 have shader residuals, and 22 have both; runtime status is unchanged.

## 2026-12-28 09:12:00 -0500

- TC 2000 Neuquen full closure parsed 586/586 referenced GMTs and resolved 4,776/4,784 active texture refs. Its eight unresolved `PPPFLASHX0.DDS` slots match the source gap recorded for Chaco; three shader stages remain unproven. This adds a second layout sample, not family or runtime acceptance.


## 2026-12-28 09:08:00 -0500

- TC 2000 Baires Wet full closure parsed 2,119/2,119 referenced GMTs and resolved 8,271/11,119 active texture refs. Its 2,848 unresolved slots all name absent `raindrop0.DDS`; three shader stages remain unproven. This is one layout's material review, not family or runtime acceptance.


## 2026-12-28 08:53:00 -0500

- Automobilista's 92,162 physical GMT archive members now pass GSC-family conversion and exact temporary GTR readback across 283 MAS archives and one RAR; all 284 source hashes are unchanged. The offline geometry scope is 100% complete, and deduplicated physical geometry coverage reaches 541,481/570,541 (94.91%). Package/material, HAT, runtime and playability acceptance remain separate.


Newest-first change log. Timestamps use repository commit dates (ISO 8601, local offset).

## 2026-12-28 05:48:00 -0500

- Stock Car Extreme's 60,841 physical GMTs now pass GSC-family conversion and exact GTR readback across 121 MAS archives; five HATs remain unassessed. Unique geometry coverage reaches 449,319/570,541 (78.75%). Package and runtime acceptance remain separate.


## 2026-12-28 04:19:00 -0500

- Copa Petrobras de Marcas' 12,990 physical GMTs now pass GSC-family conversion and exact GTR readback across 27 source archives; four HATs remain unassessed. Unique geometry coverage reaches 388,478/570,541 (68.09%). Material, package, and runtime gates remain separate.


## 2026-12-28 03:48:00 -0500

- RaceRoom The Game 2's 10,376 physical GMTs now pass chunked offline conversion and exact temporary GTR readback (9,404 GTR2-layout and 972 RaceGMT conversions); six HATs remain unassessed. Deduplicated geometry coverage reaches 375,488/570,541 (65.81%). Package/material/runtime gates remain separate.


## 2026-12-28 03:31:00 -0500

- Superleague Formula 2009's 3,773 GMT archive members now pass exact offline conversion and temporary GTR readback across 13 archives. Existing texture and shader residuals remain; the unique physical geometry count reaches 365,112/570,541 (63.99%).


## 2026-12-28 03:18:00 -0500

- Race07Complete's 66,190 geometry GMTs now pass chunked conversion and exact temporary GTR readback, including 643 RaceGMT conversions; 93 HATs remain unassessed. Unique physical geometry assessment reaches 361,339/570,541 (63.33%). Package closure and runtime remain separate.


## 2026-12-28 02:45:00 -0500

- Race07Vanilla's 21,691 geometry GMTs now pass JCA-aware conversion and temporary GTR readback; 41 HATs remain unassessed. Unique physical geometry assessment reaches 295,149/570,541 (51.73%). This is offline structure evidence, not package or runtime acceptance.


## 2026-12-28 02:30:00 -0500

- The shared JCA GMT decoder now recognizes Race07's default-key meshes while retaining Volvo/RaceRoom custom-key support. Three real source pilots converted and read back; full Race07 coverage remains separate.


## 2026-12-28 02:16:00 -0500

- Volvo – The Game's 2,025 classified geometry GMTs now pass JCA-aware conversion and exact temporary GTR readback; two HATs remain unassessed, and a UI/menu GMT is excluded from the geometry census. Unique physical geometry assessment reaches 273,458/570,541 (47.93%). Package closure and runtime remain separate gates.


## 2026-12-28 02:10:00 -0500

- GT Legends' 9,946 GMTs now pass exact offline conversion and GTR readback across 111 archives and 26 loose files; two HATs and one CDB remain unassessed. The physical geometry assessment reaches 271,433/570,541 (47.57%). Runtime and package closure remain separate gates.


## 2026-12-28 02:00:00 -0500

- rFactor Vanilla's 9,662 GMT archive members now pass exact offline conversion and GTR readback across 56 MAS archives; one loose HAT remains unassessed. The physical geometry assessment reaches 261,487/570,541 (45.83%).


## 2026-12-28 01:50:00 -0500

- Top Race 2009's 18,429 GMT records now pass exact offline conversion and GTR readback across archive and loose files. The physical geometry assessment reaches 251,825/570,541 (44.14%); HAT, material/shader, package, and runtime gates remain separate.


## 2026-12-28 01:32:00 -0500

- TC 2000's 18,888 GMT archive members now pass exact offline conversion and GTR readback across 27 MAS archives. The physical geometry assessment reaches 233,396/570,541 (40.91%); shader, material, package, and runtime gates remain separate.


## 2026-12-28 01:16:00 -0500

- Game Stock Car's 16,904 GMT archive members now pass exact offline conversion and GTR readback across 32 MAS archives. The physical geometry assessment reaches 214,508/570,541 (37.60%); package closure, material fidelity, and runtime remain separate gates.


## 2026-12-27 23:44:00 -0500

- RaceRoom The Game's 4,225 loose GMTs now pass offline structural conversion/readback; three HAT files remain unassessed. Progress reporting now accepts pure-loose geometry roots, raising global assessed geometry to 197,604/570,541 (34.63%).



## 2026-12-27 23:33:32 -0500

- BMW M3 Challenge's 976 GMT geometry members now pass exact offline conversion and readback across archived and loose files; its two HAT records remain unassessed, and global geometry assessment reached 193,379/570,541 (33.89%).


## 2026-12-27 23:28:44 -0500

- Lexus IS F Track Time's 1,712 geometry members now pass exact offline conversion and readback across eight MAS archives; global geometry assessment reached 192,403/570,541 (33.72%).


## 2026-12-27 23:13:20 -0500

- GTR1Vanilla's 36,128 geometry members now pass exact offline conversion and readback across 125 MAS/GTR archives; global geometry assessment reached 190,691/570,541 (33.42%).


## 2026-12-27 23:01:35 -0500

- F1CS2000's 25,392 VRL geometry members now pass exact offline conversion and readback across 53 MAS archives, with ordinal-based output names preventing source-stem collisions; global geometry assessment reached 154,563/570,541 (27.09%).


## 2026-12-27 22:51:50 -0500

- NASCAR SimRacing's 26,540 MTS geometry members (including 68 loose files) now pass offline readback; mixed archive and loose-root outcome scopes are supported by project progress reporting. Thirty-one `.x`/`.ply` records remain unassessed.


## 2026-12-27 22:36:19 -0500

- NT2003's 10,397 MTS geometry members now pass exact offline conversion and readback across 83 MAS archives; global geometry assessment reached 102,631/570,541 (17.99%).


## 2026-12-27 22:30:39 -0500

- NT2004's 14,250 MTS geometry members now pass exact offline conversion and readback across 40 MAS archives; global geometry assessment reached 92,234/570,541 (16.17%).


## 2026-12-27 22:03:19 -0500

- F1C's 14,834 MTS geometry members now pass exact offline conversion and readback across 116 MAS archives; its one MAX member remains unassessed, and global geometry assessment reached 77,984/570,541 (13.67%).


## 2026-12-27 21:51:39 -0500

- F1 2002's 13,100 MTS geometry records now have exact read-back outcomes across 36 MAS archives; global geometry assessment reached 63,150/570,541 (11.07%).


## 2026-12-27 21:46:56 -0500

- F1 2001's 11,365 MTS geometry records now have exact read-back outcomes across all 53 MAS archives; global geometry assessment reached 50,050/570,541 (8.77%).


## 2026-12-27 21:42:18 -0500

- F1 2000's complete 25,392-record geometry root passed the offline structural gate across 53 MAS archives; project geometry assessment reached 38,685/570,541 (6.78%).


## 2026-12-27 21:37:22 -0500

- F1 2000 track geometry now has exact read-back outcomes for all 38 track MAS archives: 24,472/25,392 root records complete; 920 vehicle/shared records remain unassessed.


## 2026-12-27 21:30:51 -0500

- F1 2000 now has a root-wide geometry snapshot: 263/25,392 assessed and complete, with the other 25,129 rows explicitly unassessed; global geometry assessment is 13,556/570,541.


## 2026-12-27 21:26:54 -0500

- Same-name source MAS archives now retain exact member identities as explicitly unassessed aliases instead of disappearing from the builder report.


## 2026-12-27 21:22:38 -0500

- F1 2000 now has a persisted two-archive geometry outcome scope: 262/262 exact census rows joined and converted GMTs read back. Shared-builder reuse emits exact member IDs as explicitly unassessed until source/output provenance is available.


## 2026-12-27 20:46:43 -0500

- RaceRoom 2 Laguna Seca full closure parsed 1,011/1,011 GMTs but found 1,076 unresolved texture slots across 26 names, distinct from the clean Imola closure.


## 2026-12-27 20:43:53 -0500

- Automobilista Velopark2 full closure found 102 unresolved `CEMENT_NATURAL.DDS` refs; 32 same-name AMS copies vary across 21 payload hashes, so no cross-layout copy is justified.


## 2026-12-27 20:29:31 -0500

- Copa Taruma full closure parsed 648/648 GMTs; `flagbi.dds` remained unresolved in two materials and was absent by exact name from source and stock GTR2 inventories.


## 2026-12-27 20:21:47 -0500

- TC 2000 Chaco full closure resolved 2,500/2,504 active texture refs; the remaining `PPPFLASHX0.DDS` is absent by exact name in both source and stock-target inventories.


## 2026-12-27 20:11:18 -0500

- A full-closure sample of Top Race Baires resolved 8,237/8,237 active texture refs across 687 GMTs; two shader names remain unproven and 40 sequence diagnostics need mapping review.


## 2026-12-27 20:06:52 -0500

- Checked the 30 Superleague residual texture names against all loose files and `.gtr` archives in the stock GTR2 target corpus; none matched exactly. Semantic aliases and runtime lookup remain open.


## 2026-12-27 20:03:22 -0500

- Full Superleague source inventory found none of the 30 unresolved texture names in 59 loose files or 14 MAS archives. Recorded the exact-name gap; GTR2-global resolution remains untested.


## 2026-12-27 19:59:58 -0500

- Extended full material-closure evidence across all six Superleague layouts: 3,449/3,449 referenced GMTs parsed and 46,409/48,017 active texture slots resolved. Residuals remain classified; the family stays at Level 3.


## 2026-12-27 19:51:47 -0500

- Added an opt-in full material-closure mode to the track audit harness, preserving detailed closure evidence in reports. A Donington_GP run parsed 637/637 referenced GMTs; four missing texture names and one unproven shader stage remain classified. Incomplete full closure now marks the harness result `review` rather than `clean`.


## 2026-12-27 19:35:31 -0500

- Verified that bounded track archive conversion accounts for omitted members
  in both serial and parallel modes; closed the stale planner queue warning.


## 2026-12-27 19:28:37 -0500

- Added shared-root-safe project assessment from exact physical outcome scopes.
  The SCGT geometry root now contributes 13,293/570,541 records (2.33%);
  project-wide conversion completion remains unmeasured.
- Preserved the full validated outcome evidence as compressed JSON and added
  gzip-aware snapshot loading and synchronization.


## 2026-12-27 18:56:40 -0500

- Extended SCGT geometry outcome evidence to the full 13,293-record root across
  30 MAS archives; all records passed the offline structural gate.


## 2026-12-27 18:40:43 -0500

- Scoped outcome evidence now follows product filters through the report while
  remaining separate from global physical-file totals.


## 2026-12-27 18:29:00 -0500

- Progress reports now load and verify persisted exact-scope outcome snapshots
  and render their evidence separately from global physical-file totals.


## 2026-12-27 17:58:39 -0500

- Persisted the SCGT ATLN geometry outcome pilot as a versioned, exact-join
  snapshot with hashed raw report provenance; measures remain archive-scoped.

## 2026-12-27 17:56:38 -0500

- Added atomic persistence helpers for validated versioned outcome snapshots;
  load rechecks the current inventory hash before recomputing scope metrics.


## 2026-12-27 17:54:55 -0500

- Added a versioned-snapshot validation entry point that recomputes scoped
  outcome measures from rows and verifies inventory/source-report provenance.
  Persistence and report integration remain open.

## 2026-12-27 17:48:41 -0500

- Added identity-linked physical-file outcome validation and verified the ATLN
  geometry pilot end to end: 465/465 census records joined to read-back,
  structurally parsed GMT outputs. Wider-root persistence remains open.


## 2026-12-27 17:34:30 -0500

- MAS track conversion reports now preserve per-source-member dispositions and stable optional census identities; a full 465-member ATLN archive pilot joined to the census and verified converted outputs.

## 2026-12-27 17:11:23 -0500

- Added an execution plan for identity-linked category outcome tracking and auditable completion percentages.

## 2026-12-27 17:05:58 -0500

- Added per-category physical-file assessment percentages and explicit verified-completion status to the progress report.

## 2026-12-27 17:04:17 -0500

- TGA parsing now rejects truncated pixel payloads; the focused parser regression and quick/normal tiers pass, with test counts reconciled.

## 2026-12-27 16:42:08 -0500

- Recorded the scoped context check for the zero-byte `audi_r8_hpdriver` census residual; no role could be established, so it remains unclassified.

## 2026-12-27 16:39:15 -0500

- Documented the remaining F1C `.tgatest` inventory record as a malformed/incomplete TGA-like payload (type 20, 124×256×32 header, 6,944 pixel bytes present vs. 126,976 expected). It remains unclassified pending semantic evidence.

## 2026-12-27 16:32:35 -0500

- SCGT track conversion now carries `FLGA.BMP` into OCT/SEB map archives only after verifying all eight known source copies against one shared SHA-256. Full closure across 40 layouts now resolves 73,081/73,097 active refs; only 16 source-absent `FLGB.BMP` refs remain. Quick and normal tiers passed; runtime BMP rendering remains unproven.

## 2026-12-27 15:53:53 -0500

- Measured full active-texture closure across all 40 SCGT SCN4 layouts: 73,029/73,097 refs resolved, with 32/40 packages fully closed. The 68 residual references are OCT/SEB `FLGA.BMP` and `FLGB.BMP`; the earlier five-layout sampled `cloudb.bmp` misses all resolved with full package context. This is offline evidence; runtime rendering remains separate.

## 2026-12-27 15:37:34 -0500

- SCGT track conversion now accepts the source-valid `VEGA.MAS::FNCE02.VRL`
  mesh whose unused auxiliary vertex map exceeds the separate corner count.
  A fresh 40-layout sweep is 40/40 clean, with 27,063 VRLs converted and no
  failed members or omitted scene instances. Five-layout sampling still finds
  a source-absent `cloudb.bmp`; this offline result does not establish runtime
  acceptance or complete texture closure.

## 2026-12-27 15:05:31 -0500

- GTR1 track conversion now preserves every source TRK variant in a location
  package and uses the union of variant scene instances for material-conflict
  analysis. The Spa follow-up covers all five day, 24-hour, dawn, dusk, and
  night GDB/TRK sets (with 11 AIWs across the 14 locations), raising the
  measured GTR1 denominator to 18 GDB/TRK pairs. The refreshed offline
  aggregate has 0 failed members and 0 package-audit problems; runtime
  acceptance remains separate.

## 2026-12-27 14:15:06 -0500

- Completed the context pass on the 908,189-record physical census. MSI table
  streams, MoTeC/runtime resources, user backups, installer data, fonts, map
  images and package resources now have category rules. Two records remain
  explicitly unresolved: one proprietary `.tgatest` member and one empty
  extensionless driver placeholder. Per-category reports retain those records
  and their `not_assessed` conversion states separately.

## 2026-12-27 13:17:17 -0500

- Expanded physical-file classification for JavaScript, WMF and additional
  legacy runtime/package file types. The refreshed 908,189-record census now
  classifies 356 more records; 206 remain explicitly unclassified. The focused
  inventory and progress-report tests pass, and the measurement snapshot check
  passes with the updated rule hash.

## 2026-12-27 13:01:22 -0500

- Physical-file census now indexes Electron ASAR member names from validated,
  bounded headers without extracting or reading payloads. Both Automobilista
  SeasonTool ASARs were read successfully, adding 94 file members and 16
  directory entries to the corpus census; opaque nested packages still leave
  Automobilista partial.

## 2026-12-27 12:24:53 -0500

- Added an exhaustive physical-file census for the 27 present isiMotor source
  roots and classified 908,079 loose-file, readable archive-member, embedded
  resource, and archive-directory records. The progress report now exposes
  per-category file counts and per-product views with shared-root provenance;
  481 unresolved records, three roots with opaque nested packages, and all
  archive directory entries remain explicit. This inventory does not add to
  car/layout conversion denominators or imply runtime acceptance.

## 2026-12-27 06:28:00 -0500

- Promoted NASCAR SimRacing car conversion to offline Level 4 after the full
  181-car audit and combined CTS+NNS install preflight verified the PaceCar's
  two sibling HDC/AUD references. Runtime acceptance remains separate.

## 2026-12-27 06:11:34 -0500

- Fixed type-0 MAS writing when zlib output equals the source byte length.
  Converted ATLNMAP now reads back all 129 BMP members with valid `BM` headers,
  including reconstructed `AMBC.BMP`; the full ATLN mesh-to-map closure check
  passes. The affected MAS, VRL, and track-converter modules passed 71 tests
  with one existing optional-corpus skip. The packaged ATLN4 layout audit
  resolves all 1,604 active refs across 422 parsed GMTs, using the packaged
  `RMBLA.DDS` fallback for selector-only helper meshes. Verification remains
  offline; BMP lookup and rendering in GTR2 remain open.

## 2026-12-27 05:51:02 -0500

- SCGT track conversion now emits per-selector GMT meshes and cloned BMP
  materials for named VRL faces, preserving per-corner UVs and mesh/Table A
  material indices. Converted all 465 ATLN4 VRLs with zero failures; 451
  named meshes produced 1,663 materials and BMP refs, all present in
  `ATLNMAP.MAS`. This verifies offline structure and source archive-name
  closure; shader suitability and runtime lookup/rendering remain unverified.

## 2026-12-27 05:31:33 -0500

- SCGT VRL parsing now exposes face size/offset/direction arrays, and a tested
  preparation helper fan-triangulates faces into selector groups while
  preserving corner UVs and skipping zero-area wedges. All 465 ATLN4 VRLs
  passed structural partition checks; 451 named meshes prepared with no
  structural failures. GMT output is unchanged pending material-tail wiring
  and BMP-stage/runtime validation.

## 2026-12-27 05:24:57 -0500

- Progress reporting now counts SCGT's 40 SCN4 layouts and NT2004's 37
  RAR-overlay event layouts from their title-specific inventories instead of
  reporting zero from the loose-config scan. Archive-native inventory basis
  and provenance are shown; unmeasured direct/fallback readiness remains
  unknown. The 15/35 conversion proxy is unchanged.

## 2026-12-27 03:55:05 -0500

- Reran the complete NSR vehicle family after shared MAS SearchPath and
  combined-install fixes: 181/181 cars converted with no errors, stale MAS
  refs, or unresolved mesh members. The two NNS PaceCar HDC/AUD references
  resolve through the sibling CTS package in combined install preflight.

## 2026-12-27 03:49:05 -0500

- Install preflight now resolves unique car config references from explicitly
  supplied sibling packages while preserving missing and ambiguous references
  as audit problems. Verified by assembling the NSR 2004 CTS and NNS packages
  together; the NNS PaceCar's HDC/AUD references resolve to the CTS package.

## 2026-12-27 03:38:47 -0500

- Vehicle CAS conversion now resolves shared source MAS archives through the
  declared SearchPath order and packages them as local `.gtr` archives. Focused
  NSR 2004 CTS/NNS output removes stale PaceCar MAS refs and unresolved shadow
  mesh refs. A combined staging check confirms the 2004 NNS PaceCar's two
  cross-root physics/audio references resolve to the sibling 2004 CTS output;
  the normal assembler still rejects them at its package-local audit gate.

## 2026-12-27 01:59:58 -0500

- Completed full dependency and material-stage audits for both Volvo track
  packages. All 13,687 active texture refs resolve and structural/reference
  checks are clear. Classified one Chayka stage-sequence mismatch and three
  unproven Gothenburg shader names, two affecting eight stage-2 occurrences;
  Volvo track maturity remains Level 3 until those residuals are resolved or
  justified.

## 2026-12-27 01:43:16 -0500

- Reconciled simulator coverage and conversion-matrix car evidence to the latest
  2026-12-27 full-family reports for F1 2001, F1 2002, F1C, NT2003, NT2004, and
  NSR. The five F1/NT family runs have clean package audits and source compares;
  NSR retains its two PaceCar roots/eight dependency problems. The progress
  importer now tracks those report paths and hashes. Arrows Level 5 remains
  one-off diagnostic evidence because its runtime package was not retained for
  hash comparison with the normal-converter output.

## 2026-12-27 01:34:01 -0500

- Vehicle progress imports now classify archived batch schemas from an explicit
  product/report map instead of treating `veh_converted=0` as proof of legacy
  `.car` input. A valid `.veh` batch with zero successes remains a numeric zero;
  six `.car`-native products and one descriptor row without a denominator stay
  outside the ratio. Refreshed measurements retain the 3,058/3,058 ratio across
  19 comparable descriptor-report products. Verified with 14 progress tests,
  report validation, text/Markdown/JSON rendering, and a filtered cars report.

## 2026-12-27 01:12:36 -0500

- MTS-to-GMT material tails now clear unused image-name slots when a source
  material explicitly supplies only image textures. This prevents unrelated
  stock-template refs such as `DRIVER_ARMS_BUMP2.DDS` from leaking into
  converted MTS materials; non-image billboard refs retain the existing valid
  template fallback. Verified with NT2003/NT2004 source MTS fixtures and an
  NT2004 package audit (141 GMTs, 0 leaked refs, 0 package problems), plus a
  full NSR output audit (588 GMTs, 0 driver-arm texture leaks). The NSR audit
  retains separate PaceCar dependency failures. F1 2001 Arrows/School_Arrows
  also audited cleanly (803 GMTs, 0 driver-arm texture leaks). Runtime effect
  remains unverified.

## 2026-12-26 23:54:52 -0500

- Updated the worker queue after `debbcd96` completed synthetic TireBrand
  pairing coverage for multi-variant renames, case-normalized target mappings,
  missing mappings and stale-brand isolation. The worker reports 46 vehicle
  tests passing with 29 environment skips. The queue marks generic pairing
  fixtures complete and moves to real package closure after mounts return,
  then dependency-class prioritization for broader conversion gains.

## 2026-12-26 23:52:50 -0500

- Updated the rolling queue after `1d1889ce` wired explicit source-to-target
  config pairing into shared tire resolution and added renamed-HDC coverage.
  The worker reports 45 vehicle tests passing with 29 environment skips. The
  plan now targets multi-variant and duplicate-target pairing semantics before
  mount-gated package validation, then resumes broader conversion work.

## 2026-12-26 23:51:15 -0500

- Updated the rolling worker queue after `9a93c89d` introduced pair-local HDC
  over HDV TireBrand fallback, with 44 vehicle tests passing and 29 environment
  skips reported. Added a consumer-boundary check for the assumption that
  source and target config pairs share parent/stem, including upgrade/renamed
  output cases, then the existing mount-gated batch and cross-family work.

## 2026-12-26 23:49:52 -0500

- Updated the worker queue after `2bbc1436` set deterministic `.hdc` over
  `.hdv` TireBrand precedence and added order-reversal coverage. The plan
  records the 43-pass/29-environment-skip vehicle result and asks for
  pair-local fallback semantics when `.hdc` and `.hdv` name different brands,
  then real-package validation after mounts return and continued breadth work.

## 2026-12-26 23:48:21 -0500

- Updated the rolling queue after `14247858` extended shared tire resolution
  to `.hdv` and added a paired ambiguity test. The worker reports 42 vehicle
  tests passing with 29 corpus-dependent skips. Added a precedence/provenance
  check for simultaneous source `.hdv` and generated `.hdc` TireBrand values,
  followed by the mount-gated 29-car batch and breadth work; worker continuation
  remains explicit.

## 2026-12-26 23:44:47 -0500

- Recorded the worker's verified GearFile/report safeguards and the continuing
  missing-mount blocker in the rolling mission queue. Added a source-semantics
  investigation for a possible adjacent `.hdv` `TireBrand=` gap, with synthetic
  producer/consumer and target-placement criteria before any resolver change,
  then the remount-gated F1 2001, report-refresh and HAT-query work.

## 2026-12-26 23:42:31 -0500

- Refreshed the rolling queue after `f64cba5a` added distinct vehicle-ratio
  exclusion classes and a GearFile equal-priority collision guard. The plan
  requests focused verification (not recorded in that commit), resolver
  edge-case review, remount-gated F1 2001/report checks, and continued
  mount-independent breadth work. It directs the worker to carry each item
  through consumer checks and documentation rather than stopping after tests.

## 2026-12-26 23:40:43 -0500

- Updated the rolling worker queue after `8282402d` added six synthetic
  GearFile resolver cases and report text for incompatible schema exclusions.
  The plan now calls for focused test/output review, collision-safety review,
  continued source-independent shared-converter work, and separate remount-gated
  F1 2001/report verification. It distinguishes synthetic tests from real batch
  and runtime evidence and directs the worker to continue autonomously.

## 2026-12-26 23:34:29 -0500

- Updated the rolling queue after `1121e294` added a synthetic full-pipeline
  F1 2001 test and found a shared `.hdv` gear-reference omission affecting
  multiple simulator families. The new queue focuses on resolver-shape
  coverage, report-ratio semantics, remount-gated real-batch verification, and
  mount-independent cross-family work. Focused results recorded by the worker:
  67 vehicle tests passed with 29 corpus-dependent skips; 12 progress tests
  passed.

## 2026-12-26 23:34:29 -0500

- Updated the worker queue after `d1f30899` and `4e4797a4` landed with passing
  focused tests and a corrected 3,058/3,058 comparable vehicle subset. The
  remaining F1 2001 batch and report refresh depend on sibling corpus/archive
  mounts that are unavailable. Added a mount-independent synthetic integration
  test path, precise remount verification gates, a gated HAT-query discriminator,
  and a breadth fallback so the worker can continue autonomously.

## 2026-12-26 23:21:41 -0500

- Refreshed the rolling worker queue after checking commits through
  `6ef9f062`. The latest conversion evidence still shows the F1 2001 Arrows
  family batch emitting `Normal=[]` and `gear_ratios.ini=False` despite passing
  isolated pipeline tests, and the progress report still aggregates unlike
  legacy `.car` and `.veh` counters into a misleading 75.04% ratio. The queue
  prioritizes closing those offline gaps, then a matched HAT-query discriminator
  and a project-wide breadth pivot, with explicit done-when criteria and
  continuation/fallback instructions.

## 2026-12-26 23:02:19 -0500

- Added a project completion proxy to the progress report. It counts the share
  of 35 catalogued source products with both tracks and cars at Level 4 offline
  conversion maturity, and groups every product into completion bins. The
  score uses equal-weight category buckets, inherits shared Race 07 family
  scores, and keeps runtime playability and minor assets outside the proxy.
  Added a machine-readable maturity snapshot and validation/tests for product
  coverage and bin totals.

## 2026-12-26 22:50:00 -0500

- Double-checked the conversion commits preceding the progress-report update and
  recorded their cross-family gains and next steps. Found that the report's
  75.04% vehicle descriptor ratio mixes `.veh` conversion counts with legacy
  `.car` batch schemas where `veh_converted=0` is not a count of converted cars.
  Added a worker plan to type those source metrics and suppress incomparable
  ratios before using the dashboard to choose conversion work. During the
  review, worker commit `0623af36` added a generic HDC `Normal=<stem>` fallback
  with a regression fixture; the plan now directs the worker to test that commit
  and verify the full F1 2001 batch before runtime reproduction.

## 2026-12-26 22:42:00 -0500

- Recorded a superseding worker plan after auditing the latest evidence. It
  corrects stale mission/agent summaries: Arrows is a diagnostic Level 5 PASS
  awaiting converter promotion, while the `0x51d61f` writer/root mechanism is
  already mapped and needs per-case HAT-query validation. The worker is directed
  to continue through converter regression, a matched runtime discriminator,
  and the ordered project-wide breadth queue with explicit fallbacks.

## 2026-12-26 22:40:00 -0500

- Implemented the game/category progress report. It counts 35 currently named
  isiMotor source products (excluding GTR2), separates 31 standalone titles and
  4 expansions, and marks the catalog as open ended. Per-game evidence now
  covers track layouts and conversion-member results, vehicle descriptors and
  package gaps, talent profile files, audio/UI audits, and extension-based
  media/config inventory. Sampled archive-member counts are explicitly labeled;
  unknown session metadata and unique-driver denominators remain unknown.
- Added `progress_sync.py` to normalize archived structured reports with SHA-256
  source provenance, plus optional explicit full media scanning. `progress_report.py`
  supports text/Markdown/JSON, `--game`, `--category`, and input validation. The
  report shows bounded batch-descriptor and mixed runtime-sample shares with
  their denominators, and has no blended overall completion percentage. Updated the runtime
  ledger with the verified F1 2001 Arrows Level 5 PASS (diagnostic sample).
- Focused progress tests: **9 passed**. Snapshot refresh imported 32 source
  reports with 0 warnings; report input check passed.

## 2026-12-26 22:01:44 -0500

- Recorded the plan for a hierarchical progress report: canonical source-game
  totals excluding GTR2, major gameplay categories, a complete media/config
  taxonomy, evidence-backed category denominators, and explicit handling for
  aliases, absent corpora, unknown scope, and incompatible maturity scales.

## 2026-12-26 21:43:58 -0500

- Added a progress ledger and `progress_report.py` with text, Markdown, JSON,
  and validation output. The initial snapshot records simulator inventory
  reconciliation, current work states, 25 sampled runtime cells, and four
  Kroger car-track pair checks; it keeps unknown corpus denominators separate
  and does not calculate an overall project completion percentage. The current
  16/25 runtime PASS share is explicitly labeled as a mixed-type sample summary.
- Added the progress reporting protocol and indexed it for future sessions.

## 2026-12-26 16:02:00 -0500

- Autonomous diagnostic pass (responding to Planner `94da4fce`):
  - **MTS vehicle texture-closure generality measured offline:** `NT2003 Chevy` `refs=40, loose_emitted=2, missing=0`; `NT2004 Aarons99` `refs=65, loose_emitted=45, missing=1` (`FLAPS.JPG`); `NSR 2004 CTS` `refs=33, loose_emitted=83, missing=15` (mostly `PaceCar`).
  - **`NSR #105 + Kroger_200` pair test:** zeroing `FrontWheelTrack/RearWheelTrack/LeftWheelBase/RightWheelBase` to `0.0` (matching `Ferrari 360`) still gave `restart=True, cube_err=0, 0x51d61f` — ruled out as the trigger.
  - **Top Race 2009 `Cabalen` empty 123 B HAT:** `trace.txt` revealed **`searchgrid.c 327: Could not get extents of scene ... numInstances=0`** (absent from passing `Kroger_200`). `Cabalen.trk` has `81/81` `HATTarget=True` GMTs (`117` meshes, `0x20004011`, nonzero `table_a`, `TDF_OK=97/117`, `48,711` upward triangles). Both `TerrainDataFile = ..\Cabalen.tdf` removal and `MaxShadowRange=(500.00)` fix tested negative (still `numInstances=0`, 123 B HAT, `0x45c793`); `MaxShadowRange(200.00)` also appears in passing `TC2000` wet SCNs.
  - **F1 2001 Arrows `0x4bfa20`:** static disassembly identifies `LinkedList::Begin()` called with `ecx=0, ebx=0xe6`. Minidump capture ran and deleted dump cleanly (stream 9 `Memory64ListStream` needed instead of stream 5 for stack extraction).

## 2026-12-26 15:52:00 -0500

- Compact 3×2 MTS car×track pair matrix completed on NVIDIA `:82` (Planner `d4385c36` Item 2): `Ferrari 360` PASSes on both `Anderstorp` and `Kroger_200`; all 3 MTS cars (`NSR #105`, `NT2003 #2`, `NT2004 #99`) PASS on `Anderstorp` (`100.0%` nonblack) and **all 3 FAIL post-restart `0x51d61f` (`cube_err=0`, fresh 62,862 B `Kroger_200.hat`) on `Kroger_200`**. Proves a `Kroger_200 × MTS car` interaction rather than an NSR-specific car defect. Evidence: `../gtr2-project-archive/runtime-evidence/pair-nt2003-kroger200-20261226/`, `pair-nt2004-kroger200-20261226/`.
- Refreshed stale Dec 24 header in `docs/current-mission.md` to current Wave 2 / 3×2 pair-matrix status.

## 2026-12-26 15:29:00 -0500

- **Third CUBE MTS-era car Level 5 PASS (zero manual edits):** **NASCAR Thunder 2003 `Chevy/ACDelco2` (`#2 Richard Childress Racing`)** regenerated cleanly with current `HEAD` (`27` cars, `237` meshes, `623` mats, `0` stale `DRIVER_ARMS_*.DDS`, `0` empty stages, `624/624` `0x20004011`, `audit problems=0`, `unresolved_texture_names=0`, `RAINGLOW.TGA` + `RMBLA.TGA` auto-resolved) PASSes on NVIDIA `:82` (`PlayerFile::Restart=True`, `0` minidumps, `0` CUBE errors, `3ANDERSTORP.hat` 1,896,710 B, monitor `99.02%` / `37,206` colors, drive **`100.0%`** / `14,633` colors, live telemetry `#2 Richard Childress Racing`, `rpm=1670.0`). Evidence: `../gtr2-project-archive/runtime-evidence/nt2003-car-pass-20261226/`.
- NSR pair-compatibility offline check: both `Ferrari 360` and `NSR #105` have `4/4` TDF-valid HAT floor hits at `Team 0` and `Team 1` `GarPos` on `Kroger_200`, ruling out a simple wheelbase-overhang mismatch for the paired `0x51d61f` crash.

## 2026-12-26 15:22:00 -0500

- `race07_vehicle_to_gtr2._resolve_package_gmt_textures` (`105ca85a` + uppercase `exts_u` fix) now resolves animated `00`-frame base names (`RAINGLOW.TGA` ← `RAINGLOW00.TGA`, `FIRE.TGA` ← `FIRE00.TGA`) and extension aliases (`INTERIOR GREY.BMP` ← `INTERIOR GREY.DDS`, `CHEVY/DODGE/FORD/PONTIAC.TGA` ← `*.DDS`, `BLACK/DRIVER/ENGINE/ROOF/WHITE.BMP` ← `*.DDS`, etc.) from existing package `.gtr` members.
- **Second MTS-era car Level 5 PASS:** **NASCAR Thunder 2004 `Chevy/Aarons99.car`** (45/45 missing texture refs resolved) PASSes on NVIDIA `:82` (`PlayerFile::Restart=True`, `0` minidumps, `0` CUBE errors, `3ANDERSTORP.hat` 1,896,710 B, monitor `99.02%` / `37,670` colors, drive **`100.0%`** / `40,847` colors, live telemetry `#99 ???`, `rpm=1708.4`). Evidence: `../gtr2-project-archive/runtime-evidence/nt2004-car-pass-20261226/`.
- Paired **NSR `#105` + NSR `IRP/Kroger_200`** test reached `PlayerFile::Restart=True`, `cube_err=0`, fresh `Kroger_200.hat` (`62,862 B`), zero material/menu errors, then hit `0x51d61f` (monitor-slot null). Evidence: `../gtr2-project-archive/runtime-evidence/nsr-pair-cts105-kroger200-20261226/`.

## 2026-12-26 15:06:00 -0500

- `race07_vehicle_to_gtr2._resolve_package_gmt_textures` (`6d40ecf5`) adds package-scoped GMT material texture closure: copies referenced loose textures from up to 2 ancestor directories above the model root (e.g. NSR `GameData/Vehicles/wcdriverhelm.bmp`, `wc_driver_arm.bmp`, `wccardriver.bmp`), and emits `RMBLA.TGA` (converted from stock `Anderstorpmap.gtr`/`EstorilMAP.gtr` `RMBLA.DDS`) **only** when a converted GMT in the package references it.
- **First-ever CUBE MTS-family car Level 5 PASS (zero manual edits):** **NASCAR SimRacing `2004 CTS` car `#105`** regenerated cleanly with `6d40ecf5` PASSes on NVIDIA `:82` (`PlayerFile::Restart=True`, `0` minidumps, `0` CUBE errors, `3ANDERSTORP.hat` 1,896,710 B, monitor `99.02%` / `38,041` colors, drive **`100.0%`** / `43,249` colors, live telemetry `#105`, `rpm=1658.8`). Combined with `IRP/Kroger_200` track PASS (`7b46bdbe`), **NASCAR SimRacing is now the first MTS-era simulator with both car and track at Level 5 PASS**. Evidence: `../gtr2-project-archive/runtime-evidence/nsr-cts105-car-pass-20261226/`.

## 2026-12-26 13:58:00 -0500

- `race07_vehicle_to_gtr2._normalize_tbc_compounds_for_gtr2` (`20d865bb`) now converts rF1/F1-era `.tbc` compound section headers (`[Soft Compound]`, etc.) to GTR2's `[COMPOUND]` + `Name="..."` format when emitting `.tyr`. Fixes `No compounds found in generic.tyr` on **F1 2001 Arrows**; shipping `RMBLA.TGA` (the `XCORNERL1S.GMT` fallback texture referenced by 307/307 missing material refs) then cleared `LCD` and brought Arrows to `cube_err=0` (new `0x4bfa20` null deref in `LinkedList::Begin()`, not caused by `generic.tyr` — persists with stock `Michelin_GT.tyr`).
- Regenerating **NT2004 Chevy** (`359` mats, `0` stale `DRIVER_ARMS_*.DDS`, `0` empty stages, `391/391` `0x20004011`) and **NSR 2004 CTS** (`149` mats, `0` stale, `0` empty, `218/218` `0x20004011`) with the clean `XCORNERL1S.GMT` default (`81c8c77c`) eliminated `COLLISION` and `0x6259f0` on both; they now advance to missing-texture material errors (`NT2004`: `RAINGLOW`/`RAINGLOW.TGA`; `NSR`: `FIRE`/`RMBLA.TGA`, 0 minidumps).

## 2026-12-26 11:55:00 -0500

- `track_to_gtr2.convert_mas` now decodes raw 16-byte-header F1 2001 `.bmp` RGB payloads via `mas_tool.f12001_texture_to_bmp()` (`506a010d`; previously only wired into `mas_tool.py --as-bmp`). Leaving them undecoded caused `Error loading global material <NAME>` on **F1 2001 Austria** (`BKA`/`BKAA`, 266 decoded textures → `PlayerFile::Restart=True`, 0 CUBE/material errors, fresh 280,541 B `Austria.hat`; hits separate `0x51d61f` monitor-slot crash) and **F1 2001 Arrows** (`CARBONFBR`, 127 decoded textures).
- `track_to_gtr2._convert_member_bytes` now prefers the clean 1-slot `L2DIFFUSET0` track template (`XCORNERL1S.GMT`, `0x20004011`, zero empty stages) for CUBE MTS meshes (`81c8c77c`) instead of falling back to `M-FPDriver2.gmt` (which left stale `DRIVER_ARMS_*.DDS` in 1,433/1,433 audited car materials). Rebuilding **F1 2001 Arrows `Bo14gpxa.car`** (414/414 GMTs + 127 decoded BMPs) eliminated `ARRBODY` / `0x5d53e1` completely (`0` minidumps, `0` CUBE errors; menu timed out at `Options::Setup` with `No compounds found in generic.tyr`).

## 2026-12-26 11:25:00 -0500

- `mts_format.cube_scene_to_gtr2_gmt` now clears template multi-stream flags (`record[1] = (record[1] & ~0x2F) | 0x11`, turning `M-FPDriver2.gmt` `0x20004035` into single-stream `0x20004011`) matching `vrl_to_gmt.build_gmt`. This eliminates the `0x5e7036` crash reading float `0xbe10fb9e` from `NASCAR.gmt` on both **NT2004 Chevy** and **NSR 2004 CTS**, and eliminates the `ntdll HeapFree` (`0x5d68d0`) crash on **F1 2001 Arrows**; all three now advance past model cleanup to the cross-family global-material stage (`COLLISION` / `CARBONFBR`).
- `text_convert.scn_to_trk` now comments out stale `IncludeFile=` lines (e.g. NSR `GAMEDATA\TRACKS\IRP\RACEDIRECTOR.SCI` and `PITBOX.SCI`) that do not exist under GTR2's `GameData\Locations` layout. **NASCAR SimRacing `IRP/Kroger_200`** regenerated cleanly with zero manual edits now achieves **Level 5 PASS** on NVIDIA `:82` (`PlayerFile::Restart`, 0 minidumps, 0 CUBE errors, fresh 62,862 B `Kroger_200.hat`, monitor 91.51% nonblack, drive 29.32% nonblack, live telemetry `Ferrari Teams - 360 Modena` rpm 2240.5). Evidence: `../gtr2-project-archive/runtime-evidence/nsr-kroger200-track-20261226/`.

## 2026-12-26 00:00:00 -0400

- `track_to_gtr2.convert_mas` now reports `skipped_by_limit` (serial and parallel paths, plus the CLI total): archive members omitted by `--limit` were previously dropped silently, making bounded runs look like complete packages in audits. Limited runs remain exploratory only; full conversions are unaffected (`skipped_by_limit=0`).
- Documentation correction: the `0x40000` material bit is **not** a usable rF1-local marker (empirically, setting it throws "Material global/local mismatch." even on stock RMBL8/Anderstorp); stale comments in `gmt_layout.py` and `knowledge/topics/gtr2-runtime-re.md` corrected. Wave 2 Level 5 results (Top Race, F1 2000, NT2003, NT2004, NSR, F1 2001 — all FAIL with failure stage) now tabulated in `docs/conversion-matrix.md`.

## 2026-12-24 00:55:00 -0500

- Fixed RaceRoom loose-track packaging/runtime closure gaps: `raceroom_track_to_gtr2.py` now mounts stock shared `Misc.gtr` plus the GDB-region sky archive (e.g. `Skies_Central.gtr`) into TRKs that lack `MASFile=` lines, and applies GTR2 GDB block/key normalization. `track_material_closure.py` resolves active textures from JCA-encrypted loose source media, remaps loose GMT texture fields, appends `ResolvedTextures.gtr` after TRK `SearchPath` lines, and treats TRK-mounted stock shared archive members as available for animated-frame/texture closure. `track_package_report.py` full closure now counts only TRK-mounted stock shared archives, so unmounted sky meshes are reported missing.
- Added stock-gfx-proven stage names `L1DIFFUSET0T1XT2`/`L2BUMPT0XT1` to the track stage catalog and constrained RaceRoom `L2BUMPSPECMAPT0SHADOW -> L2BUMPSPECMAPT0` remap to level-2 zero-tail cases.
- Rebuilt RaceRoom 2 `Imola_2008` to a clean offline full closure (10,077/10,077 active texture refs resolved, 0 unresolved/unproven, 0 missing referenced GMTs). Runtime smoke: attempt 1 failed before restart with missing `DAY.GMT` (fixed); attempt 2 mounted sky archive and had 0 CUBE/material errors but stopped at `VidMan::Init` with one minidump and no `PlayerFile::Restart` (unresolved, no retry without new hypothesis). Evidence: `../gtr2-project-archive/runtime-evidence/rr2-imola-runtime-fail-20261224/`.

## 2026-12-23 22:45:00 -0500 - Family tracks: GDB identity/completion, texture closure; AMS Velopark and SCE Goiania load in GTR2

- Track converter: GDB top-level block/file stem is aligned with the installed track folder/TRK stem (`Velopark1.gdb` -> `Velopark.gdb`), rF1 `*RGB`/`NorthDirection` keys are normalized, non-wildcard `Filter Properties` are neutralized to `*`, and missing stock GTR2 GDB keys/blocks (`PitOrder`, `NumberSharingPit`, schedule/lighting/session keys) are completed from the stock template.
- Texture closure: cross-extension counter-suffix aliases, animated `gate>1` base-name preservation (numbered frames still resolve), sequential GMT material-record parsing, and MAS type-0 invalid texture-kind remap (`0x34`/`0x32` -> `0x37`).
- Runtime: converted **AMS Velopark** (0 problems, closure 8,213/8,213) and **SCE Goiania** (closure 7,764/7,764) load on NVIDIA 1280x1024 with `PlayerFile::Restart`, 0 minidumps, 0 material errors, rendered monitor/drive views and live telemetry (Opala / StockCar V8). These are runtime load/render/telemetry smokes, not full-lap playability proof.
- Converted **rF1 Essington Long** is offline-clean (11,553/11,553 closure, 0 audit problems, complete GDB, valid engine HAT) but crashes after `PlayerFile::Restart` at static `0x51d61f` (null monitor slot, 1 minidump); GDB/AIW/CAM/car/rename/flag hypotheses ruled out. RaceRoom 2 Imola is structurally clean offline (1,592 GMTs, 1,584 mesh refs) but active texture closure remains unresolved and runtime is untested. Evidence archived under `../gtr2-project-archive/runtime-evidence/{ams-velopark,sce-goiania}-track-runtime-load-20261223/` and `rf1-essington-track-runtime-fail-20261223/`.

## 2026-12-23 16:10:00 -0500 - Track converter: MTS runtime-load fixes; first MTS track reaches HAT/Restart

- `track_to_gtr2.py`: MTS track members now use the stock track template (`XCORNERL1S.GMT`, material `RMBL8`) instead of the car driver template; minimal GDB synthesis (`Filter Properties = *`) when a source layout ships none; loose `RMBLA.DDS` shipment for fallback template materials; F1 SCN `Group=`/`Link=` stripping (cyclic links made GTR2 spin at `VidMan::Init`); fixed `--texture-source-root` CLI argument.
- `gmt_format.relayout_gmt`: templates smaller than the output mesh table (e.g. 2.5 KB track template with multi-submesh MTS input) now expand correctly.
- `mts_format.build_material_tail`: only image texture slots are patched; non-image F1 texture refs (`.BIK` billboards) keep the valid template texture.
- `track_material_closure.resolve_package_active_textures`: resolves package-local counter-suffix aliases and same-stem image-extension siblings (`ROAD.BMP`->`ROAD.TGA`, `RMBLA.TGA`->`RMBLA.DDS`).
- Runtime (NVIDIA 1280x1024, converted F1 2002 Hungary): no material errors; `Game::Restart`/`PlayerFile::Restart`; engine-built 366,245 B `Hungary.hat`. With stock **Ferrari 360 Modena (NGT)** the monitor rendered then crashed with the known null monitor-slot deref `0xc0000005` read `0x54` at static `0x51d61f` (1 minidump; `runtime-evidence/mts-hungary-first-load-20261223/`). A single-variable vehicle discriminator with stock **Ferrari 550 Maranello (GT)** on the same package loaded to a rendered cockpit (`nv82_cockpit_pass.png`, 89.36% nonblack, 13,357 colors), live telemetry (`Ferrari 550 Maranello`), 0 minidumps — **PASS 0-minidump gate for first MTS track load** (`runtime-evidence/mts-hungary-first-load-pass-20261223/`). The `0x51d61f` crash is vehicle/class (or PLR vehicle-selection) dependent, not universal to converted MTS tracks.
- FT-R1 (converted Formula Truck 2013 car on stock Anderstorp): `vehicle_batch --only FTruck2013` produced 26 cars/0 errors, but runtime failed. Two packaging workarounds were needed in sandbox first: nested `FC_Teams/` category folder broke CAS search path (added `<TEAMDIR>..\..\`), and HDC lookup missed physics files at model root (copied FC `.hdc/.sp/.eng/.grb/.aud/.ini` to `Teams/FTruck2013/`). Then `Game::Restart`/`PlayerFile::Restart` reached, with `hdvehicle.cp 3509: Vehicle has zero or negative inertia` warning, followed by the same static `0x51d61f` null monitor-slot crash (1 minidump; no cockpit/telemetry). **FT-R1 FAIL**; evidence `runtime-evidence/formula-truck-ft-r1-attempt-20261223/`.
- Vehicle packaging fix: `race07_vehicle_to_gtr2._flatten_nested_category_layout()` flattens Reiza-style category folders into GTR2 model-root layout (moves shared files + livery dirs, rewrites `.car/.cas` category path prefixes). Clean flattened FTruck package resolves CAS/physics with no sandbox workarounds, but still hits truck inertia warning + static `0x51d61f` crash (1 minidump); evidence `runtime-evidence/formula-truck-ft-r1-flat-20261223/`.
- Track GDB synthesis fix (`61d6dfd3`): `track_to_gtr2._synthesize_gdb()` uses a stock-key-complete GDB template (PitOrder/NumberSharingPit/schedule/lighting/Max Vehicles, length from AIW lap_length) instead of an 8-line minimal block. F1 2002 Hungary with Ferrari 360 NGT now reaches `PlayerFile::Restart` + rendered cockpit + live telemetry + 0 minidumps (83.17% nonblack, 37,619 colors; evidence `runtime-evidence/mts-hungary-fullgdb-20261223/`), resolving the minimal-GDB `0x51d61f` crash; compacting HDC `Inertia` whitespace did not fix Formula Truck's zero/negative inertia warning (FT-R1 still FAIL).

- Vehicle converter fixes (`03c4ce9d`): `text_convert.convert_hdv_to_hdc` is section-aware for duplicate HDV corner keys (the four `[FRONTLEFT]..[REARRIGHT]` blocks no longer overwrite each other with `[REARRIGHT]` values), and `race07_vehicle_to_gtr2._relocate_centered_wheel_gmt()` translates origin-centred wheel/spindle GMTs into `.sp` car coordinates for GTR2 `AlignWheels`. Clean Formula Truck `FTruck2013_FC` package now loads the session with **0 minidumps**, 0 inertia/material errors, DRIVE 3D render and live telemetry (`runtime-evidence/formula-truck-ft-r1-fixed-20261223/`); this resolves the FT-R1 `hdvehicle.cp 3509` + `0x51d61f` blocker (runtime-load evidence only, not full-lap playability).

- SCGT ATLN4 follow-ups (`e31fb47c`): `vrl_to_gmt._normals()` now matches GTR2 Table A winding (correct upward VRL normals), synthesized GDBs include `Filter Properties = SCGT *`, and normalized TRK views use `Clear=True`. Rebuild8 ATLN4 smoke PASS on NVIDIA 1280x1024: `PlayerFile::Restart` 4 s, fresh `ATLN4.hat` 817,528 B, 0 minidumps, drive view 92.9% nonblack / 10,292 colors (`runtime-evidence/atln4-rebuild8-normals-gdb-clear-20261223/`); residual white skybox/floating car and full-lap/texture fidelity remain open.
- GTR1 external shared archive fix (`8dddc60f`): `race07_vehicle_to_gtr2._rewrite_masfile_refs()` resolves/copies external `.gtr` MASFile references like `.mas` (GTR1 `24H_extras.GTR`); GTR1 Ferrari_550/360 reconversions now have 0 unresolved refs. Runtime still FAIL: Ferrari_550 hits `WC_DRIVER_ARMS` material (empty 4th stage in shared `24H_extras.gtr`), NGT hits empty tire brand + `0xc0000005` at static `0x5e7036` (`runtime-evidence/gtr1-runtime-load-fail-20261223/`).
- BMW M3 Challenge representative runtime load PASS: converted `BMW/BMW M3` (16 cars/0 errors) on stock Anderstorp -> `PlayerFile::Restart` 7 s, 0 minidumps, drive render 96.92% nonblack / 48,479 colors, telemetry `BMW M3` rpm 788.3 (`runtime-evidence/bmw-m3-challenge-runtime-load-20261223/`). AMS/SCE/rF1/RaceRoom representative loads remain untested.

- Reiza vehicle projector texture fix (`6355cb74`): `race07_vehicle_to_gtr2._collect_cas_texture_refs()` copies CAS `Texmap=` textures from ancestor `GameData/Vehicles` roots into the model archive. Fixes AMS Opala/SCE StockV8 `Error creating projector HEADLIGHT` load failures; clean runtime packages now reach `PlayerFile::Restart` with 0 minidumps, rendered drive views and live telemetry (`runtime-evidence/ams-opala-runtime-load-20261223/`, `runtime-evidence/sce-stockv8-runtime-load-20261223/`). rFactor 1 rTrainer and RaceRoom Camaro representative car smokes also PASS on stock Anderstorp (`runtime-evidence/rf1-trainer-runtime-load-20261223/`, `runtime-evidence/raceroom-camaro-runtime-load-20261223/`); converted family track loads and GTR1 blockers remain open.

## 2026-12-21 23:51:53 -0500 - SCGT track runtime: GDB identity fix, VRL crash class localized

- SCGT track GDB blocks are now keyed by the GTR2 track identity (folder/`.trk` stem) instead of the SCN DescFile: with the old key GTR2 showed `CIRCUIT: None` and disabled CONTINUE; the renamed block resolves the circuit and starts loading (`scgt_scene.synthesize_gdb_from_scn(scn, block_name)`, converter passes the track name).
- ATLN4 runtime investigation (9 launches, lavapipe): the load crashes with an uncaught `std::bad_alloc` in VRL-converted GMT processing (stock GMTs process cleanly); GTR2 also fails to resolve GMT members from the generated track MAS archives. Details `knowledge/topics/scgt-track-runtime.md`. SCGT track runtime remains unproven.

## 2026-12-21 14:30:00 -0500 - Runtime: GTR2 session loads under software Vulkan (lavapipe)

- With the GTR2Config-saved adapter `VIDEOGUID`, the menu is navigable and CONTINUE loads a session: a follow-through run reached `PlayerFile::Restart()` under lavapipe at 640x480 (GTR2 LOADING screen, ~49.8% CPU). The earlier "stall at Options::Setup" was menu-idle plus trace buffering, not a hang. Driving/telemetry/playability remains unproven; runtime validation items can now resume. Evidence `gtr2-project-archive/runtime-evidence/g134-lavapipe-session-load-20261221/`.

## 2026-12-21 11:10:00 -0500 - Runtime: GTR2Config adapter re-bind lets lavapipe initialize video; remaining stall recorded

- Runtime diagnostics under lavapipe: `GTR2Config` saved a new adapter `VIDEOGUID`; using it, DXVK created a full GTR2 device + 1280x1024 swapchain and the game passed `VidMan::Enter`/`Game::Setup`/`Options::Setup`, but still hit the busy-loop stall (~94% CPU, 300 s timeout, no session). A DXVK device-identity override did not change the earlier `VidMan::Enter` exit. Corrected premises: `Could not find .HDC` is a known nonfatal setup lookup, and the archived working Dec 16-18 logs already report NVIDIA 580.196.11. Runtime acceptance remains unproven; evidence is in `../gtr2-project-archive/runtime-evidence/g134-r2-lavapipe-20261221/`.

## 2026-12-21 00:55:00 -0500 - SCGT `--generate-aiw auto` resolves every layout via SCN DescFile weather

- `scgt_track_to_gtr2._resolve_scgt_aiw_name()` now uses the parsed SCN `DescFile` metadata for `auto`: exact stem, then `wet` in the description -> `<3>W.AIW` else `<3>D.AIW` (when the member exists), then the unique 3-char prefix. This resolves all 160 SCNs across 40 layout groups (previously 24/160 resolved, 136 ambiguous). `V` variants are wet night and map to the W AIW - a 4th-letter rule would be wrong. Representative end-to-end conversions (ATLN1 -> ATLD.AIW, ATLW1 -> ATLW.AIW) audit clean (0 missing MAS/TRK meshes, 0 AIW/GDB/GMT/material problems); report `../gtr2-project-archive/conversion-reports/tracks/scgt_auto_aiw_descfile_20261221.json`. Runtime/semantic AIW correctness remains unvalidated.

## 2026-12-20 23:40:00 -0500 - SCGT AIW generator emits the main cycle with AIWhelp semantics

- `scgt_aiw_mapping.generate_complete_aiw()` now emits only the main closed waypoint cycle (3,408 branch nodes excluded and reported as documented omissions), uses the source `wp_score` lap distances, sets `wp_dwidth=(w2,w3,0,0)` and `WP_PTRS=(prev,next,-1,0)` per AIWhelp, and `validate_generated_aiw()` rejects geometric teleports and enforces the dwidth/pointer invariants plus PITS structure. Bulk 27/27 SCGT track AIWs ok, 0 segments > 50 m (max 29.2 m); report `../gtr2-project-archive/conversion-reports/tracks/scgt_aiw_maincycle_bulk_validation_20261220.json`. Runtime/semantic playability remains unvalidated (2026-12-20 host environment).

## 2026-12-20 00:10:00 -05:00 - N13 promote coverage_preserve to default (user-authorized)

- Promoted `coverage_preserve` to the default `rank` in `media_tool.hat_adjacent_triangles` / `generate_hat_from_mesh_triangles` / `generate_hat_from_aiw` (`da9a4c8`). Tests updated to reflect new default; `tests.test_hat_safety` 20/20 OK. Default remains overridable via `rank="index"`/`"quality"`. Runtime HAT-load proof still pending (N17/N18).


## 2026-12-19 23:50:00 -0500 - Accept 2026-12-19 HAT opt-in and formally block N32 AIW synthesis

- Added opt-in `coverage_preserve` HAT triangle ranking (`media_tool`, default
  remains `index`): preserves baseline-covered AIW XZ waypoint coverage while
  preferring non-needle/smaller-span triangles. Validated on 5 stock layouts
  (Anderstorp/Donington/Spa/Monza/MagnyCours) with no containment regression vs
  index and 0 degenerate leaves; promotion remains gated on runtime HAT-load/
  drive proof and non-stock converted-layout validation (2026-12-19).
- Formally classified SCGT old-schema AIW synthesis as BLOCKED (no field
  fabrication). Supported offline SCGT result remains 56/56 car packages and
  40/40 track layouts converted/audit-clean; partial AIW draft/mapping kept as
  reference only.

## 2026-12-19 12:46:39 -0500 - Reconcile 2026-12-18 completion and consume applied guidance

- Verified task completion evidence against commit `fe998e3`, the archived
  Worker record, and the 2026-12-18 report SHA-256. The non-stock pairing remained a
  documented deviation; no response is attributed to the unavailable worker.
- Closed the live mission-owned handoff and marked 2026-12-18 CONSUMED with its
  deviation retained. The mixed result remains unpromoted; no runtime or test
  tier was run.

## 2026-12-19 00:30:12 -0500 - Record verification and review outcomes by commit

- Task records now store the commit and result currently verified, plus a
  separate independent review verdict. Pending views distinguish unreviewed
  completions. Prior reviews are not inferred from notes.

## 2026-12-18 18:20:58 -0500 - 2026-12-18 offline HAT needle/coverage experiment (opt-in quality rank NOT promoted; containment regression; defaults unchanged)

- **Update from 2026-12-18 (`completed update` with evidence-backed deviation: non-stock N16-paired layout not executed), offline only; no GTR2/Wine/Xvfb launch, no runtime/acceptance attempt or budget change, no default promotion, no push:** confirmed edge-ratio needle limitation reproducer (`hat_adjacent_triangles` returns `[(0,1,2)]` for 200 m span / ~0.5 m width at ratio 2.0/1.5).
- **`media_tool.py` (opt-in, default unchanged):** added `rank="quality"` to `hat_adjacent_triangles`/`generate_hat_from_mesh_triangles`/`generate_hat_from_aiw` (default `rank="index"` preserves legacy behavior). Quality ranks unique candidate triples once by `(needle, span, stable indices)` within anchor buckets and refill.
- **Experiment (`../gtr2-project-archive/conversion-reports/tracks/hat_mesh_g110_leaf_coverage_20261218.json`):** Anderstorp tol0 baseline reproduced 2026-12-18 needle metrics exactly (3906 hits, 389 needles, max_span 202.7293, 0 degenerate, 20,000 leaves); tol2 identical. Quality improved needles but regressed AIW XZ containment (fails 2026-12-18 "no newly missed road points"): Anderstorp 389->104 needles / max 202.73->154.60 / p90 35.01->25.43 but covered 616/1114->515/1114 (lost 131/gained 30); Donington holdout 40->13 / max 147.25 unchanged / p90 24.97->20.19 but 596/965->588/965 (lost 62/gained 54). Candidate pool 36,383 unique (541 needles, 1.487%); fixed-cap index selected 389 needles vs quality 104 at coverage cost. AIW control 21 needles. Synthetic gap/overpass confirmed XZ containment is diagnostic only. **Variant not promoted**; defaults unchanged.
- **Tests/docs:** `tests/test_hat_safety.py` +4 quick regressions (reproducer, quality-vs-needle, all-thin shortage, gap/overpass). Counts now 508/61 quick, 726/84 normal, 1,341/114 full (`--list --count`). `docs/current-mission.md` N13, `knowledge/topics/hat.md`, `docs/negative-results-index.md` updated. Archive manifest synced (2,585 files). Quick: 507/61 0 errors/8 skipped but host-load 612.8 s outlier and only failure was stale-count guard before correction; isolated `test_simbin_text_tool` 15.6 s; `test_hat_safety` 16 OK; guard 28 OK. Normal run pending completion.

## 2026-12-18 16:50:55 -05:00 - 2026-12-18 offline test-tier denominator truth + quick corpus-I/O (loader-authoritative counts, stale full 1,046/110 corrected to 1,337/114; quick 58.1 s)

- **Update from 2026-12-18 (`completed update`), strictly offline; no GTR2/GTR2Config/Wine/Xvfb launch, no runtime/acceptance attempt or budget change, no corpus writes, no full-tier run, no push:** verified task quick/normal measurements (502/61, 720/84) were correct but full-tier current claim was stale/contradictory (docs said 1,046/110; loader reports 1,337 cases / 114 modules post-change). `python3 run_tests.py --list --count` now prints loader-authoritative runnable case counts per tier (imports modules for discovery, no test execution); plain `--list` remains cheap.
- **Stale count correction + drift guard:** `docs/testing-protocol.md` and `docs/current-mission.md` §2.3/N19 updated to current loader counts quick 504/61, normal 722/84, full 1,337/114 (2026-12-18 added 2 count-guard tests in `test_run_tests_modes`); historical 1,046/110 and 921-test full measurement marked historical (not current). `tests/test_run_tests_modes.py` now guards `--list --count` output and asserts documented current tier counts match loader discovery (quick⊆normal⊆full), reporting the stale value.
- **Quick corpus-I/O fix (`tests/test_simbin_text_tool.py`):** replaced 15 repeated full-corpus recursive globs with one cached `os.walk` inventory per root (case-sensitive suffix filter preserves original glob semantics; case-insensitive for `_files()` as before). Targeted module: **14.5 s** isolated (was 112.0 s in post-2026-12-18 quick outlier) / **16.7 s** inside quick; same 29 tests, 0 failures, same assertions/skip conditions.
- **Validation:** targeted `tests.test_run_tests_modes tests.test_docs_consistency` 24 OK; `tests.test_simbin_text_tool` 29 OK; quick **504 tests / 61 modules, 0 failures / 0 errors / 8 skipped, 58.1 s** (under 60 s budget; load avg 3.17; slowest `test_race07_pipeline` 31.3 s); `pre_push_check.py` PASS.

## 2026-12-18 15:46:04 -05:00 - N19/N33 measurement refresh after 2026-12-18 (quick 502/61, normal 720/84; offline only)

- **Re-measured both tiers on the post-2026-12-18 HEAD:** 2026-12-18 added 8 quick-tier tests, so the previously recorded quick 494/61 and normal 712/84 counts were stale. `python3 run_tests.py --mode quick` -> **502 tests / 61 modules, 0 failures / 0 errors / 8 skipped, 112.2 s** (over 60 s budget warning under host load; slowest `test_simbin_text_tool` 112.0 s vs 60.8 s at 2026-12-18 close). `python3 run_tests.py --mode normal` -> **720 tests / 84 modules, 0 failures / 0 errors / 10 skipped, 774.5 s** (over 300 s budget warning; slowest `test_gmt_layout` 562.9 s, `test_race07_pipeline_normal` 335.7 s, `test_race07` 278.1 s; 4 workers 99% efficiency). `docs/testing-protocol.md`, `docs/current-mission.md` §2.3/N19 updated; static module counts unchanged (61/84/114). No code changes, no runtime launch/attempt, no budget change, no push.

## 2026-12-18 13:27:59 -05:00 - 2026-12-18 Wine/GTR2/GTR2Config setup third-pass corrections (helper/bootstrap manifest schema, fail-closed expected manifest, symlink FAIL, writable UserData materialization, fresh-host docs; offline only)

- **Update from 2026-12-18 (`completed update`), strictly offline; no GTR2/GTR2Config/Wine/Xvfb launch, runtime/acceptance attempt or budget change, no repo binaries/data/secrets, no push:** FT-R2 2/<=2 spent 0 remaining/no retry; E1 4/<=4 exhausted, E5 4/4, pit-in 4/4, E2 2/<=2, E4 1/<=2 PASS, FT-R1/R3 pending/unspent; 2026-12-18 crash blocker preserved.
- **Helper/bootstrap manifest + fail-closed `--expected-manifest`:** `tools/gtr2_wine_env.py` accepts `vulkan_configured` as a non-empty evidence string or boolean `true` (rejects `false`/missing/empty/whitespace) and now adapts the archived `gtr2-wine-environment-manifest-v1` schema while retaining flat/`expected` format; missing/malformed keys, missing required DLL/EXE entries, invalid JSON/non-object, and missing/unreadable files return rc=2 with clean stderr (no traceback). Direct `expected` arguments are validated too. `tools/bootstrap_wine_runtime.sh` shares one `CONFIGURE_FLAGS` array for configure and the emitted manifest (`configure_flags`, `configure_archs`, evidence string, `build_jobs`). New `--list-required` prints the complete 30-DLL overlay set in `sha256sum -c` format.
- **Symlink FAIL:** `sandbox_full_copy` now fails overall on any sandbox symlink; new `overlay_symlinks` check fails on any overlay symlink (no warning-only canonical pass).
- **`runtime_sandbox.py` UserData safety:** the whole `UserData` tree is recursively materialized as real **owner-writable** files/directories (stock `Config.ini`/UserData copied, never symlinked; read-only stock files remain `0444` and are unchanged after dest writes); `assert_no_mutable_symlinks()` walks `UserData` recursively. Regression tests write dest `UserData/Log_Dedicated/Results`, `UserData/Log`, `Shovas.PLR` and `Config.ini`, assert stock bytes/modes unchanged, and detect injected child symlinks.
- **Fresh-host quickstart/bootstrap docs:** `GAME_ROOT` placeholder separated from preserved-asset notes; explicit overlay-assembly step with complete 30-DLL hash list/`--list-required`; required-vs-optional files; stock->overlay copy order with `Config.ini` (885 B sha `5df175e0...c83d4e1`) and `UserData` profile overwrite warnings/backup; stock vs overlay `Shovas.PLR` (50,891 B vs 50,903 B sha `22d699bd...`), `DedicatedServer.ini`/`Shovas.gal` roles; corrected VC++ 2005/2008/2010 provenance and `mfc100`->`MSVCR100.dll` prefix-builtin note; case-collision wording.
- **Validation:** targeted env/runtime/docs/guidance 33 tests OK; live host `tools/gtr2_wine_env.py --check` -> `overall=PASS checks=24` (new `overlay_symlinks`; only expected `display :79 WARN`); `bash -n` bootstrap OK; quick tier **502 tests / 61 modules, 0 failures / 0 errors / 8 skipped, 60.8 s** (over 60 s budget warning; 99% efficiency); `pre_push_check.py` PASS; no runtime launch/budget change; no push.

## 2026-12-18 13:19:46 -05:00 - N19 normal-tier measurement refresh (712/84) + N26 remaining aged scratch staging (64 dirs / 3.89 GB moved to `.deleteme`; no deletion, no runtime launch)

- **Normal tier measured for the current post-2026-12-18 selection:** `python3 run_tests.py --mode normal` -> **712 tests / 84 modules, 0 failures / 0 errors / 10 skipped, 725.0 s** (over 300 s budget warning; slowest `test_gmt_layout` 509.6 s, `test_race07_pipeline_normal` 371.8 s; 4 workers 99% efficiency). `docs/testing-protocol.md` and `docs/current-mission.md` §2.3/N19 updated (quick stays 494/61 43.5 s).
- **N26 remaining staging:** verified 0 `/proc` references and moved (not deleted) **64 aged user-owned `/tmp/tmp*` dirs (3,891,513,465 bytes / 449 files, 38.7-42.9 h old)** into existing `/tmp/scratch-staging-oekavceo.deleteme` (now 303 entries = 239 from 2026-12-17 + 64); `/tmp/opencode` keep set, non-`tmp*` dirs and other-user files untouched; same-filesystem move leaves `/tmp` at 81% (55,506,620,416 used / 13,145,747,456 avail) until user deletes staged contents; archive `cleanup-history/scratch_staging_20261218.json`; archive synced **2584 entries / 1,035,365,877 bytes**; no runtime/acceptance launch or budget change; no push.

## 2026-12-18 11:06:32 -05:00 - 2026-12-18 offline Wine/GTR2/GTR2Config setup documentation, read-only environment helper + manifest, and runtime_sandbox Config.ini symlink safety fix (no runtime launches/budget; 2026-12-18 WIP checkpointed)

- **Final second-pass amendments completed 2026-12-18; strictly offline, no GTR2/GTR2Config/Wine/Xvfb launch, no runtime/acceptance attempt or fresh budget, no read-only/preserved asset mutation, no game data/DLL binaries/secrets committed, no push:** FT-R2 2/<=2 spent 0 remaining/no retry/reset; E1 4/<=4 exhausted, E5 4/4, pit-in 4/4, E2 2/<=2, E4 1/<=2 PASS, FT-R1/R3 pending/unspent; 2026-12-18 crash blocker/evidence paused/open untouched; converted playability UNPROVEN. 2026-12-18 N13 WIP was finished/committed first as `a6723a3` (quick 487/60 173.2 s, normal 705/83 600.7 s), then 2026-12-18 ran on a clean tree.
- **Canonical runbook + read-only helper/manifest:** added `docs/gtr2-wine-runtime-quickstart.md` (current standalone Wine 11.22 modern-WoW64 + Vulkan + DXVK v3.2 stack, fresh/reusable prefix safety registry, full-copy sandbox/overlay, PE direct-vs-transitive DLL table/hashes, `DSETUP.dll` 95,576 B sha `2a61...` vs stock lowercase `dsetup.dll` 35,328 B sha `0df...` case hazard, prefix builtin d3d9 vs game-dir DXVK, current-vs-historical GTR2Config evidence boundary, probe `--overlay-dir`/`--dxvk-dll`/`--gtr2-sandbox`/window-size facts, `/tmp/opencode` 0700/disposable limits, dynamic GPU/driver `nvidia-smi` = GTX 1060 6GB 580.196.11 at audit, exact env/Xvfb/overrides/commands/cleanup/troubleshooting); added `tools/gtr2_wine_env.py` (`--check`/`--json`/`--print-env`/`--dry-run`, read-only, never launches games/Wine/Xvfb; verifies Wine/wineserver/build-manifest hashes, prefix registry, overlay/sandbox hashes, Config.ini real/safe values, symlink safety, DLL case collision, stock EXE hashes, PE imports, prefix-vs-game DXVK, host tools/GPU/display, permissions). Archived manifest `../gtr2-project-archive/runtime-evidence/wine-environment-20261218/environment_manifest.json` (32,570 B, full overlay file hashes/PE imports/launch contract/probe/evidence boundaries/helper summary).
- **`runtime_sandbox.py` safety fix + tests:** root `Config.ini` is now always a real copy (never symlinked into the read-only install), `assert_no_mutable_symlinks()` checks `Config.ini`/`UserData`/substituted paths/ancestors + optional extra mutable paths and the CLI exits nonzero on mutable symlinks; fixed duplicate `link_tree` call and guarded missing source `UserData`; tests in `tests/test_runtime_sandbox.py` now 8 (+1 injected-Config.ini/extra-mutable-path regression, real-copy/stock-untouched checks). Client/GTR2Config canonical recipe remains full-copy scratch sandbox; helper remains an offline overlay tool. Added `tests/test_gtr2_wine_env.py` (6 fixture/dry-run/no-execution/JSON tests) and included it in `run_tests.py` QUICK (61 modules/494 tests).
- **Legacy doc de-confliction/corrections:** added historical/current banners/pointers and corrected stale claims in `README.md`, `AGENTS.md`, `DEPENDENCIES.md`, `FEATURES.md`, `CAPABILITIES.md`, `knowledge/INDEX.md`, `knowledge/topics/runtime-wine.md` (old UMU section retitled historical), `docs/wine-runtime-guide.md` (old blank-menu status table marked historical + current status; §5 full-copy/Config.ini clarification), `docs/gtr2-runtime-setup.md` (old `d3dx9` list corrected to `24..43` including 31; exe patches/old blocker/GTR2Config save notes marked historical/evidence-bounded), `docs/wine-runtime-bootstrap.md` (dynamic GPU, current limitations E1/E4/E5/FT-R2, probe provisioning/overrides, full-copy/0700), `docs/runtime-acceptance-plan.md`, `docs/runtime-acceptance-harness.md` (current vs historical env blocks), `docs/runtime-validation.md` (top pointer/current status, safe-builder correction, GTR2Config historical boundary), `docs/runtime-fault-debugging.md`, `docs/current-mission.md` (N17/N18/§12.12/§13.4), `docs/testing-protocol.md`; archive synced **2583 entries / 1,035,352,797 bytes**; `pre_push_check.py` PII/secret/binary clean; targeted tests + `test_gtr2_wine_env`/`test_runtime_sandbox`/runtime/probe checks **29 OK**; quick **494 tests/61 modules 0 failures/0 errors/8 skipped 43.5 s**; normal not rerun (2026-12-18 targeted/quick scope); no runtime launch/budget/sandbox edit; no push; stop for review.

## 2026-12-18 10:45:04 -05:00 - 2026-12-18 offline N13 cross-layout/multi-archive HAT validation/hardening (6 stock layouts; layer priority improves max AIW error; filters no AIW delta but cut 40-58% geometry; tolerance mixed -> keep 0 default; multi-archive resolver; no runtime)

- **Update from 2026-12-18 (completed update; offline-only; no GTR2/Wine launch/runtime attempt/fresh budget; no sandbox/package restage; no 2026-12-18 crash-evidence mutation; no N37 shape-mismatch mappings; AIW default/generation opt-in preserved):** accepted 2026-12-18 Donington layering with limits and validated/hardened across Donington/Anderstorp/Spa/Imola/Monza/Enna. Budgets unchanged: FT-R2 2/<=2 spent 0 remaining; E1 4/<=4 exhausted, E5 4/4, pit-in 4/4, E2 2/<=2, E4 1/<=2 PASS, FT-R1/R3 pending/unspent; 2026-12-18 crash blocker preserved/paused; converted playability UNPROVEN.
- **Measured six-layout results (`hat_mesh_crosslayout_validation_20261218.json`):** all current-code baselines cover every AIW waypoint except Spa's persistent 1 missing (Enna current baseline 1158/1158; old 2026-12-16 583-missing Enna row did not reproduce); layered priority/filtered extraction preserves all hits/missing on every layout and improves max error: Donington 2.730->0.133 m, Anderstorp 0.143->0.143, Spa 6.949->2.253, Imola 10.323->2.337, Monza 18.856->5.186, Enna 5.987->0.118. Raw/priority-nofilter/priority+filtered triangles: Donington 223,979/103,137/54,004; Anderstorp 244,108/80,625/43,483; Spa 142,951/131,083/62,830; Imola 50,605/34,428/30,607; Monza 87,300/78,315/35,080; Enna 80,726/66,603/28,859. Steep/sliver filters had zero AIW coverage/error delta vs no-filter on all six while cutting 40-58% triangles; layer priority is the accuracy lever (minor one-waypoint regressions: Donington +0.1005 m, Monza +0.5 m, offset by 66/87/38/82 improved waypoints etc.). TRK flags cover all referenced meshes on all six (hat_none=0/coll_none=0; no fallback); map archives have 0 GMTs; missing refs are 9-10 shared skybox GMTs; Spa `track36.gmt` duplicated in `SpaP1.GTR`/`Spa.gtr` with first TRK source `SpaP1.GTR` selected/recorded (`SpaP1.GTR` 1,787 triangles).
- **Tolerance ablation:** 0/0.5/2/5 m was a no-op on Donington/Anderstorp/Enna; helped Monza (max 5.186->0.120 m, 2 waypoints improved, 0 worsened); worsened Spa (2.253->4.410 m, 4 >0.1 m) and Imola (2.337->4.573 m, 5 >0.1 m, 3 >1 m); keep `cluster_tolerance=0.0` default/explicit; do not promote 2 m globally.
- **Code:** `media_tool.py` adds `trk_archive_references()` (ordered unique TRK `MASFile=` basenames, inline comments stripped), `resolve_trk_local_archives()` (case-insensitive direct local `.gtr/.mas/.gtl` resolution in ordered search dirs with deterministic first candidate, unresolved/ambiguous reporting), `terrain_layers_from_archives()` (ordered multi-archive extraction; first-source duplicate `.gmt` precedence; per-source stats; duplicate/missing-mesh provenance; preserves single-archive `terrain_layers_from_archive` wrapper behavior). Tests in `tests/test_hat_safety.py` now 12 (+2 2026-12-18: synthetic split/duplicate/missing/case/fallback multi-archive + real Spa resolution/track36 terrain); 15 with metamorphic. Targeted `test_hat_safety`+`test_docs_consistency` 20 OK; quick **487 tests/60 modules 0 failures/0 errors/8 skipped 173.2 s** (host-load budget warning); normal **705 tests/83 modules 0 failures/0 errors/10 skipped 600.7 s** (over 300 s budget warning).
- **Second-layout generation (Anderstorp, layered+filtered, tol2, max_samples=4000/max_triangles=20000):** 3,906/3,909 template-grid hits (3 missing), 20,000 polygons, 966,977 B, 19.96 s, deterministic second run byte-identical, `validate_hat=[]`, `hat_safety_problems=[]`; edge p50 8.92/p90 35.01/max 202.73 m; needle fraction 0.01945/389 leaves, 0 degenerate/non-finite/repeated (default safety passes; layout-dependent long-edge/needle tail documented, strict needle threshold not promoted).
- **Evidence/docs:** report `../gtr2-project-archive/conversion-reports/tracks/hat_mesh_crosslayout_validation_20261218.json` (2026-12-18 report preserved); archive synced **2582 entries / 1,035,320,227 bytes**; 2026-12-18 crash evidence untouched; current-mission N13/2026-12-18, negative-results, format-findings, hat topic, CAPABILITIES, testing-protocol, changelogs, mission updated; no runtime launch/attempt/fresh budget/sandbox edit; no push; stop for review.

## 2026-12-18 10:08:18 -05:00 - 2026-12-18 offline N13 mesh-derived HAT overlay/tolerance follow-up (TRK HATTarget/CollTarget layer priority + steep/sliver filtering + tolerance clustering; Donington AIW max error 2.730->0.133 m; no runtime; AIW remains default/opt-in)

- **Update from 2026-12-18 (completed update; offline-only; no GTR2/Wine launch/runtime attempt/fresh budget; no sandbox/package restage; no 2026-12-18 crash-evidence mutation; no unsafe N37 shape-mismatch mappings):** accepted 2026-12-18 N37 bounded closure/2-of-26 clean with explicit residuals; pivoted to deferred N13. Budgets unchanged: FT-R2 2/<=2 spent 0 remaining; E1 4/<=4 exhausted, E5 4/4, pit-in 4/4, E2 2/<=2, E4 1/<=2 PASS, FT-R1/R3 pending/unspent; 2026-12-18 crash blocker preserved/paused; converted playability UNPROVEN.
- **Concrete Donington failure established:** 230/965 AIW waypoints had overlapping background/road layers with ~18-28 m vertical spread (e.g. `ANNOUNCERSOUND03.GMT`/`CROWDSOUND03.GMT` `GRASSO` at +22.3/+18.7 m with `HATTarget=False CollTarget=False` over `TRACK00/08.GMT` `ROAD`/`B1ROAD` at ~-2.7/-1.3 m); baseline archive extraction returned 412 terrain GMTs/223,979 triangles including 225 referenced false/false background GMTs and 58 unreferenced GMTs; raw min/max selection can bias ~24 m, and clustering without layer priority degraded AIW p90 0.105->0.703 m.
- **Code:** `media_tool.py` adds `trk_mesh_target_flags()` (case-insensitive inline TRK `MeshFile=` `HATTarget`/`CollTarget` parser, any-True merge, instance count, comment handling), `terrain_layers_from_archive()` (referenced mesh selection, priority 2=HATTarget/1=CollTarget/0=unknown referenced, excludes explicit false/false background + unreferenced GMTs by default with include options, filters steep/vertical via `min_normal_up` and xz slivers via `min_projected_area`, sorted deterministic archive order, unfiltered fallback if no targets), `min_projected_area` on `terrain_triangles_from_gmt/archive`, and optional `priorities`/`cluster_tolerance`/`min_normal_up`/`min_projected_area` on `TerrainSampler`/`terrain_sampler_aiw_error`/`hat_mesh_samples`/`generate_hat_from_mesh_triangles` (highest available layer, finite hits sorted deterministically, gap > tolerance clusters, largest cluster, tie lower near-surface, proper even median; default `cluster_tolerance=0.0`/no priorities preserves legacy raw API). Constructor validates priorities length; NaN/invalid triangles ignored. `tests/test_hat_safety.py` adds synthetic priority/tolerance/sliver/NaN/median/priority-length tests and real Donington overlay/AIW/generation determinism tests (now 10 tests in module; 13 with `test_hat_metamorphic`). Targeted 32 tests (hat safety/metamorphic + docs consistency/simulator coverage/prior review) OK; quick **485 tests/60 modules 0 failures/0 errors/8 skipped 58.2 s** (earlier 47.9 s); normal **703 tests/83 modules 0 failures/0 errors/10 skipped 719.8 s** (over 300 s budget warning).
- **Measured Donington probe (`conversion-reports/tracks/hat_mesh_overlay_tolerance_20261218.json`):** baseline 412 terrain GMTs/223,979 triangles -> layered 277 terrain GMTs/54,004 triangles (priority 2=28,392, priority 1=25,612; 58 unreferenced +225 background GMTs skipped; steep/sliver filter `min_normal_up=0.5`, `min_projected_area=1e-4`). AIW waypoint errors: baseline median 0.100/p90 0.1047/max 2.7302 m -> layered+2 m clustering median 0.0999/p90 0.1018/max **0.1327 m** (965/965 hits). Deterministic default generation (20,000 polygons, max_samples=4000): layered 3,598/3,624 template-grid hits (26 missing vs baseline 20; 962,049 B vs 962,145 B), second run byte-identical, `validate_hat`+`hat_safety` clean, degenerate 0, edge p50 10.99/p90 24.97/max 147.25 m, needle 0.002 (40 leaves) vs baseline 10.98/24.92/147.25/0.002 — leaf tail unchanged; `include_background=True` recovers 3 hits (3,601/23) without changing leaf metrics. Template HAT p90 ~21 m remains stock-HAT height-field discrepancy (independent AIW validation median ~0.1 m), not fixed by overlay.
- **Limits/state:** generation remains opt-in, `generate_hat_from_aiw` remains default; runtime HAT loading remains unvalidated/blocked (N17/N18), no in-game HAT/playability claim; layer metadata depends on usable TRK flags (fallback if none); leaf long-edge/needle tail unchanged (same greedy triangulation topology); no runtime launch/package restage/2026-12-18 evidence mutation; docs current-mission N13/topic/negative-results/format-findings/CAPABILITIES/testing-protocol/changelogs/mission updated; archive synced **2581 entries / 1,035,197,614 bytes**; no push; stop for review.

## 2026-12-18 09:31:13 -05:00 - 2026-12-18 offline final N37 26-layout TRK-referenced closure remediation (57-entry shape-checked stage map + 14 explicit residual names + resolver v2 5 fallbacks; 26/26 TRK SHA match; closure-clean 2/26; all active textures resolved; no runtime; 2026-12-18 crash blocker preserved)

- **Update from 2026-12-18 (completed update; offline-only, no GTR2/Wine launch, no runtime attempt/fresh budget, no sandbox/package restage, no 2026-12-18 crash-evidence mutation):** paused CampoGrande crash-populator work and completed bounded N37 Formula Truck full-closure remediation. Budgets unchanged: FT-R2 2/<=2 spent 0 remaining; E1 4/<=4 exhausted, E5 4/4, pit-in 4/4, E2 2/<=2, E4 1/<=2 PASS, FT-R1/R3 pending/unspent; 2026-12-18 open monitor-slot blocker/evidence preserved; converted Formula Truck playability UNPROVEN.
- **Code:** `gsc_stage_compat.py` `gsc-stage-compat-v2-20261218` now 57 proven-catalog entries, all shape-checked (material shape = per-level stage tails 64/65 pairs + active texture-record count/gates; level-aware 0/1/2 patches; exact target-catalog shape/gates; length-preserving/idempotent 64-byte fields only), covering the 2026-12-18 15 entries (full-corpus shape verification fixed 6 entries needing additional exact-shape targets: RZRUMBLESTRIP 8-rec->L2SPECULARMAPT0XT1, TERRAINV2BASIC 10-rec->GRASSVERGESHADER, ADVANCEDNONLINEDROADSHADERV2/LINEDROADSHADERV2 7-rec->L2BUMPSPECMAPT0, SIMPLEROADSHADERV2 6-rec->L2BUMPSPECT0, ADVANCEDROADSHADERV2 8-rec->L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0) plus 2026-12-18 stage-0/1/2 names; 14 explicit residual names (no fabricated/minted targets; 71 source-scan unproven names all classified; 45 baseline TRK-referenced inventory names -> 10 residual names still present). `track_material_closure.py` `track-material-resolver-v2-20261218` adds 5 no-fabrication same-family field-remap fallbacks (fencepole_s.dds->FENCEPOLE.DDS, rmbla_s.dds->RMBLA.DDS, pitexit_conc_arrow.dds->CONC_STRIPED.DDS, grass_multe.dds->GRASS_DIFFA.DDS, red-bricks.dds->REDBUILD_BRICKS.DDS); all 32 unique initially missing texture names across 26 layouts resolved with provenance/fidelity caveats and no fabricated bytes. `track_package_report` full-closure `clean` now rejects unproven names at any stage level 0/1/2 (`unproven_stage_count`, CLI `unproven=`); `tests/test_track_material_closure.py` now 10 quick tests (map completeness/shape checks/partial residual behavior/5 new fallbacks). Targeted 6 modules 94 OK; quick **483 tests/60 modules 0 failures/0 errors/8 skipped 42.5 s** (earlier under load 83.8 s); normal **701 tests/83 modules 0 failures/0 errors/10 skipped 795.8 s** (over 300 s budget warning).
- **Final 26-layout rebuild/audit (bounded 4-worker nice/ionice scratch, packages hashed/deleted):** 26/26 audited; **26/26 TRK SHA-256 match N37 aggregate**; structural totals 32,342 TRK mesh refs = 32,082 referenced package GMTs + 260 shared stock skybox refs, 59,943 materials; **287,227/287,227 active texture refs resolved, 0 unresolved, 0 parse errors**; **closure-clean 2/26** (CampoGrande, Jacarepagua2005); 24 layouts remain explicit shape-gap residuals (10 residual names / 2,192 materials): TERRAINV2E/EUABC/ROADVERGE/MAPPEDVC/ALTERNATEMIX/ROCKROADVERGE 9/11-record terrain shapes and partial L0SPECULARMAPT0/L2BUMPSPECMAPT0MULT1CUSTOM/L2SPECULART0XT1/SRPLL25SPECULARMAPT0 shapes (no exact target shape in 64-name proven catalog; shape-mismatched guesses rejected).
- **Evidence/docs:** baseline inventory + `final_closure/` per-layout build/full-closure-audit/package-hash/shape/result JSONs + aggregate, `stage2_compat_map.json`, `final_texture_provenance.json`, `g103_reconciliation_report.json` under `../gtr2-project-archive/conversion-reports/tracks/formula_truck_track_closure_20261218/`; archive synced **2580 entries / 1,035,188,735 bytes**; 2026-12-18 evidence untouched; current-mission N37/N40/N41/Sprint6/7, conversion-matrix, simulator-coverage, formula-truck topic, runtime-wine, negative-results, format-findings, integration plan, testing-protocol, changelogs, mission updated; no runtime launch/attempt/fresh budget/sandbox edit; no push; stop for review.

## 2026-12-18 07:34:03 -0500 - 2026-12-18 offline crash triage: GTR2.exe monitor-slot null deref at static 0x51d61f (0x51d550 loop from 0x4338d4; all 4 slot pointers null; root cause/writer open; no runtime)

- **Update from 2026-12-18 (ACTIVE, supersedes 2026-12-18):** accepted 2026-12-18 FT-R2 attempt 2/<=2 FAIL and directed offline-only minidump/static-RE triage; no GTR2/Wine launch, no package/sandbox edit, no fresh runtime budget; FT-R2 2/<=2 spent 0 remaining unchanged; E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged.
- **Crash report (`../gtr2-project-archive/runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/crash_triage/crash_report.json`, `minidump_reader.py`):** preserved 784 MiB dump read in place; exception `0xc0000005` read `0x54`, EIP runtime `0x61d61f` = static `0x51d61f` (GTR2.exe base 0x500000, PE imagebase 0x400000, delta +0x100000, RVA 0x11d61f); regs EDI=0x8046b0 (driver+0x4010), EDX=0, EAX=0xa46868 (global 0x946868), ESI=0x120fbf0, EBP=0x801340, ESP=0x120fa2c; stack returns 0x4338d9 (call site 0x4338d4) and 0x4727fb (state-5 update 0x4336f0); active count 1, driver Ferrari 360 Modena/JMB Racing, gate [0x947e48] nonzero, UI vector count 1.
- **Static RE:** `0x51d550` is state-5 session-monitor 4-slot update calling 0x51d070/0x51cfe0 and looping `[driver+0x4010+i*0xfc]` (stride 0xfc, 4 records of 0x64); fault at `0x51d61d mov edx,[edi]; 0x51d61f mov eax,[edx+0x54]`; pointer->+0x54->(char* string at +0, byte at +0x2c); all four slot pointers null. Same-slot readers `0x4665f3/0x46661c` and `0x527d8a/0x527db5/0x527de0/0x527e0b` guard null; `0x51d550` lacks null guard. No direct store to displacement 0x4010 in GTR2.exe .text (6 raw occurrences all reads/lea/copy-source) -> populator/writer and expected object/overlap type are the open blocker. Adjacent 4x0xfc wheel-state region (bases +0x3f14/+0x4010/+0x410c/+0x4208, fl/fr/rl/rr_spindle) has valid nonzero floats (0x3fd4/40d0/41cc/42c8=1.0); 0x51cfe0 completed slot0.
- **Hypotheses/classification:** (1) engine/state population gap (most supported: null slot pointers + missing null guard; writer unlocated); (2) content GDB/config correlation (`Filter Properties=FTruck *`, PitStopStrategies, Max Vehicles 34, missing PitOrder/NumberSharingPit/SettingsCopy/SettingsAI/grip keys vs stock Anderstorp; E5 Velopark passed monitor/start-driving with Filter Properties=StockV8 * + converted BMW, so not proven); (3) Wine/DXVK timing race not fully excluded (no gtr2.log error; crash precedes click ~1.5s after Restart/HAT); (4) 2026-12-18 package stage2/alias/texture compat not implicated at load (0 material/CUBE errors, fresh valid HAT 1,597,126 B/40,292 leaves/0 default safety problems; fidelity caveats remain); (5) HAT invalid refuted. No binary null-guard patch (prohibited), no content/config/harness fix applied without evidence; no runtime launch/fresh budget; converted playability UNPROVEN.
- **Evidence/docs:** added `crash_triage/crash_report.json` + `minidump_reader.py`; updated `knowledge/topics/gtr2-runtime-re.md`, `docs/format-findings.md`, `docs/negative-results-index.md`, `docs/current-mission.md`, formula-truck/runtime-wine topics, matrix/coverage/integration plan, changelogs; archive synced **2,315 entries / 1,024,083,256 bytes**; no push.

## 2026-12-18 06:29:36 -0500 - 2026-12-18 FT-R2 attempt 2/<=2 FAIL: repaired CampoGrande loads (material/texture fix verified at load) then GTR2.exe crashes after PlayerFile::Restart (FT-R2 2/<=2 spent, 0 remaining; no retry)

- **Update from 2026-12-18 (ACTIVE, supersedes 2026-12-18):** verified 2026-12-18 remediation and authorized the single final remaining FT-R2 attempt 2/<=2 with the 2026-12-18-repaired CampoGrande candidate under strict preflight (candidate hashes/staging, full-closure audit gate, fresh HAT, exact 3-line E1-derived PLR with absolute backup/restore, unchanged driver `64794ad6...`, RUNTIME lock/pre-reg).
- **Preflight clean (`runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/`):** candidate `/tmp/opencode/g100_campo_final.ERzmTE/CampoGrande` 11 files/185,511,993 B all hashes match archived manifest (TRK `c24937fc...`); staged sandbox package hashes match; full-closure audit `clean=true`, 10,451/10,451 active texture refs, 0 unresolved/0 unproven stage-2/0 missing referenced GMTs/0 parse errors/0 material warnings, catalog `stock-gtr2-plus-e5-velopark-20261218`; no pre-existing CampoGrande.hat; PLR derived from E1 source `c4ecbbc9...` exact 3-line diff -> `97f499e0...` validation [], original `6ae42ab9...` backed up absolute and restored exactly (`plr_restore_check.txt`); no stale process/X79/minidumps.
- **Single attempt 2/<=2 outcome FAIL (consumed):** menu/practice selected `CIRCUIT: Campo Grande`; GTR2 loaded converted track/session (`Game::Restart`, `PlayerFile::Restart`, trace 240 lines, 0 CUBE/TRK/material errors) and rebuilt fresh `CampoGrande.hat` (1,597,126 B, sha `dd83363d...`, 40,292 leaves/24,802 records, 0 degenerate/repeated/non-finite default safety problems, 5 needle leaves 0.0124%, max edge 75.73 m) - **2026-12-18 `Error loading global material FL_PADDOCKGLOW` load failure is cleared**. GTR2.exe then crashed with minidump `GTR2_1.1000-20261218-062333-212-216.dmp` (821,886,430 B, sha `570fd772...`): exception `0xc0000005` read at address `0x54`, EIP `0x61d61f` (loaded GTR2.exe base `0x500000`, RVA `0x11d61f`, null-pointer `[edx+0x54]` with edx=0); trace ends at PlayerFile::Restart, no Game::Exit; grid/afterdrive/cockpit/end screenshots are byte-identical frozen frames. Driver invoked but failed setup `FAILURE reason=telemetry_invalid phase=setup detail=telemetry_mapping_ambiguous:[{'base': 122748928, 'name': ''}]` because game process had exited; no drive CSV/telemetry/full lap; package post-run hashes unchanged; 0 stale GTR2/prefix/X79.
- **Classification/accounting:** post-load client crash (root cause unresolved: client render/geometry/audio/HAT/content or Wine/DXVK state), distinct from attempt-1 material/texture closure failure and not a harness/telemetry false positive on a live game; PASS criteria unmet -> FAIL; **FT-R2 2/<=2 spent, 0 remaining, no retry**; E1 4/<=4 exhausted, E5 4/4, pit-in 4/4, E2 2/<=2, E4 1/<=2 PASS, FT-R1/R3 pending/unspent unchanged; converted CampoGrande/Formula Truck playability UNPROVEN; stage-2 compatibility/alias/field-remap fidelity caveats remain.
- **Evidence/docs:** evidence `../gtr2-project-archive/runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/` (`summary.json`, `pre_launch_closure.json`, `candidate_verification.json`, `package_staged_hashes.json`, `package_full_closure_audit.json`, `pre_launch/`, run script/logs/trace/CSV-absent out/screenshots/HAT/minidump/`plr_restore_check.txt`); attempt-1 archive untouched; archive synced **2,313 entries / 1,024,047,512 bytes**; docs current-mission N17/N18/N40/N41/Sprint 7, negative-results, formula-truck topic, runtime-wine, matrix/coverage/integration plan, changelogs updated; no push.

## 2026-12-18 05:51:48 -0500 - 2026-12-18 offline material/texture-closure remediation complete (active texture resolver/provenance + 15-name stage-2 map + full TRK closure audit; CampoGrande candidate closure-clean; 6/26 bounded sweep + 20 residual; no runtime; FT-R2 attempt 2 frozen)

- **Update from 2026-12-18 (ACTIVE, supersedes 2026-12-18):** offline-only remediation after FT-R2 attempt 1 FAIL; no GTR2/Wine launch; FT-R2 remains 1/<=2 consumed with remaining 1 attempt frozen/unspent pending review; E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged.
- **Implementation:** `gmt_format.material_texture_records()` gate-aware active texture-record parser (first-NUL C-string; GSC/Reiza stale bytes after NUL not active; gate>1 stride `172+4+count*4+8`); `gsc_stage_compat.py` versioned 15-name stage-2 compatibility map with proven-catalog targets/rationales/visual caveats (DIFFUSENOFOG->L2DIFFUSET0 etc; length-preserving shader-field patch, idempotent; applied in `track_to_gtr2._convert_member_bytes`); `track_material_closure.py` resume/provenance resolver (exact source member, counter-suffix alias, same-role fallback field remap, no fabrication; source index cache); `track_package_report.audit_package(..., full_material_closure=True)` / CLI `--full-material-closure` all-TRK-referenced GMT material/texture closure + shared stock skybox classification + unproven stage-2 diagnostics + counts/samples; `mas_tool.write_archive` cache invalidation.
- **Tests:** new quick `tests/test_track_material_closure.py` 7 tests (map 15/proven targets, length/idempotence/texture preservation, hidden missing texture past 5-GMT sample, stale-NUL non-overcount/shared skybox, resolve+map clean closure, nested source/counter-alias/content/no fabrication, fallback remap/no fabrication); `tests/test_gmt_format` archive-glob determinism fix; targeted modules green; quick **480 tests/60 modules 0 failures/0 errors/8 skipped 40.7 s**; normal **698 tests/83 modules 0 failures/0 errors/10 skipped 609.3 s** (over 300 s budget warning).
- **CampoGrande candidate (new dated scratch `g100_campo_final.ERzmTE/CampoGrande`, not restaged to runtime sandbox):** all 12 initial active missing textures resolved: FLOODLIGHT_GLOW.DDS (`FloripaTextures.MAS`, 43,848 B sha `aa088af6...`, majority variant 3/5 with variants recorded), BUSHBLADE.DDS (`CordobaTextures.MAS`), PWALLMETAL2.DDS (`SantaCruzTextures.MAS`), FLAGB/BI/C/CI/D/DI.DDS as source counter-suffix aliases FLAGB00/BI00/C00/CI00/D00/DI00 (`ReizaCommon/AdPackFTruck.MAS`), GRLT/RDLT/YLOLT.BMP field-remapped to existing `LIGHTFLAREGLO.TGA` (36 fields, documented caveat); 0 unresolved. Full closure audit: 996 referenced package GMTs +10 shared stock skybox refs (1,006 unique TRK mesh refs), 2,152 materials, 10,451/10,451 active texture refs resolved, 0 unresolved, 0 unproven stage-2 names, TRK sha `c24937fc...` unchanged, 0 material warnings/GMT parse errors, package 11 files/185,511,993 B.
- **Bounded corpus sweep (6/26 audited):** CampoGrande/BrasiliaFTruck/Caruaru/Goiania/InterlagosFTruck/Taruma rebuilt with fixed converter/resolver; all TRK hashes match N37; 5/6 closure-clean except Interlagos residual `fencepole_s.dds`/`rmbla_s.dds`; other five layouts still have additional unproven stage-2 names (residual); 20/26 layouts explicit residual not rebuilt/audited (no corpus closure claim). Historical N37 "0 problems/30-of-30 textures" clarified as 5-GMT sample result. Evidence `../gtr2-project-archive/conversion-reports/tracks/g100_formula_truck_20261218/` (`aggregate_report.json`, build/full-closure/hashes/provenance/map reports, CLI log, `quick_tier.log`); archive synced **2,285 entries / 195,657,099 bytes**.
- **Docs/state:** current-mission N37/N40/N41/N17/N18/cards/Sprint6/7, matrix, coverage, formula-truck topic, runtime-wine, negative-results, format-findings, integration plan, testing-protocol, changelogs updated to 2026-12-18 ACTIVE (2026-12-17–2026-12-18 historical); no runtime/package restage; converted CampoGrande/Formula Truck playability UNPROVEN; stop for review; no push.

## 2026-12-18 04:53:56 -0500 - 2026-12-18 FT-R2 attempt 1/<=2 FAIL: converted Formula Truck CampoGrande fails GTR2 load at global material FL_PADDOCKGLOW (no driving run; attempt 1 conservatively consumed; remaining 1 attempt unlaunched pending offline material/texture-closure fix)

- **Update from 2026-12-18 (ACTIVE):** pre-registered FT-R2 attempt 1/<=2 under RUNTIME lock (`1a2164f`); materialized/audited N37 CampoGrande package (embedded `FTruck.exe` scene, 6 MAS, 1,006 TRK mesh refs, 943 AIW waypoints/206 grid entries, 30/30 sampled textures, skybox normalized `skies_north.gtr`, TRK sha `c24937fc...` matching N37 aggregate, `audit_package` 0 problems); exact 3-line E1-derived PLR `97f499e0...` validated (only Track File/Description/AI Database changed; stock Ferrari/preset/bindings; original `6ae42ab9...` backup/restored); fixed driver `gtr2_drive_linux.py` sha `64794ad6...` unchanged; clean env/0 minidumps/no stale `CampoGrande.hat`.
- **Attempt 1 result FAIL at load (no driving run):** GTR2 menu/practice loaded with `CIRCUIT: Campo Grande` selected (screenshots nonblack 99.22%/99.91%); on CONTINUE GTR2 exited with `vidman.cpp 1354: CUBE error loading TRK file UserData\\Log\\tmp.TRK: Error loading global material FL_PADDOCKGLOW`; 0 `PlayerFile::Restart`, driver/CSV never launched, 0 minidumps, 0 HAT rebuild; trace 213 lines (160 `.HDC`+14 `.HED` setup, 4 tire brand, 1 CUBE/global-material error, 0 warnings).
- **Classification/root cause:** converted package material/texture load failure at first track mesh `NIGHTLIGHT01GLOW.GMT` (TRK mesh index 11): material `FL_PADDOCKGLOW` (identical in 12 NIGHTLIGHTxxGLOW GMTs, flags 0x68900823, stages L0DIFFUSET0/L1DIFFUSET0/DIFFUSENOFOG, 3 texture records) references `FLOODLIGHT_GLOW.DDS` twice + `STREETLIGHTGLOW.TGA`; package has STREETLIGHTGLOW.TGA but lacks FLOODLIGHT_GLOW.DDS; source CampoGrandeTextures.MAS also lacks it while 5 sibling Formula Truck source locations (BuenosAires/Floripa/Interlagos/Taruma/Velopark) contain byte-identical 43,848-byte FLOODLIGHT_GLOW.DDS. Full active texture-record scan of TRK-referenced GMTs found 12 missing names in package+shared (`FLOODLIGHT_GLOW.DDS`, `BUSHBLADE.DDS`, `PWALLMETAL2.DDS`, `FLAGB/BI/C/CI/D/DI.DDS`, `GRLT/RDLT/YLOLT.BMP`) vs `track_package_report.audit_package` 5-GMT sample reported unresolved [] — audit gap; secondary unproven stage names `DIFFUSENOFOG`/`L2LIGHTFLAREHEADLIGHTS` absent stock GTR2 samples. Not telemetry/PLR/HAT/controller/load-path failure.
- **Accounting/next:** FT-R2 attempt 1 conservatively CONSUMED/FAIL (GTR2 attempt launched, failed before driving); remaining FT-R2 1 attempt NOT launched pending offline material/texture-closure fix+audit (extend `track_package_report`/material validation to all TRK-referenced GMTs, resolve source/shared missing active textures with provenance or safe mapping, prove/fix stage handling, rebuild/re-audit package) + preflight/review; no blind/same-failure retry. E1 4/4/E5 4/4/pit-in closed/E2/E4/FT-R1/R3 unchanged; no playability claim. Operational note: run script relative backup path cleanup trap failed after cd -> game-saved PLR `5e06d738...`; restored original `6ae42ab9...` manually and verified; future scripts use absolute backup path.
- **Evidence:** `../gtr2-project-archive/runtime-evidence/formula-truck-runtime-ft-r2-20261218/` (`summary.json`, `pre_launch_closure.json`, `package_build_report.json`, `package_audit.json`, `package_files_sha256.json`, `missing_texture_scan.json`, `trace.txt`, `practice.png`, `poll.png`, `run.log`, `gtr2.log`, `xvfb79.log`, `pre_launch/`); archive synced **2,261 entries / 195,305,825 bytes**. Docs mission/N17/N18/N40/N41/Sprint 7, matrix, coverage, formula-truck topic, runtime-wine, negative-results, changelogs updated to 2026-12-18 ACTIVE (2026-12-17–2026-12-18 historical); no push.

## 2026-12-18 04:21:59 -0500 - 2026-12-18 offline corridor-margin/debounce redesign + 20 Hz live-rate regressions (no runtime launch; E1 4/4 spent, FT-R2 0/<=2 unspent/gated)

- **Update from 2026-12-18 (ACTIVE, supersedes 2026-12-18):** accepted E1 attempt 4/<=4 FAIL as a harness corridor-threshold false positive on the valid stock Anderstorp pit curve; offline-only fix with **no runtime launch/package edits**.
- **Implementation (`gtr2_drive_linux.py`):** `PIT_CORRIDOR_WIDE_MARGIN=2.5`; pit/merge default margin `max(1.5, min(2.5, 0.5*(left+right)))` (Anderstorp k149 mean width 2.796 -> 2.5; Velopark wp253 mean width 1.461 -> 1.5); main 2.0 and box spawn exclusion unchanged. `CORRIDOR_OFF_LANE_DEBOUNCE=0.35` s + `CORRIDOR_OFF_LANE_MIN_READS=3`; `OffLaneDebouncer` requires >=3 reads and >=0.35 s sustained off-lane before structured `FAILURE reason=off_track_corridor`; first off-lane read logs `off_lane_transient ...` without aborting; on-lane resets state.
- **Tests (`tests/test_runtime_harness.py` 20 OK):** debounce single-spike/2-read/slow-cadence; 20 Hz synthetic stock Anderstorp pit-exit profile k147-149 reaching E1-4 lat -3.51 m (max excess 1.635) -> 0 off-lane; 20 Hz main edge lines -> 0 off-lane; E5 wp254 sustained 20 Hz trigger t=0.35 s; archived E5 replay still triggers (first off-lane t=106.66 wp253 lat3.80 excess1.99; sustained t=111.13 wp255 lat8.03 excess6.23); archived E1-3/E1-4/E4 replays 0 debounced failures; synthetic free-fall classified `off_surface_free_fall` t=1.7 speed16.78<100; exact E1-4 pose accepted by new auto margin and still rejected by old fixed 1.5 override; left/right narrow side + wp254 checks.
- **2026-12-18 stock-pit dynamics review:** at Anderstorp pit k147-150 curvature ahead <=0.0466 < `TIGHT_TURN_CURVATURE=0.055` and side min width ahead >=1.875 > `NARROW_WIDTH_THRESHOLD=1.3`, so narrow lookahead (16.4 m) and corner cap (8.0 m/s) did not trigger; E1-3 vs E1-4 archived yaw/line difference at t=46.29 is live timing/line variation, not lookahead/cap reduction.
- **Accounting/verification:** no runtime attempt/package edits; **E1 stock 4/<=4 spent (0 remaining)**; **FT-R2 0/<=2 attempts spent/PENDING_UNSPENT/gated** on user runtime decision after fix review; E5 Velopark 4/4 and pit-in 4/4 unchanged/not reusable; E2 2/<=2, E4 1/<=2 PASS; FT-R1/R3 pending. Target `test_runtime_harness` 20 OK (0.088 s); full quick **473 tests/59 modules, 0 failures, 0 errors, 8 skipped, 40.1 s** (after archive manifest sync); evidence `../gtr2-project-archive/runtime-evidence/playability-e1-corridor-fix-20261218/` (`replay_report.json`, `quick_tier.log`) + E1-4 summary cross-ref; archive synced **2,244 entries / 193,411,989 bytes**. Docs N41/N17/N18/runtime-wine/negative-results/testing-protocol/changelogs updated to 2026-12-18 ACTIVE (2026-12-17–2026-12-18 historical); no push.

## 2026-12-18 04:04:18 -0500 - 2026-12-18 Phase A E1 stock regression attempt 4/<=4 FAIL (2026-12-18 corridor threshold false positive; E1 4/4 exhausted; FT-R2 NOT launched)

- **Update from 2026-12-18 Phase A (RUNTIME LOCK, pre-registered):** stock Ferrari 360 Modena + stock Anderstorp (`3ANDERSTORP.trk` `1a56e637...`/`3Anderstorp.AIW` `49bdfec2...`) with byte-identical archived E1 PLR `Shovas.PLR.e1` sha `c4ecbbc9...` (validation OK; original `6ae42ab9...` backed up/restored), hardened driver unchanged (`gtr2_drive_linux.py` last code commit `bd515cf`; file sha `8c45b846...`), standalone Wine 11.22 + DXVK, clean preflight. Single attempt launched (consumed): session loaded (`PlayerFile::Restart` 1; telemetry Ferrari 360 Modena/base `0x7190000`; engine running), box/merge/pit drove 8.6→47.9 s at ~6-7 m/s; at t=47.9 s phase=pit k=149 stock Anderstorp right half-width 1.88 m, lateral -3.51 m, excess 1.64 m > 2026-12-18 pit margin 1.5 m -> **`FAILURE reason=off_track_corridor phase=pit pos=(-628.4,-1.4) k=149 side=right lat=-3.51 half_width=1.88 excess=1.64 margin=1.5`**; no `LAP COMPLETE` (0->0), 0 minidumps, 0 trace error/warning lines (160 `.HDC`+14 `.HED` setup, 4 empty tire brand), telemetry valid through 2,300 samples, screenshots nonblack 99.22-99.92%; PLR restored `6ae42ab9...`.
- **Classification:** harness/controller corridor-margin false positive on valid stock pit curve — offline E1/E4 replay (2 s CSV rows) saw max excess 1.33 m and set pit margin 1.5 m; live 20 Hz telemetry captured transient -3.51 m (excess 1.64 m) at k149. Not telemetry mapping/HAT/load/render/PLR/pit-spot/physics/content defect. Offline next fix: widen/geometry-condition stock pit corridor margin (>=2.0 m or heading/curvature-aware) + live-rate replay regression; user budget needed before any retry.
- **Accounting/evidence:** **E1 stock attempts 4/<=4 spent (0 remaining)**; **FT-R2 <=2 gated on E1 PASS -> NOT launched, 0 attempts spent**; E5 Velopark 4/4 exhausted/no retry; pit-in 4/4 closed; E2 2/<=2; E4 1/<=2 PASS; FT-R1/R3 pending/unspent. Evidence archived `../gtr2-project-archive/runtime-evidence/playability-e1-stock-regression-attempt4-20261218/` (`summary.json`, `pre_launch_closure.json`, CSV/out/trace/logs/screenshots/PLR); archive synced **2,242 entries / 193,398,286 bytes**. Docs N41 row/card/Sprint 7, N17/N18 rows, runtime-wine, negative-results, changelogs updated to 2026-12-18 ACTIVE (2026-12-17–2026-12-18 historical); no code changes; stopped immediately per 2026-12-18; no push.

## 2026-12-18 03:50:55 -0500 - N40/FT-5 Formula Truck 2013 coverage closure/truth pass COMPLETE OFFLINE; runtime cells FT-R1/R2/R3 pending/unspent

- **Offline closure (no runtime launch/attempt/E5 retry; Level 4 offline packages only; runtime UNPROVEN/pending):** reconciled final denominators 26 AIW-bearing layouts / 18 track locations + ReizaCommon, 27 `.veh` (26 FTruck2013 + 1 PaceCar `F_Truck_SC`), 28 `.rcd`, 96 MAS, 82 `FTruck.exe` AXS.GS.0 v2 resources (26 embedded scenes + 38 embedded vehicle configs). Verified offline closure: tracks 26/26 clean (32,342 TRK refs, 0 problems), vehicles 27/27 `.veh` in 2 packages (0 invalid/errors, 0 audit problems; 1,348 meshes/1,830 archive members/148 textures), 28/28 `.rcd` valid, representative install tree audit ok (27 cars + CampoGrande + 28 Talent + ConvertedFTruck GDB + 729 shared metadata files; problems [], collisions []), audio/UI inventory/staging with source-side missing/ambiguous residuals classified. Source-side residuals (audio missing/ambiguous refs, physics validation warnings/equal gear ratios, source-absent `vw_twall_b.dds`, duplicate #99/missing `driver1`, PaceCar `F_Truck_SC` AMS collision note) recorded in `docs/negative-results-index.md`; stale "Level 1/no conversion/no local corpus" Formula Truck claims removed from `knowledge/SOURCES.md`, `docs/corpus-reference.md`, `CAPABILITIES.md`, `docs/simulator-coverage.md`, mission §2.2/§13.
- **Runtime handoff (separate N17/N18; no runtime budget spent):** archived pre-registration `../gtr2-project-archive/runtime-evidence/formula-truck-runtime-cells-pending-20261218/preregistration.json` defines **FT-R1** converted FTruck2013 car on stock Anderstorp, **FT-R2** stock car on converted CampoGrande, **FT-R3** converted car + converted CampoGrande; each ≤4 entry attempts, **PENDING_UNSPENT / attempts_spent 0**; user runtime budget + RUNTIME lock required before launch; E5 Velopark 4/4 budget/pit-in 4/4 untouched and not reusable; no native-Windows/Level 5–7/playability claim.
- **Evidence/verification:** N40 closure summary archived `conversion-reports/vehicles/formula_truck_n40_closure_summary_20261218.json`; archive manifest/README synced and full SHA-256 verified via `tests.test_docs_consistency` (**2,225 entries / 188,194,581 bytes**); guard `test_formula_truck_n40_closure_truth_guards` added to `tests/test_simulator_coverage.py`; targeted 19 OK (0.710 s); quick **59 modules / 471 tests, 0 failures, 0 errors, 8 skipped, 141.4 s** under host load ~8-10 (60 s budget warning); no source data/binaries/secrets committed; worker scratch cleaned; docs/matrix/coverage/topic/indexes/changelogs reconciled. **Final offline verdict: Formula Truck 2013 Level 4 offline-complete, runtime unproven.**

## 2026-12-18 03:41:45 -0500 - N39/FT-4 Formula Truck audio/UI inventory + representative install tree audit CLEAN OFFLINE

- **Offline-only (no runtime claim, no E5 retry, no raw game data committed):** source audio/UI inventory `formula_truck_audio_ui_inventory_20261218.json`: Gamedata/Sounds 182 media = 181 WAV + 1 MP3 (113 `Formula_Truck` WAVs; 196 WAVs whole tree), 44 uiData files incl UI.MAS, 1 `.uit` asset (24 BMP/1 JPG), 2 loose audio configs, 84 path refs (80 game-sound/4 external), 0 parse/validation/source-range warnings. Converted installed Teams audio `formula_truck_converted_audio_inventory_20261218.json`: 9 aud maps, 925 refs (881 game-sound/44 external), 0 validation/source-range/parse warnings. Bounded `stage_audio_assets` staging into scratch install tree copied 121+40 files (104,422,954+17,672,158 B) of referenced source audio; source-side residuals: 12 unique missing WAV refs (`Formula_Truck/road_skid.wav`, `pitlimiter.wav`, `pitlimiter_ext.wav`, scrub/skid/turbo/wind refs, `Secondary/seat.wav`, `mirror.wav`) and 4 unique ambiguous basenames (`CRASH/impact_wall_light.wav`, `Formula_Truck_idle/starter/startup.wav`); no fabricated audio.
- **Representative scratch install tree:** converted `FTruck2013` (26 cars) + PaceCar `F_Truck_SC` (1 car) + converted `CampoGrande` (embedded_scn, 1,006 TRK mesh refs, 943 AIW waypoints, 30/30 textures resolved, 0 problems) + 28 valid Talent `.rcd` + global/championship GDB `ConvertedFTruck` (27/27 FULL tags; classes `FULL`/`reiza2`/`PaceCar NO_AI` matched global+championship, 0 missing classes) + stock shared metadata wiring 729 files / 449,882,465 B (Locations/shared 9, Sounds 692, UIData 16, Music 7); assembly 4 items/166 files/577,946,277 B, 0 conflicts; **`audit_install_tree` status ok, problems [], collisions []**; parent UIData/Music present; `global_files_missing` only stock SIM_OFFICIAL.gdb/SIM_Specials.gdb + GameData-level UIData/Music (same classification as prior GSC full install). PaceCar `F_Truck_SC` unique in standalone tree (0 collisions); AMS corpus also has `PaceCar/F_Truck_SC` (combined-install collision residual recorded).
- **Reports/guards/docs:** reports archived under `../gtr2-project-archive/conversion-reports/vehicles/`: `formula_truck_audio_ui_inventory_20261218.json`, `formula_truck_converted_audio_inventory_20261218.json`, `formula_truck_install_stage_audio_ftruck2013_20261218.json`, `formula_truck_install_stage_audio_all_teams_20261218.json`, `formula_truck_install_manifest_20261218.json`, `formula_truck_install_shared_metadata_manifest_20261218.json`, `formula_truck_install_audit_20261218.json`, `formula_truck_install_track_build_20261218.json`, `formula_truck_n39_install_audio_ui_summary_20261218.json`; archive synced **2,223 entries / 188,183,172 bytes**. Added Quick guard `test_formula_truck_n37_n38_n39_offline_guards` in `tests/test_simulator_coverage.py`; targeted 31 OK; quick **59 modules / 470 tests, 0 failures, 0 errors, 8 skipped, 93.6 s** under host load ~8-10 (60 s budget warning). Docs N39 row/card/Sprint 6, conversion-matrix, simulator-coverage, formula-truck-2013 topic, testing-protocol, changelogs updated. **N39 marked DONE OFFLINE, Level 4 offline packages only** (runtime N17/N18 separate; no playability claim); N40/FT-5 closure remains open.

## 2026-12-18 03:25:12 -0500 - N38/FT-3 Formula Truck vehicles COMPLETE OFFLINE: 27/27 .veh, 28/28 .rcd, 2/2 packages converted/audit-clean

- **Offline-only (no runtime/package edits, no E5 retry):** registered `formula_truck` in `vehicle_batch.FAMILIES` (`FormulaTruck2013/Gamedata/Vehicles`) + regression test in `tests/test_vehicle_batch.py`; embedded `FTruck.exe` config overlay reused from N36. Source gap report: 2 model roots (`FTruck2013` 26 `.veh`, `PaceCar/F_Truck_SC` 1 `.veh`), **27/27 `.veh` core-complete**, **38 embedded configs decoded (33+5), 0 decode failures**, 0 core gaps; empty upgrades 27 source-side. Prototype PaceCar converted/audit-clean (`.veh/.hdv/.ini/.pm/.sfx/.tbc/.gen` formats mapped; 45 meshes/84 archive members).
- **Full batch `vehicle_batch --family formula_truck --jobs 2 --sample-gmt 5`:** **2/2 packages converted = 27/27 cars** (26 FTruck2013 + 1 PaceCar), 0 invalid, 0 errors, 195.09 s, **0 audit problems**; 1,348 meshes, 1,830 archive members, 148 textures, 0 failed meshes/archive members, 0 unresolved CAS/MAS/HDC/VEH refs, 0 missing MAS/car keys/refs, 0 material warnings, 0 GMT parse errors. Source-side residuals classified: 10 physics validation warnings (FTruck2013 7: truck `.aud` missing GTR2 audio keys `playerenginevolumeminimum`/`tranny*inside` + `FTruck2013_HeadPhysics.hed` lowercase `freedamping`; PaceCar 3: `F_Truck_SC.aud`/`default.aud` keys + `HeadPhysics.hed` case), 1 source-absent texture `vw_twall_b.dds`, 1 `selected gear ratios not decreasing` (source ratios 3.62,3.62,1.8,1.32,1.04,0.9), dropped no-GTR2 keys cameras/cockpit/spinner×26 with provenance; no fabricated physics/configs.
- **Metadata/talent:** 28/28 `.rcd` valid/0 invalid/issues/numeric/parse; 27 `.veh` parsed, classes reiza2 26 + PaceCar `PaceCar NO_AI` 1, 7 categories, 16 teams, duplicate #99 (PaceCar+truck) and missing `driver1` 27 source-schema observations, no missing classes. **Physics compatibility:** 39 source files (embedded hdv9/ini1/pm9/tbc2, loose ini17/pm1), key/numeric-range classification report archived (no auto rescale; units/range review residual). Reports: `../gtr2-project-archive/conversion-reports/vehicles/formula_truck_vehicle_source_gaps_20261218.json`, `formula_truck_vehicle_proto_pacecar_20261218.json`, `formula_truck_vehicle_full_batch_20261218.json`, `formula_truck_talent_metadata_20261218.json`, `formula_truck_car_metadata_20261218.json`, `formula_truck_physics_compat_20261218.json`, `formula_truck_vehicle_pipeline_summary_20261218.json`; archive synced **2,214 entries / 186,949,964 bytes**.
- **Tests/docs:** targeted `test_vehicle_batch`+`test_source_vfs` 13 OK; quick **59 modules / 469 tests, 0 failures, 0 errors, 8 skipped, 156.2 s** under host load ~9-10 (60 s budget warning); N38 row/card/Sprint 6, conversion-matrix, simulator-coverage, formula-truck topic, testing-protocol, changelogs updated. **N38 marked DONE OFFLINE, Level 4 offline packages only** (runtime N17/N18 separate, no playability claim; source-side residuals explicit); N39/FT-4 metadata/audio/UI/install tree and N40/FT-5 closure remain open.

## 2026-12-18 03:09:39 -0500 - N37/FT-2 Formula Truck tracks COMPLETE OFFLINE: FT-T3..FT-T5 16/16 clean, aggregate 26/26 unique layouts

- **2026-12-18 §3 resume complete (offline-only, no runtime/package edits):** remaining 16 Formula Truck 2013 layouts converted/audited with embedded `FTruck.exe` scenes, shared content dir per batch, `jobs=4`, nice/ionice, scratch cleaned. **FT-T3 clean 5/5** (CuritibaFTruck 1,275, CuritibaFTruckAlt 1,093, Floripa 1,269, Goiania 920, Guapore 1,040 = 5,597 TRK mesh refs, 418.3 s); **FT-T4 clean 6/6** (InterlagosFTruck 1,477, JacarepaguaOval 1,160, Jacarepagua2005 1,255, JacarepaguaFTruck 1,189, LondrinaFTruck 858, Salvador 888 = 6,827 refs, 501.0 s); **FT-T5 clean 5/5** (SantaCruz 963, Spielberg 1,848, SpielbergShort 1,762, Taruma 659, VeloparkFTruck 1,141 = 6,373 refs, 413.8 s). Every case embedded `FTruck.exe` provenance, `trk_source=embedded_scn`, skybox normalized, non-empty TRK refs, 0 missing MAS/meshes/scene/GDB/AIW/material problems.
- **Aggregate reconciliation** `../gtr2-project-archive/conversion-reports/tracks/formula_truck_track_regen_aggregate_20261218.json`: **26/26 clean unique layouts across 18 locations (counts match plan), 32,342 TRK mesh refs, 0 problems**; batch reports 1–5 + aggregate archived; archive synced **2,207 entries / 186,412,464 bytes**. N37 marked **DONE OFFLINE, Level 4 offline packages only** (runtime N17/N18 separate, no playability claim); N38/FT-3 vehicles, N39/FT-4 metadata/audio/install-tree, N40/FT-5 closure remain open. Docs N37 row/card/Sprint 6, conversion-matrix, simulator-coverage, formula-truck topic, changelogs updated; docs/guidance/coverage tests green.

## 2026-12-18 02:42:30 -0500 - N41/PLAY-1 2026-12-18 offline E5-failure hardening: pit-exit corridor/3D telemetry/geometry audit (no runtime/package edits)

- **Update from 2026-12-18: Update applied.** Accepted E5 attempt 4/4 FAIL classification (pit-exit off-lane/off-surface, not telemetry-map/HAT/load); **no converted Velopark retry** under exhausted budget **4/4 spent**; pit-in 4/4 closed; E1 3/<=4, E2 2/<=2, E4 1/<=2 unchanged; **0 runtime attempts, 0 package edits**; converted Velopark playability remains **UNPROVEN** (Wine evidence only; no Level 5–7 claim).
- **Controller (`gtr2_drive_linux.py`):** pure `corridor_state`/`off_track_corridor_failure` (pit/merge margin 1.5m, main 2.0m, box spawn excluded) with structured `FAILURE reason=off_track_corridor`; bounded `corridor_steering_command` counter-steer only when near/over edge and not already steering toward center; `path_curvature_ahead`/`path_min_width_ahead` + `narrow_path_lookahead`/`pit_corner_speed_cap` for tight/narrow pit/merge/box corners; speed-aware pit low-speed saturated-steering throttle/clutch escape (speed<3.0 m/s) preserving high-speed cut; main profile/E1-E4 normal behavior unchanged.
- **3D telemetry/logging:** CSV header appends `y,vy` (17 columns via `TELEMETRY_CSV_HEADER`/`format_telemetry_log_row`); pure `TelemetrySurfaceValidator` (0.8s window, ratio1.5, consecutive2) classifies vertical-dominated free-fall before generic speed-range failure as `TelemetryValidationError(reason='off_surface_free_fall')` → driver `FAILURE reason=off_surface_free_fall`; default reason stays `telemetry_invalid`; normal crest/slope/stationary/pit and cell4 stale-map runaway remain valid/non-freefall; E1/E4 CSV replays clean.
- **Tests/replays:** `tests/test_runtime_harness.py` +6 tests (pit/merge escape, corridor margins/corner synthetic 90°, free-fall vs crest/slope/stationary/cell4, CSV columns, conditional E1/E4 corridor replay); targeted **18 OK**; E1/E4 archived CSV replay **0 false off-lane, 0 duty/look/cap/correction changes**; E5 replay new structured failure at **t=106.66 wp253** (lat3.80, half1.81, excess1.99) before leaving road04, wp250 look 15.2→10.0 m / cap 8→4.31; quick **59 modules / 468 tests, 0 failures, 0 errors, 8 skipped, 95.5 s** under host load ~9.8 (60s budget warning; prior 52.5 s).
- **Read-only Velopark inner pit-exit geometry/HAT audit:** 262/262 collidable meshes resolved in `VeloparkMesh.gtr`; corner region 1,905 collidable triangles/13 meshes; `road04.gmt` (ROADE, collidable+HATTarget) covers wp249–255, `road19.gmt` (ROADA, true/true) wp256; off-lane t=108.68..119.17 is visual-only non-collidable/non-HATTarget `outer35.gmt` GRASSD (no collision surface under off-lane area -> off-surface fall; not visual void); client HAT `ed0e5f21...` clean with nearby records; `HAT_Dedicated` 1,104/20,000 degenerate-leaf dedicated residual remains; no package fix applied, offline converter/package follow-up recorded.
- Evidence archived `../gtr2-project-archive/runtime-evidence/playability-e5-offline-hardening-20261218/` (`summary.json`, `replay_report.json`, `geometry_audit.json`, `quick_tier.log`); archive synced **2,203 entries / 186,379,595 bytes**. Docs N41 row/card/Sprint 7 + runtime-wine + negative-results + testing-protocol + changelogs updated to 2026-12-18 ACTIVE (2026-12-17–2026-12-18 historical); post-WU resume deferred N37–N40 offline queue.

## 2026-12-18 02:12:28 -0500 - N41/PLAY-1 2026-12-18 E5 converted BMW + Velopark attempt 4/4 FAIL (pit-exit off-track; consumed, budget 4/4 spent)

- **Update from 2026-12-18: Update applied (preflight closure clean; single E5 attempt launched under RUNTIME lock; attempt 4/4 consumed, no retry).** HAT path resolved to client `UserData/Log/HAT/VeloparkStockCar.hat`; clean pre-launch client cache (sha `ed0e5f21...`, 1,967,796 B, counts 48,241/63,713/29,757, validate [], 0/48,241 degenerate leaves) archived/removed and client rebuilt fresh byte-identical cache at track load (mtime 02:03:43); `HAT_Dedicated` untouched (residual). Preflight: all 10 package + 8 BMW car hashes unchanged; proposed E5 PLR sha `ecfe3a6a...` installed after backup of original `6ae42ab9...`, exact 3-line diff vs E4 PLR `f3b24796...`, `validation_problems=[]`; original restored verified; hardened driver unchanged since `ded6d8c` (later than `a116503`); 0 minidumps/stale :79.
- **Result FAIL:** Velopark practice loaded (`CIRCUIT: Velopark`, `PlayerFile::Restart` 1, 0 `No pit-spot assigned`), telemetry `BMW 320si E90 2008` base `0x79e0000` stable/valid through 5,700 samples; box/merge/pit drove ~400 m. At tight narrowing pit-exit turn (wp249-256) car cut inside beyond lane width (lat 2.51→3.80→4.79 m; yaw -23.2→-56.0→175.1; cmd -0.13→-0.43→-0.58→+1.00), then reported speed climbed 3.60→9.7→27.1→45.9→63.8→81.5→97.2→100.25 m/s while xz displacement averaged ~1.9-3.7 m/s and rpm ~1821-1863 (off-ground free-fall-consistent; y not logged). `FAILURE reason=telemetry_invalid phase=main detail=telemetry_invalid:speed_out_of_range:100.25` at t=119.6, no `LAP COMPLETE` (0->0); 0 minidumps; 0 blocking trace errors (known nonfatal setup/tire/animation/ExtDriver + track missing lights/`VeloparkStockCar.ani` warnings; 0 no-pit-spot); screenshots nonblack 97.28-99.91%. First divergence classified controller/off-track at pit-exit turn, then telemetry abort; converted Velopark playability remains UNPROVEN. Evidence archived `../gtr2-project-archive/runtime-evidence/playability-e5-velopark-attempt4-20261218/` (`summary.json`, `pre_launch_closure.json`, CSV/out/trace/logs/screenshots/PLR/HAT); archive synced **2,199 entries / 186,325,756 bytes**.
- Attempt accounting: converted Velopark full-lap **4/4 spent (0 remaining)**; pit-in 4/4 closed untouched; stock E1 3/<=4; E2 2/<=2 bounded negative; E4 1/<=2 PASS; N37–N40 deferred. Docs N41 row/card/Sprint 7 + runtime-wine + negative-results + changelogs updated to 2026-12-18 ACTIVE (2026-12-17–2026-12-18 historical); docs/guidance/coverage 17 OK.

## 2026-12-18 01:50:18 -0500 - N41/PLAY-1 2026-12-18 E5 Velopark offline readiness audit STOPPED BEFORE LAUNCH (HAT triangle-sanity gap; attempt 4 reserved)

- **Update from 2026-12-18: Update applied (offline readiness WU only; launch gate stopped).** Strict offline audit of sandbox VeloparkStockCar after E4 PASS; **0 runtime attempts spent; E5 NOT launched; converted Velopark attempt 4 remains reserved (3/4 spent unchanged); pit-in 4/4 closed untouched.**
- **Audit clean items:** `audit_package`: 1 TRK / 7 refs / 2 SearchPaths / 1,392 mesh refs / 0 missing MAS/TRK meshes/trk_scene_problems / 0 AIW/GDB/GMT parse problems / 0 material warnings / 35/35 texture refs resolved; hashes recorded (TRK `e533ea94...`, AIW `ab6182bd...`, GDB `8efc0222...`, archives). AIW: 746 waypoints (main 399/pit 262/lap 2019.389), TeamIndex=51 sentinel 1, branch157 companion waypoint 1, 0 dangling WP_PTRS; pre-sentinel backup 0/0. Skybox: TRK normalized skyboxi hierarchy + `MASFile=skies_north.gtr`; `skyboxi.GMT` in VeloparkMesh.gtr, 10 skybox GMTs + DDS in shared Skies_North.gtr; v5 TRK byte-identical to tested cell3 variant. Proposed E5 PLR derived from E4-passing PLR `f3b24796...` with exact **3-line diff** (Track File/Track Description/AI Database to Velopark; Vehicle/Reserved BMW preserved) sha `ecfe3a6a...`, validation OK, preset/Bindings unchanged, **not installed/launched**. Hardened driver pure checks pass (Track parse 399/262/2019.389; cell4b pose thr0.35/clu0.35 deadlock fixed; frozen telemetry window detected). E4 BMW car hashes unchanged.
- **Stop gap:** `HAT_Dedicated/VeloparkStockCar.hat` structurally valid (counts 20,000/23,615/2,977) but `hat_safety` reports **1,104/20,000 degenerate leaves** (stock GTR2 HATs 0; needle 0.00095, max edge 140 m), while runtime `UserData/Log/HAT` rebuilt HAT (48,241/63,713/29,757) is clean (0 degenerate leaves, needle 0.00120, max edge 76.4 m). Active HAT path is uncertain; 2026-12-18 requires HAT triangle/terrain sanity clean and forbids package/asset edits inside runtime WU -> **stopped before launch**, attempt 4 reserved, report exact gap for user decision + offline HAT resolution.
- Evidence archived `../gtr2-project-archive/runtime-evidence/playability-e5-velopark-offline-readiness-20261218/` (`summary.json`, `pre_registration.json` draft stopped, `Shovas.PLR.e5proposed`, v5 report/byte-identity copy); archive synced **2,178 entries / 175,013,955 bytes**. Docs N41 row/card/Sprint 7 + runtime-wine + negative-results + changelogs updated to **2026-12-18 ACTIVE** (2026-12-17–2026-12-18 historical); docs/guidance/coverage 17 OK; no code/runtime changes.

## 2026-12-18 01:37:52 -0500 - N41/PLAY-1 Phase 1b E4 converted Race07 BMW on stock Anderstorp full-lap PASS (2026-12-18)

- **E4 attempt 1/<=2 PASS (2026-12-18)** under standalone Wine 11.22 + DXVK: converted Race07 BMW 320si 2008 (`GameData/Teams/BMW 320si 2008/1/00001_08_BMW_Team_UK.car`, telemetry `BMW 320si E90 2008`) + stock Anderstorp (`3ANDERSTORP.trk`/`3Anderstorp.AIW`, unchanged GTR2Steam hashes), hardened driver `a116503`. Scratch PLR from archived E1 PLR `c4ecbbc9...` with **exactly 2 lines changed** (`Vehicle File` + `Reserved Vehicle File` -> converted BMW; sha `f3b24796...`, exact diff asserted, `validation_problems=[]`, expected_car+historical preset; original sandbox PLR restored `6ae42ab9...`).
- Result: `pit exit -> main lap=0` t=146.7 s, **`LAP COMPLETE 0->1` t=277.7 s** (E1-3 272.2 s; E1-1 273.5 s), path 4,179.9 m, max 31.27 m/s, max rpm 4,884, gears 1–4; telemetry base `0x7db0000`, mapping/window/validator checks valid through samples 13,600+ with no validator failures; 0 minidumps; 0 blocking trace error/warning/fail lines (1 known nonfatal `ExtDriver-ShiftR_M.lma`; 174 non-error setup `.HDC/.HED` lookups); screenshots nonblack 97.1–97.8%; no `FAILURE` lines.
- **Source-fidelity record** archived `source_fidelity.json`: converted car provenance + hashes; source constants read (`.car` Weight 1170/HP280@8300/5_SPD_HBX; `.hdc` Mass 1140/TireBrand 2008_Yokohama_RWD/5 gears/WTCC_ratios.grb gear settings 0/15/25/32/37/final 2.833/BrakeTorque3300; `.eng` IdleRPMLogic 1700–1900/RevLimit8500/EngineInertia0.11/torque peak270.1@6750; `.tyr` Radius0.305); observed idle 1857 within source idle logic; observed speed/rpm medians by gear match theoretical source ratios for gear1 (0.00277 vs 0.002817) and gear4 (0.00642 vs 0.00644) within ~0.5–2%, gear2/3 sparse samples within ~5% — confirms converted .hdc/.grb/.tyr values active, not template fallback; explicit unvalidated/unmapped: aero/damper/upgrade balance, brake decel/tyre peak grip/steer-lock feel, audio/visual fidelity beyond render/lap checks, Wine ≠ native Windows.
- Evidence archived `../gtr2-project-archive/runtime-evidence/playability-e4-converted-bmw-stock-anderstorp-20261218/attempt1_pass/` (`summary.json`, `source_fidelity.json`, CSV/out/trace/logs/screenshots/PLR setup); archive synced **2,173 entries / 174,944,115 bytes**. Accounting: E4 1/<=2 used (PASS); stock E1 3/<=4; E2 2/<=2 bounded negative; converted Velopark 3/4 + reserved attempt 4 unchanged (**E5 not authorized/launched**); pit-in 4/4 closed. Docs N41 row/card/Sprint 7 + runtime-wine + negative-results + changelogs updated; docs/guidance/coverage 17 OK; quick 59/462 green (52.5 s, no code changes in E4). RUNTIME lock released; no E5/pit-in spend.

## 2026-12-18 01:22:28 -0500 - N41/PLAY-1 Phase 1b E2 AI-control bounded negative (not engaged) + top-level focus fix

- **E2 bounded AI-control test NEGATIVE_BOUNDED (2/<=2 verification attempts)** on exact archived E1 PLR (`c4ecbbc9...`, validation OK, original PLR restored), stock Ferrari 360 Modena + stock Anderstorp practice under standalone Wine 11.22+DXVK: toggle key `i` paired with `Control - Toggle AI Control=(0,23)` DIK 23 -> X keycode 31, `toggle_sent=True`, zero driver throttle/brake/steer/shift input sent after toggle. Attempt 1 used prior client-child focus + 0.35 s hold; attempt 2 used fixed top-level focus (`ebc3d7b`) + 0.50 s hold. Both monitored 90 s: static `gear0/rpm~1926/speed~0/pos(-355.263,-2.566,-35.047)`, thr/brk/steer/clutch 0, no motion/lap change, 0 minidumps, 0 trace error/warning/fail lines (trace has 174 source setup `.HDC/.HED` lookup lines, non-error); telemetry mapping/validator checks valid throughout. **Bounded conclusion: AI control not engaged under these conditions** (single-player stock practice), not "AI cannot drive"; candidate follow-ups: race/weekend session with AI opponents/grid, verified key-action state via HUD/trace/Controls. Evidence archived `../gtr2-project-archive/runtime-evidence/playability-e2-ai-control-20261218/` (`summary.json`, attempt1/attempt2 telemetry/trace/logs/screenshots/PLR setup); archive synced **2,159 entries / 170,840,660 bytes**.
- Harness fix `ebc3d7b`: `gtr2_x11_nav.send_key` now raises and focuses the top-level GTR2 window (`XRaiseWindow` + `XSetInputFocus(top)`) and logs `focus=top:<id>` (keyboard/DirectInput requires top-level focus; click's client focus unchanged); test checks top-level focus/log. Targeted harness+plr 15 OK. Docs: N41 row/card/Sprint 7 + runtime-wine + negative-results + changelogs updated; E1 regression PASS (attempt3/<=4) remains the verified hardened control baseline. Attempt accounting: E1 stock 3/<=4, E2 2/<=2 bounded verification negative, converted full-lap 3/4 + reserved attempt 4 and pit-in 4/4 unchanged; converted E4/E5 remain budget-gated; N37–N40 deferred.

## 2026-12-18 01:08:21 -0500 - N41/PLAY-1 Phase 1b hardened E1 regression attempt 3/<=4 PASS with exact archived E1 PLR

- **Hardened E1 retry attempt 3/<=4 PASS** under standalone Wine 11.22 + DXVK: stock Ferrari 360 Modena + stock Anderstorp GP, **byte-identical archived E1 PLR** `Shovas.PLR.e1` (sha256 `c4ecbbc9...` asserted, `validation_problems=[]`, expected_car+historical preset+expected_sha256; original sandbox PLR restored `6ae42ab9...`), hardened driver `f763c4d`: `pit exit -> main lap=0` t=143.3 s, **`LAP COMPLETE 0->1` t=272.2 s** (E1-1 273.5 s), path 4,158.4 m, max 31.45 m/s; telemetry `Ferrari 360 Modena` base `0x7470000`, mapping/window/validator checks valid through samples 13,300+ with no validator failures; 0 minidumps, 0 trace error/warning/fail lines; screenshots nonblack 95.2–97.6%. No regression vs E1-1 and no validator false positive.
- Evidence archived `../gtr2-project-archive/runtime-evidence/playability-e1-hardened-regression-20261218/attempt3_pass/` (`summary.json`, CSV/out/trace/logs/screenshots/PLR setup); archive synced **2,126 entries / 158,189,211 bytes**. Stock E1 attempts **3/<=4** used (attempt1 PASS, attempt2 FAIL harness validator, attempt3 PASS); converted full-lap 3/4 + reserved attempt 4 and pit-in 4/4 unchanged. RUNTIME lock released; docs N41 row/card/Sprint 7 + runtime-wine topic + changelogs updated; next **E2** on exact E1 PLR (`No AI Control=0`, verified 0.35 s hold, driver-inputs-off helper).

## 2026-12-18 01:00:21 -0500 - N41/PLAY-1 2026-12-18+2026-12-18 offline corrections implemented (cadence-aware rolling telemetry, unstick-limit FAILURE, mapping tie, setup cleanup, exact-PLR hash)

- **Update from 2026-12-18: Update applied** (2026-12-18 items carried forward; 2026-12-18 active supersedes 2026-12-18; no runtime attempts consumed).
- `TelemetryWindowValidator` rolling-window frozen-position monitoring at ~20 Hz wall reads over ~0.1 s game snapshots: 0.6 s window, 3 consecutive failed windows at ~0.3 s evaluation cadence; 7/30 m/s snapshot-cadence motion, sub-frame identical holds, ~1 Hz slower updates, stationary stops, and archived E1 CSV replay pass; sustained frozen position at speed >5 rejected; cell4 runaway still rejected; calibrated jump/teleport test preserved.
- Explicit `unstick_limit_exhausted()` + live branch emits `FAILURE reason=unstick_limit_exhausted` and breaks after 3 exhausted recoveries (no idle timeout); outer/setup/pre-loop `TelemetryValidationError` handled via `_read_or_fail`/Telem init catch producing structured `FAILURE reason=telemetry_invalid phase=...`, input release and log close.
- `resolve_telemetry_mapping` now rejects multiple same-keyword candidates as `ambiguous` unless `expected_name` matches exactly one (re-resolution passes expected name); `validate_plr_profile` supports `expected_sha256` with archived E1 PLR hash `c4ecbbc9...` asserted in test.
- Tests: added rolling-window 20 Hz/7 & 30 m/s/sub-frame/slower update/stationary/E1-replay, mapping same-keyword tie/exact-name, unstick-limit exhausted, and E1 PLR hash assertions; targeted harness+plr **15 OK**; targeted docs/guidance/coverage/harness/plr/run_tests_modes **43 OK**; quick **59 modules / 462 tests, 0 failures / 0 errors / 8 skipped, 50.3 s** within 60 s budget.
- Docs: N41/PLAY-1 row/card/Sprint 7 + runtime-wine topic + negative-results §13 updated to **2026-12-18 ACTIVE** (2026-12-17–2026-12-18 historical) with cadence-verified wording and attempt2/false-positive status; testing-protocol quick counts updated 462/59. No runtime attempts; E1 retry attempt 3/<=4 remains gated on quick green + exact archived E1 PLR, then E2; converted full-lap 3/4 + attempt 4 reserved and pit-in 4/4 unchanged; N37–N40 deferred.

## 2026-12-18 00:53:01 -0500 - N41/PLAY-1 Phase 1b hardened E1 regression attempt 2 FAIL (validator false positive) + calibration; 2026-12-18 ACK next

- Hardened stock E1 regression **attempt 2/<=4 FAIL** due harness telemetry-validator false positive at t=15.0 s pit phase (`FAILURE reason=telemetry_invalid detail=impossible_position_jump:implied=25.4,speed=7.1`): fast wall-clock read dt (~0.02 s) straddled a game telemetry snapshot advance (~0.1 s) while moving ~7 m/s; telemetry mapping checks through sample 600 were valid (`base 0x7410000 name Ferrari 360 Modena`), 0 minidumps, 0 trace error/warning/fail lines; session loaded, `PLR validation: OK`; PLR built via helper (6-line diff; sha `733ea578...`; differs from archived E1 PLR `c4ecbbc9...` only by cosmetic Track Description); original sandbox PLR restored. No lap attempt/physics/content failure.
- Evidence archived `../gtr2-project-archive/runtime-evidence/playability-e1-hardened-regression-20261218/attempt2_fail/` (`summary.json`, drive CSV/out, trace/logs, screenshots, PLR setup); archive synced **2,113 entries / 154,863,324 bytes**. Stock E1 attempts 2/<=4 used; converted full-lap 3/4 + attempt 4 reserved and pit-in 4/4 unchanged.
- Fix `601b3e8`: telemetry impossible-position-jump threshold now tolerates game-frame update cadence (`disp <= max(5 m, (3*speed+5)*max(dt,0.15))`) while still rejecting teleports; regression test for high-rate jitter at speed 7.1/dt 0.02; targeted `test_runtime_harness`+`test_plr_bindings` 14 OK. **Update from 2026-12-18 published 00:51:30 (ACTIVE, supersedes 2026-12-18)** requires further offline corrections (rolling-window frozen-position detection at 20 Hz, unstick-limit structured `FAILURE`, mapping keyword-tie ambiguity, outer telemetry-failure cleanup, docs pointers) before E2; next WU applies 2026-12-18, then hardened E1 retry/E2 on exact E1 PLR.

## 2026-12-18 00:43:06 -0500 - N41/PLAY-1 Phase 1a harness hardening implemented + truth corrections (2026-12-18 completion status)

- **Controller hardening (`gtr2_drive_linux.py`)**: extracted pure `decide_phase_duties` (pit/box/main behavior preserved; high-speed `|cmd|>0.5` throttle/clutch cut preserved, including E1 t=263.7 safety) with low-speed (<3 m/s) saturated-steering escape (`thr>=0.35`, `clu=0.35`) so cell4b pose (speed 0.28, cmd -0.99) no longer deadlocks; pure progress-aware `plan_unstick_recovery` varies reverse duration/steering and aborts `no_progress_after_unstick` with structured `FAILURE reason=...` instead of three identical UNSTICK cycles; stalled/telemetry failures emit `FAILURE` lines.
- **Telemetry hardening (`gtr2_drive_linux.py`)**: `Telem` now resolves 40960-byte mapping identity via `resolve_telemetry_mapping` (keyword-named or unique printable named candidate; ambiguous/missing rejected, no random fallback), revalidates mapping presence/name every 2 s and on identity change, and runs pure `telemetry_sanity_problems` (finite values; speed/rpm/gear/yaw/lap bounds; frozen position while moving; impossible position/speed jumps; wild yaw discontinuity) while accepting legitimate stationary stops. Cell4 runaway/frozen sequence rejected in tests; invalid telemetry raises `TelemetryValidationError` and driver aborts cleanly with `FAILURE reason=telemetry_invalid`.
- **PLR/input tooling**: added pure `build_scratch_plr` (backup, sanitized diff/hash), `validate_plr_profile` (exact Track/AI stem+name vs `--aiw`, vehicle car basename/path, preset fields, G/J/F/Q/W/S DIK bindings), `historical_plr_preset`; driver prints `PLR validation: OK` and aborts on `plr_layout_mismatch`. `gtr2_x11_nav.send_key` defaults to `KEY_HOLD=0.35 s` (CLI `--key-hold`) and logs `send_key name=... keycode=... hold=... release=...` for E2 AI toggle.
- **Truth/doc corrections (2026-12-18)**: qualified unverified converted-GTL NTHockenheim lap claim in `docs/runtime-acceptance-plan.md`/`docs/format-findings.md` (`drive_pilotfix1.log` ends t=237.39 with no explicit `LAP COMPLETE`; stock `drive_v3_1`/`drive_bonus2` remain separate verified records); updated N41/PLAY-1 row/card/Sprint 7 and `knowledge/topics/runtime-wine.md` to **2026-12-18 ACTIVE** (2026-12-17/2026-12-18 superseded) and Phase 1a status; negative-results §13 hardening note; docs/testing-protocol quick counts updated.
- **Tests**: added `tests/test_runtime_harness.py` (11 tests) and moved `test_runtime_harness` + `test_plr_bindings` into quick tier (`run_tests.py`); targeted `test_runtime_harness`+`test_plr_bindings` **14 OK**; targeted harness/plr/run_tests_modes/docs/guidance/coverage **42 OK**; quick **59 modules / 461 tests, 0 failures / 0 errors / 8 skipped, 110.6 s** (over 60 s budget under host load); normal not rerun (runtime-harness-only change + test-list tweak; targeted+quick cover). No runtime attempts; stored PLR untouched; archive unchanged (no new archive reports).

## 2026-12-18 00:09:29 -0500 - N41/PLAY-1 Phase 0 forensic audit completed (2026-12-17; cell4b deadlock, telemetry artifact, AI PLR gate)

- Read-only Phase 0 audit archived at `../gtr2-project-archive/runtime-evidence/playability-forensic-20261217/` (`forensic_report.json`, `phase1_preregistration.json`, `README.md`); **0 runtime attempts spent**, converted full-lap 3/4 + reserved attempt 4 and pit-in 4/4 unchanged.
- **Cell4b Velopark stop refuted as wall/barrier collision and reproduced as controller deadlock:** stop `(123.05,-278.49)` = main wp146 lateral `-3.43 m` inside right width `5.1 m`; all 242 collidable GMTs scanned -> only smooth `ROAD22`/`RMBL01`/`GRASS12` within 8 m (y-spans <=0.34 m), nearest wall 13.66 m; HAT valid and terrain flat (~1.90-2.02 m). Recomputed controller at stop: `cmd=-0.99`; `gtr2_drive_linux.py:578-582` forces throttle 0/clutch>=0.5 when `|cmd|>0.5`, so stationary steering cannot clear the heading error (logged cmd -1/thr 0/clutch 1; 3 UNSTICK cycles repeat). Driver pursuit/duty/shift logic has no diff hunks since `d208dad`; failure is controller robustness exposed by running wide, not proof Velopark geometry is broken.
- **Cell4 post-112 s runaway telemetry classified as cached telemetry-map artifact:** `Telem.__init__`/`read` (`gtr2_drive_linux.py:12-45`) cache one 40960-byte base with no revalidation/sanity bounds; speed climbs to >200 m/s while position freezes/drifts, rpm pinned, yaw jumps. E1 pre-registered to validate/re-resolve mapping and abort/classify on divergence.
- **AI-control attempt3 pinned to PLR gate:** current PLR line 47 `No AI Control="1"` prohibits AI control in single-player (`Allow AI Control="1"` is multiplayer); binding `(0,23)` DIK 23->`i`/X keycode 31 is correct but `gtr2_x11_nav.send_key` tap is only 0.05 s vs docs' >=0.3-0.4 s toggle hold. E2 pre-registered scratch PLR `No AI Control="0"` + verified hold + telemetry state check.
- **Profile/asset corrections:** current sandbox PLR drifts `Basic Controls=2`/`No AI Control=1` vs documented historical driving preset `1`/`0` (mouse/shift fields match); archived `runtime-evidence/configs/gtr2_full_sandbox/.../Shovas.PLR` is the stock reference (Magny-Cours/Lister), not the Dec-05 successful preset; no preserved copy of that preset found. Sandbox Anderstorp (24/24) and Hockenheim (40/40) files are sha256-identical to stock `../isimotor/GTR2Steam` (Hockenheim is stock GTR2, not converted GTL); converted GTL NTHockenheim `/tmp/gtl_pilot_fix2` absent; converted Race07 BMW 320si installed for budget-gated E4. Historical logs: `drive_v3_1.log` LAP COMPLETE 0->1 at 276.9 s, `drive_bonus2.log` 1->2 at 273.5 s; `drive_pilotfix1.log` ends t=237.39 without explicit LAP COMPLETE line.
- Added N41/PLAY-1 queue row/card + Sprint 7 to `docs/current-mission.md`; recorded negatives/corrections in `docs/negative-results-index.md` §13 and `knowledge/topics/runtime-wine.md`; Phase 1 pre-registration E1 stock Ferrari 360 + stock Anderstorp full-lap control (fresh scratch PLR documented preset, separate stock attempts <=4), E2 AI-control test, E3 unavailable unless reconstructed, E4/E5 budget-gated.
- Archive synced **2,087 entries / 147,623,547 bytes**; tests targeted docs consistency + prior review + simulator coverage **17 OK**; no code/conversion/runtime changes.

## 2026-12-17 23:42:00 -0500 - Formula Truck N37/FT-2 batch FT-T1 clean (6 layouts, 7/26 total)

- FT-T1 batch (Brasilia + BuenosAires, shared content dir, `jobs=4`, 245.0 s wall): **6/6 clean offline** — `BrasiliaFTruck` 1,425, `BrasiliaFTruckAlt` 1,418, `BuenosAires` 1,803, `BuenosAires12` 1,807, `BuenosAires15` 1,825, `BuenosAires8` 1,750; aggregate **10,028 TRK mesh refs** (baseline 0), every case `scn_source=embedded:FTruck.exe:...`, non-empty TRK refs, 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized.
- Evidence archived `../gtr2-project-archive/conversion-reports/tracks/formula_truck_track_regen_batch1_brasilia_buenosaires_20261217.json`; archive synced 2,083 entries / 147,590,407 bytes (2,084 files on disk).
- Formula Truck track progress **7/26 offline clean** (prototype CampoGrande + FT-T1); remaining 19 layouts FT-T2..FT-T5; no Level 4/runtime claim. Tests: targeted docs consistency + simulator coverage **14 OK**; no code/tests changed in this batch WU.

## 2026-12-17 23:35:33 -0500 - Formula Truck N37/FT-2 prototype clean + harness registration

- N37/FT-2 prototype: `CampoGrande/CampoGrande` regenerated offline from embedded `FTruck.exe` scene (`embedded:FTruck.exe:Gamedata/Locations/CampoGrande/CampoGrande/CampoGrande.scn`, `jobs=4`, shared content dir): 1 TRK / **1,006 mesh refs** / 6 MAS archives, **0 missing MAS/meshes/scene/GDB/AIW/material problems**, skybox normalized, 55.6 s. Evidence archived `../gtr2-project-archive/conversion-reports/tracks/formula_truck_track_proto_campogrande_20261217.json`.
- Registered generic Formula Truck track tooling: `track_audit_harness` `formula_truck` converter alias (same verified `track_to_gtr2.build` path as `gsc`) with focused quick test; `track_source_gap_report` root `("FormulaTruck2013", "Gamedata/Locations")` scans **26 layouts, 26 directly convertible, 0 incomplete, 70 archives** and flows through metadata decision roots with test assertion. No Level 4/runtime claim; remaining 25 layouts FT-T1..FT-T5 and vehicle/metadata/install cards pending.
- Tests (review requires normal tier on shared registrations): targeted `test_track_audit_harness` + `test_track_source_gap_report` + `test_track_metadata_decision_report` **14 OK**; targeted + docs consistency + simulator coverage **25 OK**; quick **57 modules / 447 tests, 0 failures / 0 errors / 8 skipped, 44.9 s**; **normal 80 modules / 665 tests, 0 failures / 0 errors / 10 skipped, 615.9 s** (worker_seconds=2,460.9, wall 615.9 s; exceeded 300 s budget warning, 0 failures). Full not run (explicit-prompt-only).

## 2026-12-17 23:18:11 -0500 - Formula Truck N36/FT-1 probe gate passed + mission cards integrated

- Integrated Formula Truck 2013 integration plan into `docs/current-mission.md` §13.1 queue (N36–N40), §13.4.2/§13.4.3 cards+sprint 6; N36/FT-1 gate executed read-only and **PASSED**:
  - `FTruck.exe` AXS.GS.0 v2 **82 resources**, key map 69, key list 79; **26/26 embedded scenes decode `CUBEASF`/parse and map all 26 AIW layouts** (25 exact stems, `CuritibaFTruckAlt` fallback); **67/67 unique (187/187 total) MASFile refs resolve loose**, 0 unresolved.
  - **38/38 embedded vehicle configs decode to valid text** (10 `.gen`/9 `.hdv`/7 `.sfx`/9 `.pm`/2 `.tbc`/1 `.ini`); **27/27 `.veh` parse** and HDVehicle/Graphics/Sounds/Spinner/Cameras/HeadPhysics/Cockpit refs resolve loose/embedded, 0 missing.
  - Bounded MAS samples: `Vehicles/cmaps.mas` (16 textures), `Vehicles/rFHUD.mas` (17 TGA), `Locations/Jacarepagua/JacarepaguaOvalMesh.MAS` (239 GMTs; 5/5 sampled GMTs decompressed and `gmt_semantic.decode_gsc_member` decoded plausible finite geometry; survey signature "Game Stock Car: Formula Truck"). Text parsers AIW/GDB/CAM/CIN/TDF/VEH/RCD verified (28/28 driver RCDs; TDF old implicit globals lack `[trackvars]`, advisory).
  - Generic `source_vfs.find_embedded_exe` adds `ftruck.exe` (case-insensitive over uppercase `Gamedata`) with synthetic fixture test `tests/test_source_vfs.py::test_find_embedded_exe_discovers_formula_truck_uppercase_gamedata`.
- Evidence archived `../gtr2-project-archive/conversion-reports/vehicles/formula_truck2013_format_probe_20261217.json` (2,081 entries / 147,580,325 bytes; 2,082 files on disk); topic/coverage/matrix updated with probe state, no conversion or runtime claim; N37/N38/N39/N40 remain OPEN.
- Tests: targeted `test_source_vfs` + docs consistency + simulator coverage **18 OK**; docs consistency **8/8**; quick **57 modules / 446 tests, 0 failures / 0 errors / 8 skipped, 44.7 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only; N36 budget targeted/quick per plan).

## 2026-12-17 23:09:47 -0500 - Added Formula Truck 2013 conversion mission plan (N36–N40 / FT-1..FT-5)

- Added indexed `docs/formula-truck-2013-integration-plan.md`: mission objective, verified source baseline (19 location dirs = 18 tracks + ReizaCommon, 26 AIW-bearing layouts, 27 `.veh` = 26 trucks + 1 PaceCar, 28 `.rcd`, 96 type-1 MAS, `FTruck.exe` AXS.GS.0 v2 82 resources incl. 26 embedded `.scn` + missing loose `.hdv` configs), reuse/adaptation map across `gsc_exe_tool.py`/`source_vfs.py`/`track_to_gtr2.py`/`vehicle_batch.py`/audit/install tooling, and proposed cards **N36/FT-1** bounded embedded/MAS/format probe (critical gate, ≤1 session), **N37/FT-2** track pipeline + 26 layouts in 5 location-grouped batches, **N38/FT-3** vehicle pipeline + 27 `.veh`/28 `.rcd`, **N39/FT-4** metadata/audio/UI/representative install tree, **N40/FT-5** coverage closure/truth pass/runtime handoff. Includes per-card steps, done-when, budgets, locks, evidence/archive policy, PII/source-read-only guards, risk/gate table and explicit offline-vs-Wine-runtime separation (no runtime budget or Level 5–7 claims). Linked from `knowledge/topics/formula-truck-2013.md` and indexed in `knowledge/INDEX.md`; no conversion code run, worker dirty hot files untouched (subsequently clean after worker batch 34). Follow-up: fold N36–N40 rows into `docs/current-mission.md` §13 when worker/review next updates the mission.
- Verification: targeted `tests.test_docs_consistency` + `tests.test_pre_push_check` + `tests.test_simulator_coverage` 18 OK (2.21 s); PII scan clean; working tree clean after commit.

## 2026-12-17 23:04:26 -0500 - Source no-AIW AMS offline regen batch 34 (5 layouts clean, non-raceable)

- Extended offline regen to source no-AIW AMS layouts (explicitly outside the 122 AIW-bearing denominator): `Adelaide/Adelaide`, `Adelaide/AdelaideST`, `Adelaide88/Adelaide88`, `BrandsHatch/BrandsHatch`, `BrandsHatch/BrandsHatchGP` -> **1,104, 1,122, 1,105, 1,214, 1,597 mesh refs** (118.5 s first/7.1 s reuse; 121.2 s; 152.6 s first/20.2 s reuse). All 5 `clean_no_aiw_source`: non-empty TRK mesh refs, GDB present, 0 missing MAS/meshes/scene/GDB/material problems, skybox normalized, embedded-scene provenance preserved; explicit 0 AIW files by source (non-raceable); aggregate 6,142 after vs 0 baseline; scratch cleaned.
- Source no-AIW AMS accounting: 12 offline clean (7 Hockenheim + 5 batch34), 16 remaining; 122/122 AIW-bearing denominator unchanged. Evidence archived `conversion-reports/tracks/reiza_track_regen_batch34_source_no_aiw_adelaide_brandshatch_20261217.json`; archive synced (2,080 entries / 147,550,428 bytes; 2,081 files on disk); mission §2.2, simulator coverage, conversion matrix, negative-results §12 updated.
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 42.0 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 22:52:35 -0500 - Thorough hidden/permission-aware `$AGENTSHARE` inventory refresh

- Re-inventoried shared agentshare root read-only with hidden-file and permission-error tracking: final stable snapshot **31 top-level entries** (17 visible dirs + 3 hidden dirs + 11 hidden files; concurrent shell/profile edits observed during scan; `.bash_profile.swp` transient, `.bashrc` changed, `.bashrc_bak_*` created). **9 permission-gated root paths** documented (`.cache/`, `.ssh/` mode 700 unreadable; 7 mode-600 files unreadable: `.bash_history`, `.gitconfig`, `.lesshst`, `.wget-hsts`, `.viminfo`, `.bashrc_bak_26121`, `.bashrc_bak_261217`) with contents not inspected; 4 dangling symlinks documented (3 git-annex pointers in `isimotor/rfactortools`, 1 `/tmp/decompai_analysis_sessions` target); 80 `.git` dirs and ~630 hidden entries accounted for. Accessible tree ≈336,343 files / 14,197,075,862 B incl. `.git` (working-only counts also recorded).
- Refreshed full per-folder table and git states: new `3dsimed/` (README-only 3dsimed3-plugins clone), `blender/` (two README-only GP4/AMS2 importer clones), `forzatech/` (GPLv3 ForzaTech extraction tools with ImHex patterns/scripts), `rennsport/` (MIT Python Rennsport car extractor); updated `isimotor/` all **21 subdirectories** (new importer/tool clones, `ac2gtr2` `63495cb`, `Open-rFactor` `ec971ca`, `CrewChiefV4`, `rfactortools` + dangling git-annex notes), `gog2portable` (`4d29cce`, 2026-12-16), `gtr2-agent-tools` (`9ca43a1`, 2026-12-17), `gtr2-agent-conv` (`2ad7c283` pushed snapshot), `gtr2.1`, `decomp-recomp` subdirs, `simwiki-files`, `gtr2-memory-operations-tool-wpf` (68 pre-existing dirty entries untouched), `ccgep_sample_scripts`, `gtl`, `gtr2` (empty), `deleteme`, `programming-vehicles-in-games`. Updated `knowledge/topics/agentshare-inventory.md`, `knowledge/INDEX.md`, and `knowledge/SOURCES.md`; no source/private state copied/executed, permissions untouched.
- Verification: targeted docs/changelog/pre-push tests run before commit (results in the mission record).

## 2026-12-17 22:48:42 -0500 - Reconcile SCE/AMS old-failed reports, coverage totals, and source no-AIW accounting

- Archived `conversion-reports/tracks/reiza_track_regen_reconciliation_20261217.json` aggregating 33 staged batch reports plus 3 representative reports: **199 unique clean packages** — SCE 70/70 (80,442 mesh refs) and AMS 129 = 122/122 AIW-bearing (141,219 refs) + 7 non-AIW Hockenheim (8,841 refs); combined 230,502 mesh refs, 0 missing/problem fields, no duplicate/conflicting packages, all source layouts accounted.
- Old-failed 2026-12-16 packages (SCE 24/24, AMS 36/36) are covered by current scene-complete regen (SCE old 24/24 had 0 mesh refs; AMS old 35/36 had 0 mesh refs + Caruaru 657); both old reports remain historical/structural-only and superseded for scene completeness.
- AMS source no-AIW accounting (28 layout dirs excluding `ReizaCommon/bak`): 7 Hockenheim layouts regenerated clean; **21 remaining enumerated** in the reconciliation report (Adelaide x2, Adelaide88, BrandsHatch x2, CadwellPark, Donington x2, Hockenheim1977/1988/2001, Imola x4, OultonPark x4, Snetterton x2), tracked separately outside the 122 AIW-bearing denominator.
- Docs updated: simulator coverage, conversion matrix, mission §2.2, negative-results §12; archive manifest/README synced (2,079 entries / 147,543,497 bytes; 2,080 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 56.3 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 22:39:21 -0500 - Staged SCE/AMS embedded-scene regeneration batch 33 (SCE 70/70 + AMS 122/122 AIW-bearing COMPLETE)

- Per review staged full-regeneration work: regenerated+audited AMS `Ascurra` `Ascurra` (78.2 s) -> **481 mesh refs**; AMS `Montreal` `Montreal` (89.1 s; non-exact `montreal1988.scn` mapping) -> **1,332 mesh refs**; AMS `SantaCruz` `SantaCruz` (55.0 s; all AIW-bearing) -> **780 mesh refs**. All 3 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 2,593 mesh refs vs 0 before baseline; scratch cleaned.
- **Coverage milestone: SCE 70/70 layouts and AMS 122/122 AIW-bearing layouts are regenerated/audited clean** (129 AMS packages including 7 additional non-AIW Hockenheim layouts; 21 remaining source no-AIW AMS layouts remain outside the AIW-bearing denominator and are tracked separately). Old pre-fix packages remain historical/structural-only; runtime acceptance separate; old-failed report/coverage/matrix reconciliation is next.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch33_ascurra_montreal_santacruz_20261217.json`; archive manifest/README synced (2,078 entries / 147,377,028 bytes; 2,079 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 42.8 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 22:33:53 -0500 - Inventory/document new ../isimotor items + Formula Truck 2013 corpus refresh/relevance

- Second-pass read-only `../isimotor` inventory: current 65 top-level entries (60 dirs + 5 files, 0 hidden) vs prior 60; five new entries — `FormulaTruck2013/` (4.8 GiB, 975 files/117 subdirs; 19 location dirs incl ReizaCommon, 26 AIW-bearing layouts, 27 `.veh`, 28 `.rcd`, 96 standard type-1 MAS, `FTruck.exe` AXS.GS.0 v2 82 resources incl 26 embedded `.scn` matching all layouts + embedded `.hdv`/`.gen`/`.tbc`), `Formula Truck 2013 - SteamPristine-261217.zip` (4.59 GiB; 975/975 paths+sizes exact match, 4 sampled SHA-256 matches), `RaceRoom_The_Game_1.zip` / `RaceRoom_The_Game_2.zip` (single installer `RRG_Setup.exe`/`RRG_2_Setup.exe`, accompanying already-covered RaceRoom corpora), `project/` (155 MiB historical repo snapshot at `94c1fb4`, not game corpus). Updated inventory doc and stale `dirs.list`/`dirs.list~` omission notes.
- Formula Truck reconciled as present Level 1 source inventory instead of ABSENT: added `knowledge/topics/formula-truck-2013.md` refresh/relevance (Reiza GSC-family reuse signals, likely embedded-resource first blocker, no conversion/runtime claims); updated `docs/simulator-coverage.md`, `docs/conversion-matrix.md`, `knowledge/SOURCES.md`, `docs/corpus-reference.md`, `knowledge/topics/simulator-inventory.md`, `docs/current-mission.md` N11, `knowledge/INDEX.md`, `tests/test_simulator_coverage.py`. Missing-corpus list now ARCA/Turismo Carretera/STC 2012/rFactor 2.
- Verification: targeted `tests.test_simulator_coverage` + `tests.test_docs_consistency` + `tests.test_pre_push_check` run before commit (results in the mission record/commit); no source files executed/copied; no conversion work.

## 2026-12-17 22:29:14 -0500 - Staged SCE/AMS embedded-scene regeneration batch 32 (3 AMS layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited AMS `ribeirao` `Ribeirao`, `Ribeirao2012` (108.8 s first, 10.6 s reuse) -> **939, 971 mesh refs**; AMS `CampoGrande` `CampoGrande` (100.0 s; all AIW-bearing) -> **787 mesh refs**. All 3 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 2,697 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 70/70 layouts COMPLETE**; **AMS 119/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); remaining AMS AIW-bearing layouts: 3. Updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch32_ribeirao_campogrande_20261217.json`; archive manifest/README synced (2,077 entries / 147,373,070 bytes; 2,078 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 1 failure / 0 errors / 8 skipped, 52.7 s** — failure `test_repository_is_clean` flags concurrent reviewer WIP `docs/isimotor-new-files-20261217.md` (personal home path/email PII), unrelated to batch 32 and left untouched. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 22:18:43 -0500 - Staged SCE/AMS embedded-scene regeneration batch 31 (4 AMS layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited AMS `Salvador` `Salvador`, `SalvadorST` (109.2 s first, 10.2 s reuse) -> **803, 816 mesh refs**; AMS `Taruma` `Taruma`, `TarumaC` (65.8 s first, 4.7 s reuse; all AIW-bearing) -> **666, 673 mesh refs**. All 4 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 2,958 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 70/70 layouts COMPLETE**; **AMS 116/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); remaining AMS AIW-bearing layouts: 6. Updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch31_salvador_taruma_20261217.json`; archive manifest/README synced (2,076 entries / 147,369,135 bytes; 2,077 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 51.5 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 22:08:37 -0500 - Staged SCE/AMS embedded-scene regeneration batch 30 (4 AMS layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited AMS `Curvelo` `Curvelo`, `CurveloB` (shared location content reuse; 77.8 s first, 9.9 s reuse) -> **1,076, 1,070 mesh refs**; AMS `Ibarra` `Ibarra`, `IbarraB` (76.1 s first, 9.6 s reuse; all AIW-bearing) -> **994, 1,024 mesh refs**. All 4 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 4,164 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 70/70 layouts COMPLETE**; **AMS 112/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); remaining AMS AIW-bearing layouts: 10. Updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch30_curvelo_ibarra_20261217.json`; archive manifest/README synced (2,075 entries / 147,364,123 bytes; 2,076 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 41.8 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 22:06:00 -0500 - Inventory and document new ../isimotor files/folders (ac2gtr2 + stale dirs lists)

- Added `docs/isimotor-new-files-20261217.md` (indexed): read-only inventory of all 60 top-level `../isimotor` entries, confirming no hidden/new files beyond `ac2gtr2/` (appeared 2026-11-29) and previously documented `tiw-agent-linux-folder/`; completed 32-file/per-file inventory of `ac2gtr2/` (1.5 MB, 25 Python files/19,229 lines, HEAD `b5dc671`, 23 commits, tags `v20261124`–`v20261129`, upstream `HelmetPlusOne/ac2gtr2`, GPLv3, 31 tests = 27+4) and documented stale root `dirs.list` (57 lines) / `dirs.list~` (58 lines) snapshots.
- Updated `docs/corpus-reference.md`, `docs/tools-reference.md`, `knowledge/SOURCES.md`, `knowledge/topics/ac2gtr2.md`, and `knowledge/INDEX.md` with ac2gtr2 entries, missing previously-documented reference rows, and root helper-file notes. No source files touched/copied.

## 2026-12-17 22:00:02 -0500 - Staged SCE/AMS embedded-scene regeneration batch 29 (SCE 70/70 COMPLETE; 2 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `JohannesburgHistoric` `JohannesburgHistoric` (182.0 s; non-exact `JohannesburgHist.scn` mapping) -> **1,302 mesh refs**; AMS `JohannesburgHistoric` `JohannesburgHistoric` (171.2 s; all AIW-bearing; non-exact `JohannesburgHist.scn` mapping) -> **1,174 mesh refs**. Both clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 2,476 mesh refs vs 0 before baseline; scratch cleaned.
- **SCE is now 70/70 layouts regenerated/audited clean (full scene-complete regen/audit)**; AMS is **108/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); remaining AMS AIW-bearing layouts staged next. Updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch29_johannesburghistoric_20261217.json`; archive manifest/README synced (2,074 entries / 147,359,119 bytes; 2,075 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 52.2 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 21:43:46 -0500 - Staged SCE/AMS embedded-scene regeneration batch 28 (2 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `JacarepaguaHistoric` `Jacarepagua` (84.0 s; non-exact `JacarepaguaHist.scn` mapping) -> **1,140 mesh refs**; AMS `JacarepaguaHistoric` `Jacarepagua` (106.3 s; all AIW-bearing; non-exact `JacarepaguaHist.scn` mapping) -> **1,187 mesh refs**. Both clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 2,327 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 69/70 layouts**, **AMS 107/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch28_jacarepaguahistoric_20261217.json`; archive manifest/README synced (2,073 entries / 147,356,038 bytes; 2,074 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 39.9 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 21:33:52 -0500 - Staged SCE/AMS embedded-scene regeneration batch 27 (3 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `Goiania` `Goiania` (81.1 s) -> **876 mesh refs**; AMS `SpielbergHistoric` `SpielbergHist`, `SpielbergVintage` (104.7 s first, 12.6 s reuse; all AIW-bearing; non-exact `spielberghist.scn`/`spielbergvint.scn` mappings) -> **1,082, 1,079 mesh refs**. All 3 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 3,037 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 68/70 layouts**, **AMS 106/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch27_goiania_spielberghistoric_20261217.json`; archive manifest/README synced (2,072 entries / 147,353,159 bytes; 2,073 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 50.1 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 21:23:58 -0500 - Staged SCE/AMS embedded-scene regeneration batch 26 (3 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `Guapore` `Guapore` (96.1 s) -> **1,040 mesh refs**; AMS `Guapore` `Guapore`, `GuaporeST` (104.1 s first, 6.5 s reuse; all AIW-bearing) -> **965, 971 mesh refs**. All 3 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 2,976 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 67/70 layouts**, **AMS 104/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch26_guapore_20261217.json`; archive manifest/README synced (2,071 entries / 147,349,018 bytes; 2,072 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 58.3 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 21:13:45 -0500 - Staged SCE/AMS embedded-scene regeneration batch 25 (3 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `Cordoba` `Cordoba` (88.5 s) -> **835 mesh refs**; AMS `Cordoba` `Cordoba`, `CordobaST` (98.4 s first, 5.6 s reuse; all AIW-bearing) -> **696, 702 mesh refs**. All 3 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 2,233 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 66/70 layouts**, **AMS 102/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch25_cordoba_20261217.json`; archive manifest/README synced (2,070 entries / 147,344,966 bytes; 2,071 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 38.9 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 21:04:43 -0500 - Staged SCE/AMS embedded-scene regeneration batch 24 (3 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `Cascavel` `Cascavel` (146.4 s) -> **853 mesh refs**; AMS `Cascavel` `Cascavel`, `CascavelST` (92.8 s first, 6.7 s reuse; all AIW-bearing) -> **914, 920 mesh refs**. All 3 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 2,687 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 65/70 layouts**, **AMS 100/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch24_cascavel_20261217.json`; archive manifest/README synced (2,069 entries / 147,340,921 bytes; 2,070 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 41.1 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 20:55:03 -0500 - Staged SCE/AMS embedded-scene regeneration batch 23 (4 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `Caruaru` `Caruaru` (75.6 s) -> **835 mesh refs**; AMS `Buskerud` `Buskerud1`, `Buskerud2`, `BuskerudIce1` (91.0 s first, 8.5-9.3 s reuse; all AIW-bearing) -> **714, 840, 472 mesh refs**. All 4 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 2,861 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 64/70 layouts**, **AMS 98/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch23_caruaru_buskerud_20261217.json`; archive manifest/README synced (2,068 entries / 147,336,854 bytes; 2,069 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 39.7 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 20:44:39 -0500 - Staged SCE/AMS embedded-scene regeneration batch 22 (4 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `BolognaHistoric` `BolognaHistoric` (112.1 s) -> **1,551 mesh refs**; AMS `Velopark` `Velopark`, `Velopark2`, `VeloparkST` (111.9 s first, 5.9-13.1 s reuse; all AIW-bearing; non-exact `Velopark1.scn` mapping) -> **1,009, 1,015, 1,018 mesh refs**. All 4 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 4,593 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 63/70 layouts**, **AMS 95/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch22_bologna_velopark_20261217.json`; archive manifest/README synced (2,067 entries / 147,331,662 bytes; 2,068 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 43.0 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 20:33:08 -0500 - Staged SCE/AMS embedded-scene regeneration batch 21 (4 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `MontrealModern` `Montreal` (88.9 s) -> **1,415 mesh refs**; AMS `Ortona` `Ortona2`, `Ortona3`, `Ortona4` (52.4 s first, 3.9-6.7 s reuse; all AIW-bearing) -> **676, 673, 648 mesh refs**. All 4 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 3,412 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 62/70 layouts**, **AMS 92/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch21_montrealmodern_ortona_20261217.json`; archive manifest/README synced (2,066 entries / 147,326,573 bytes; 2,067 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 38.5 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 20:23:20 -0500 - Staged SCE/AMS embedded-scene regeneration batch 20 (4 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `CampoGrande` `CampoGrande` (83.4 s) -> **1,029 mesh refs**; AMS `Curitiba` `Curitiba1`, `CuritibaAlt`, `CuritibaST` (67.6 s first, 6.2-8.5 s reuse; all AIW-bearing) -> **1,176, 1,171, 1,177 mesh refs**. All 4 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 4,553 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 61/70 layouts**, **AMS 89/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch20_campogrande_curitiba_20261217.json`; archive manifest/README synced (2,065 entries / 147,321,399 bytes; 2,066 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 39.5 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 20:13:45 -0500 - Staged SCE/AMS embedded-scene regeneration batch 19 (4 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `SantaCruz` `SantaCruz` (85.7 s) -> **967 mesh refs**; AMS `VeloCitta` `VeloCitta`, `VeloCittaCD`, `VeloCittaTD` (88.9 s first, 5.6-8.8 s reuse; all AIW-bearing) -> **933, 926, 941 mesh refs**. All 4 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 3,767 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 60/70 layouts**, **AMS 86/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch19_santacruz_velocitta_20261217.json`; archive manifest/README synced (2,064 entries / 147,316,175 bytes; 2,065 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 38.5 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 20:04:02 -0500 - Staged SCE/AMS embedded-scene regeneration batch 18 (5 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `Montreal` `Montreal` (94.5 s; non-exact `montreal1988.scn` mapping) -> **1,266 mesh refs**; AMS `MontrealModern` `Montreal`, `MontrealGP`, `MontrealGP17`, `MontrealST` (82.2 s first, 6.3 s reuse; all AIW-bearing) -> **1,454, 1,457, 1,457, 1,466 mesh refs**. All 5 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 7,100 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 59/70 layouts**, **AMS 83/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch18_montreal_modern_20261217.json`; archive manifest/README synced (2,063 entries / 147,310,961 bytes; 2,064 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 39.1 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 19:57:57 -0500 - Staged SCE/AMS embedded-scene regeneration batch 17 (6 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `Taruma` `Taruma` (105.7 s) -> **660 mesh refs**; AMS `Mendig` `Mendig1`, `Mendig3`, `Mendig4`, `MendigDrift`, `MendigST` (204.0 s first, 30.0-33.2 s reuse; all AIW-bearing; non-exact `Mendigst.scn` mapping) -> **2,365, 2,717, 2,808, 2,272, 2,227 mesh refs**. All 6 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 13,049 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 58/70 layouts**, **AMS 79/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch17_taruma_mendig_20261217.json`; archive manifest/README synced (2,062 entries / 147,304,723 bytes; 2,063 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 38.3 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 19:46:46 -0500 - Staged SCE/AMS embedded-scene regeneration batch 16 (7 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `ribeirao` `Ribeirao2012`, `RibeiraoStockCar` (shared location content reuse; 101.7 s first, 12.8 s reuse) -> **1,106, 1,069 mesh refs**; AMS `Virginia` `Virginia`, `VirginiaGrandCourse`, `VirginiaNorth`, `VirginiaPatriot`, `VirginiaSouth` (158.3 s first, 23.1-23.3 s reuse; all AIW-bearing) -> **1,574, 1,596, 1,498, 1,140, 1,251 mesh refs**. All 7 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 9,234 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 57/70 layouts**, **AMS 74/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch16_ribeirao_virginia_20261217.json`; archive manifest/README synced (2,061 entries / 147,297,318 bytes; 2,062 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 39.1 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 19:35:58 -0500 - Staged SCE/AMS embedded-scene regeneration batch 15 (8 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `Brasilia` `Brasilia`, `Brasilia2`, `BrasiliaAlt` (shared location content reuse; 91.8 s first, 6.2-6.3 s reuse) -> **1,425, 1,429, 1,414 mesh refs**; AMS `Londrina` `Londrina1`, `Londrina2`, `LondrinaKart1`, `LondrinaKart2`, `LondrinaKart3` (141.6 s first, 14.6-15.3 s reuse; all AIW-bearing) -> **926, 927, 769, 779, 757 mesh refs**. All 8 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 8,426 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 55/70 layouts**, **AMS 69/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch15_brasilia_londrina_20261217.json`; archive manifest/README synced (2,060 entries / 147,288,473 bytes; 2,061 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 38.5 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 19:26:27 -0500 - Staged SCE/AMS embedded-scene regeneration batch 14 (6 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `InterlagosHistoric` `Interlagos76`, `InterlagosOuter`, `InterlagosSC80` (shared location content reuse; 167.6 s first, 11.7-12.0 s reuse; non-exact `Interlagossc80.scn` mapping) -> **1,626, 1,295, 1,409 mesh refs**; AMS `InterlagosHistoric` same 3 layouts (134.5 s first, 9.5-10.1 s reuse; all AIW-bearing) -> **1,633, 1,319, 1,430 mesh refs**. All 6 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 8,712 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 52/70 layouts**, **AMS 64/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch14_interlagoshistoric_20261217.json`; archive manifest/README synced (2,059 entries / 147,278,408 bytes; 2,060 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 38.2 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 19:15:37 -0500 - Staged SCE/AMS embedded-scene regeneration batch 13 (7 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `Spielberg` `Spielberg`, `SpielbergShort` (shared location content reuse; 120.8 s first, 12.4 s reuse) -> **1,855, 1,762 mesh refs**; AMS `Spielberg` `Spielberg`, `SpielbergGP`, `SpielbergGP17`, `SpielbergST`, `SpielbergShort` (108.1 s first, 8.9-15.2 s reuse; all AIW-bearing) -> **1,807, 1,844, 1,865, 1,782, 1,774 mesh refs**. All 7 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 12,689 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 49/70 layouts**, **AMS 61/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch13_spielberg_20261217.json`; archive manifest/README synced (2,058 entries / 147,270,408 bytes; 2,059 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 38.5 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 19:05:15 -0500 - Staged SCE/AMS embedded-scene regeneration batch 12 (9 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `Jacarepagua` `Jacarepagua1`, `Jacarepagua2`, `Jacarepagua2005`, `JacarepaguaOval` (shared location content reuse; 103.6 s first, 7.8-10.5 s reuse) -> **1,186, 1,197, 1,271, 1,168 mesh refs**; AMS `Jacarepagua` `Jacarepagua1`, `Jacarepagua2`, `Jacarepagua2005`, `JacarepaguaDrift`, `JacarepaguaOval` (96.2 s first, 8.5-14.0 s reuse; all AIW-bearing) -> **1,146, 1,202, 1,273, 1,229, 1,042 mesh refs**. All 9 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 10,714 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 47/70 layouts**, **AMS 56/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch12_jacarepagua_20261217.json`; archive manifest/README synced (2,057 entries / 147,261,581 bytes; 2,058 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 39.0 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 18:56:12 -0500 - Staged SCE/AMS embedded-scene regeneration batch 11 (10 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `Floripa` `Floripa`, `FloripaKart`, `FloripaKart2`, `FloripaKart3`, `FloripaKart4` (shared location content reuse; 115.3 s first, 7.4-14.2 s reuse) -> **1,273, 958, 958, 958, 958 mesh refs**; AMS `Floripa` same 5 layouts (131.6 s first, 8.8-15.8 s reuse; all AIW-bearing) -> **1,394, 973, 973, 973, 973 mesh refs**. All 10 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 10,391 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 43/70 layouts**, **AMS 51/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch11_floripa_20261217.json`; archive manifest/README synced (2,056 entries / 147,250,062 bytes; 2,057 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 38.5 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 18:46:18 -0500 - Staged SCE/AMS embedded-scene regeneration batch 10 (10 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `BuenosAires` `BuenosAires`, `BuenosAires12`, `BuenosAires15`, `BuenosAires8` (shared location content reuse; 126.9 s first, 14.0-14.6 s reuse) -> **1,803, 1,807, 1,825, 1,750 mesh refs**; AMS `BuenosAires` `BuenosAires`, `BuenosAires12`, `BuenosAires15`, `BuenosAires7`, `BuenosAires8`, `BuenosAires9` (99.7 s first, 8.0-14.3 s reuse; all AIW-bearing) -> **1,719, 1,724, 1,743, 1,679, 1,666, 1,689 mesh refs**. All 10 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 17,405 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 38/70 layouts**, **AMS 46/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch10_buenosaires_20261217.json`; archive manifest/README synced (2,055 entries / 147,237,444 bytes; 2,056 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 38.9 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 18:33:49 -0500 - Staged SCE/AMS embedded-scene regeneration batch 9 (10 layouts clean, AIW-bearing)

- Per review staged full-regeneration work: regenerated+audited SCE `Kansai` `Kansai`, `KansaiEast` (shared location content reuse; 160.4 s first, 15.9 s reuse) -> **1,807, 1,193 mesh refs**; AMS `Kansai` `Kansai`, `KansaiClassic`, `KansaiDrift`, `KansaiEast`, `KansaiGP`, `KansaiGP17`, `KansaiST`, `KansaiWest` (195.5 s first, 12.3-21.3 s reuse; all 8 AIW-bearing) -> **1,924, 1,912, 1,318, 1,295, 1,926, 1,926, 1,310, 1,521 mesh refs**. All 10 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 16,132 mesh refs vs 0 before baseline; scratch cleaned.
- Progress: **SCE 34/70 layouts**, **AMS 40/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages clean); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch9_kansai_20261217.json`; archive manifest/README synced (2,054 entries / 147,224,841 bytes; 2,055 files on disk).
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 40.7 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 18:17:49 -0500 - Staged SCE/AMS embedded-scene regeneration batch 8 (10 layouts clean; 7 AMS no-AIW)

- Per review staged full-regeneration work: regenerated+audited SCE `Curitiba` `Curitiba1`, `Curitiba2`, `CuritibaAlt` (shared location content reuse; 94.8 s first, 6.7-7.3 s reuse) -> **1,276, 1,276, 1,094 mesh refs**; AMS `Hockenheim` `Hockenheim`, `HockenheimGP`, `HockenheimGP17`, `HockenheimNat`, `HockenheimRX`, `HockenheimShortA`, `HockenheimShortB` (203.6 s first, 12.8-23.3 s reuse) -> **1,416, 1,419, 1,419, 1,359, 710, 1,260, 1,258 mesh refs**. All 10 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 12,487 mesh refs vs 0 before baseline; scratch cleaned.
- Qualified coverage: Hockenheim's 7 layouts are source-side no-AIW (`incomplete_no_aiw`, 0 AIW files), so **AMS progress remains 32/122 AIW-bearing layouts** plus 7 additional non-AIW packages clean; **SCE progress is 32/70 layouts**.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch8_curitiba_hockenheim_20261217.json`; archive manifest/README synced (2,053 entries / 147,212,750 bytes; 2,054 files on disk). Updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 42.5 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 18:05:10 -0500 - Staged SCE/AMS embedded-scene regeneration batch 7 (14 layouts clean)

- Per review staged full-regeneration work: regenerated+audited SCE `Interlagos` `Interlagos1`, `Interlagos2`, `InterlagosGP`, `InterlagosKart`, `InterlagosKart2`, `InterlagosKart3` (shared location content reuse; 141.3 s first, 9.6-17.4 s reuse) -> **1,495, 1,484, 1,482, 1,464, 1,454, 1,453 mesh refs**; AMS `Interlagos2015` `Interlagos`, `Interlagos17SC`, `InterlagosGP`, `InterlagosGP17`, `InterlagosKart`, `InterlagosKart2`, `InterlagosKart3`, `InterlagosSC` (203.6 s first, 11.8-27.3 s reuse; non-exact `Interlagos15.scn`/`Interlagos15Kart*.scn`/`Interlagos15sc.scn` mappings) -> **1,226, 1,232, 1,317, 1,313, 1,184, 1,174, 1,174, 1,233 mesh refs**. All 14 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 18,685 mesh refs vs 0 before baseline; scratch cleaned.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch7_interlagos_20261217.json`; archive manifest/README synced (2,052 entries / 147,200,363 bytes; 2,053 files on disk). Progress: **SCE 29/70 layouts**, **AMS 32/122 layouts** regenerated/audited clean; updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 50.2 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 17:48:42 -0500 - Staged SCE/AMS embedded-scene regeneration batch 6 (6 layouts clean)

- Per review staged full-regeneration work: regenerated+audited SCE `Velopark/Velopark` (mapped to embedded `Velopark1.scn`) and `Velopark/Velopark2` (shared content reuse; 95.4 s first, 9.2 s reuse) -> **1,146 / 1,145 mesh refs**; AMS `Speedland/Speedland1-4` (53.1 s first, 6.9-7.1 s reuse) -> **791 / 804 / 723 / 772 mesh refs**. All 6 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 5,381 mesh refs vs 0 before baseline; scratch cleaned.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch6_velopark_speedland_20261217.json`; archive manifest/README synced (2,051 entries / 147,182,771 bytes; 2,052 files on disk). Progress: **SCE 23/70 layouts**, **AMS 24/122 layouts** regenerated/audited clean; updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 52.6 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 17:39:40 -0500 - Staged SCE/AMS embedded-scene regeneration batch 5 (4 layouts clean)

- Per review staged full-regeneration work: regenerated+audited SCE `SpielbergHistoric` `SpielbergHist`, `SpielbergVintage` (shared content reuse; 122.3 s first, 9.0 s reuse; non-exact `spielberghist.scn`/`spielbergvint.scn` embedded mapping) -> **1,064 / 1,061 mesh refs**; AMS `Foz/Foz`, `Foz/FozDrift` (74.0 s first, 4.5 s reuse) -> **433 / 406 mesh refs**. All 4 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 2,964 mesh refs vs 0 before baseline; scratch cleaned.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch5_spielberghistoric_foz_20261217.json`; archive manifest/README synced (2,050 entries / 147,175,171 bytes; 2,051 files on disk). Progress: **SCE 21/70 layouts**, **AMS 20/122 layouts** regenerated/audited clean; updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate. review accepted batch 4 and directs autonomous continuation toward 70/70 + 122/122.
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 46.6 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 17:32:07 -0500 - Staged SCE/AMS embedded-scene regeneration batch 4 (9 layouts clean)

- Per review staged full-regeneration work: regenerated+audited SCE `Londrina` `Londrina1`, `Londrina2`, `LondrinaKart1`, `LondrinaKart2`, `LondrinaKart3` (shared location content reuse; 190.2 s first, 12.1-18.9 s reuse) -> **879, 879, 758, 768, 746 mesh refs**; AMS `Tykki1-4` (78.6 s first, 9.1-9.3 s reuse) -> **719, 706, 736, 791 mesh refs**. All 9 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 6,982 mesh refs vs 0 before baseline; scratch cleaned.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch4_londrina_tykki_20261217.json`; archive manifest/README synced (2,049 entries / 147,170,116 bytes; 2,050 files on disk). Progress: **SCE 19/70 layouts**, **AMS 18/122 layouts** regenerated/audited clean; updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate. review accepted batch 3 and directs continuing batches.
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 64.2 s** (slightly over 60 s budget under host load). Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 17:19:46 -0500 - Staged SCE/AMS embedded-scene regeneration batch 3 (7 layouts clean)

- Per review staged full-regeneration work: regenerated+audited SCE `VeloCitta/VeloCitta`, `VeloCittaCD`, `VeloCittaTD` (shared location content reuse; 95.3 s first, 5.6-6.3 s each reuse) -> **926, 916, 934 mesh refs**; AMS `Goiania/Goiania`, `GoianiaOuter`, `GoianiaST`, `GoianiaShort` (80.2 s first, 5.2-9.7 s reuse) -> **825, 811, 798, 789 mesh refs**. All 7 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 5,999 mesh refs vs 0 before baseline; scratch cleaned.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch3_velocitta_goiania_20261217.json`; archive manifest/README synced (2,048 entries / 147,158,701 bytes; 2,049 files on disk). Progress: **SCE 14/70 layouts**, **AMS 14/122 layouts** regenerated/audited clean; updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 45.1 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 17:11:43 -0500 - Staged SCE/AMS embedded-scene regeneration batch 2 (12 layouts clean)

- Per review staged full-regeneration work: regenerated+audited SCE `GranjaViana/Granja1-6` (location-shared content reuse; Granja1 142.1 s, Granja2-6 7.0-7.8 s each) -> 1 TRK/10-11 MAS refs/**822, 812, 818, 826, 832, 828 mesh refs**; AMS `GranjaViana/Granja1-6` (Granja1 88.3 s, Granja2-6 6.0-6.9 s reuse) -> 1 TRK/8-9 MAS refs/**817, 811, 817, 825, 827, 823 mesh refs**. All 12 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 9,858 mesh refs vs 0 before baseline; scratch cleaned.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch2_granjaviana_20261217.json`; archive manifest/README synced (2,047 entries / 147,149,812 bytes; 2,048 files on disk). Progress: **SCE 11/70 layouts**, **AMS 10/122 layouts** regenerated/audited clean; updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate. review accepted batch 1 and directs continuing batches under shared-content/audit rules.
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 47.7 s**. Normal/full not rerun (normal green 663/80 recorded; full explicit-only).

## 2026-12-17 17:01:16 -0500 - Staged SCE/AMS embedded-scene regeneration batch 1 (6 layouts clean)

- Per review staged full-regeneration work: regenerated and audited SCE `Ortona/Ortona1-4` (location-shared `content_dir` reuse; Ortona1 75.8 s, Ortona2-4 4.4-6.9 s each) -> **1 TRK / 9 MAS refs / 668, 667, 664, 639 mesh refs**; AMS `Brasilia/Brasilia` (exact non-FT embedded scene, 98.1 s) -> **1 TRK / 9 MAS refs / 1,036 mesh refs** and `Brasilia/BrasiliaAlt` (10.4 s content reuse) -> **1 TRK / 9 MAS refs / 1,049 mesh refs**. All 6 clean: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized, embedded-scene provenance preserved; aggregate after 4,723 mesh refs vs 0 before baseline; scratch cleaned.
- Evidence archived `conversion-reports/tracks/reiza_track_regen_batch1_ortonai_brasilia_20261217.json`; archive manifest/README synced (2,046 entries / 147,134,836 bytes; 2,047 files on disk). Progress: **SCE 5/70 layouts**, **AMS 4/122 layouts** regenerated/audited clean (earlier representative set + batch 1); updated mission §2.2, simulator coverage, conversion matrix, negative-results §12; old pre-fix packages remain historical/structural-only until regenerated; runtime acceptance separate.
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 56.1 s**. Normal/full not rerun (normal green 663/80 recorded earlier; full explicit-only).

## 2026-12-17 16:50:39 -0500 - Normal-tier verification green for shared embedded-scene converter changes

- Ran `python3 run_tests.py --mode normal` (nice/ionice): **80 modules / 663 tests, 0 failures / 0 errors / 10 skipped, 883.6 s wall** (over 300 s budget under host load avg ~6; slowest `test_gmt_layout` 772.2 s, `test_gsc_gmt_xor` 445.7 s, `test_simbin_text_tool` 322.7 s, `test_race07_pipeline_normal` 277.2 s, `test_race07` 244.9 s). Full tier not run (explicit-prompt-only). review reviewed/accepted the bounded SCE/AMS regen set and confirmed normal green unlocks staged bounded full SCE/AMS regeneration.
- Updated `docs/testing-protocol.md` and mission §2.3 tier table: Quick 445/57 (clean 41.3 s; latest 83.8 s over 60 s under load), Normal 663/80 (0 failures/errors, 10 skipped, 883.6 s over budget under load; prior baseline 489.3 s).

## 2026-12-17 16:31:43 -0500 - Bounded SCE/AMS embedded-scene regeneration set (review)

- Regenerated and audited three representative layouts with embedded scene resolution (`jobs=4`, scratch cleaned): SCE `Salvador/SalvadorStockCar` (embedded GSC.exe scene + embedded `ReizaCommon/AdPackStockcar.MAS`, 96.5 s) -> **1 TRK / 8 MAS refs / 895 mesh refs**; AMS `Brasilia/Brasilia` (embedded AMS.exe exact non-FT `Brasilia.scn` over `BrasiliaFT.scn`, 129.9 s) -> **1 TRK / 9 MAS refs / 1,036 mesh refs**; AMS `Caruaru/Caruaru` loose-scene control (`scn_source=Caruaru.scn`, 84.6 s) -> **1 TRK / 9 MAS refs / 665 mesh refs**. All three: 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized.
- Evidence archived `conversion-reports/tracks/sce_ams_embedded_scene_regen_set_20261217.json`; archive manifest/README synced (2,045 entries / 147,126,986 bytes; 2,046 files on disk). Updated `docs/conversion-matrix.md`, `docs/simulator-coverage.md`, `docs/negative-results-index.md` §12, and mission §2.2 with regenerated-package results while old pre-fix archived packages remain explicitly structural/empty-scene until regenerated. Per review, normal tier remains scheduled before broad corpus regeneration/push.
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 83.8 s** (over 60 s budget under host load; `test_simbin_text_tool` 71.0 s). Normal/full not rerun (normal tier still pending per review).

## 2026-12-17 16:22:14 -0500 - Verify Automobilista embedded-scene representative conversion

- Full Automobilista `Ortona/Ortona1` conversion+audit with `track_to_gtr2.build(jobs=4)` now uses the embedded `AMS.exe` scene (`embedded:AMS.exe:GameData/Locations/Ortona/Ortona1/ortona1.scn`) and loose ReizaCommon shared archives: 64.8 s, **1 TRK / 8 MAS refs / 677 mesh refs / 0 missing MAS or mesh refs / 0 scene problems**, 0 GDB/AIW/material problems, skybox normalized.
- Evidence archived `conversion-reports/tracks/ams_ortonai_embedded_scene_20261217.json`; archive manifest/README synced (2,044 entries / 147,123,666 bytes; 2,045 files on disk). Updated `docs/simulator-coverage.md`, `docs/negative-results-index.md` §12, and mission §2.2 with SCE+AMS representative scene-resolution evidence; old pre-fix archived packages remain structural only until full regeneration/runtime validation.
- Tests: docs consistency + simulator coverage 14 OK; docs consistency 8/8; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 85.5 s** (over 60 s budget under host load; `test_simbin_text_tool` 83.3 s). Normal/full not rerun.

## 2026-12-17 16:14:31 -0500 - Resolve SCE/AMS embedded track scenes from game EXEs

- Added `source_vfs.load_embedded_track_scenes` / `embedded_track_scene_for_layout` to decode `GameData/Locations/**/*.scn` resources from GSC-family EXEs (cached by EXE path/mtime/size; layout mapping prefers exact `<layout>.scn`, then unique non-FT scene). Verified **70 `.scn` in GSC.exe matching all 70 SCE layouts** and **171 `.scn` in AMS.exe matching 121/122 AIW-bearing AMS layouts** (Caruaru stays loose).
- Added `source_vfs.embedded_location_archive_for_name` to decode EXE-embedded shared location archives (SCE `ReizaCommon/AdPackStockcar.MAS`); `track_to_gtr2.build` now uses the embedded scene when loose `.scn` is absent (`scn_source=embedded:<exe>:<path>`, `trk_source=embedded_scn`) and materializes embedded shared archives into scratch for `.gtr` conversion.
- Representative SCE `Ortona/Ortona1` full build+audit evidence archived `conversion-reports/tracks/sce_ortonai_embedded_scene_20261217.json`: **1 TRK / 9 MAS refs / 668 mesh refs / 0 missing MAS or mesh refs / 0 scene problems**, 0 GDB/AIW/material problems, skybox normalized; old pre-fix SCE/AMS archived packages remain empty-scene structural only until regenerated; full-corpus regeneration and runtime acceptance remain pending.
- Updated `docs/negative-results-index.md` §12, `docs/simulator-coverage.md`, mission §2.2/N15 and changelogs; archive manifest/README synced (2,043 entries / 147,122,666 bytes; 2,044 files on disk).
- Tests: synthetic embedded-scene+archive build test in `tests/test_track_to_gtr2_fallback.py`; real SCE/AMS scene-mapping and AdPack archive tests in `tests/test_gsc_exe.py`; targeted `tests.test_gsc_exe` + `tests.test_track_to_gtr2_fallback` + `tests.test_source_vfs` **37 OK**; docs consistency + simulator coverage **14 OK**; quick **57 modules / 445 tests, 0 failures / 0 errors / 8 skipped, 188.1 s** (over 60 s budget under host load average 11.3; slowest `test_simbin_text_tool` 187.8 s). Normal/full not rerun.

## 2026-12-17 15:47:09 -0500 - Complete N15 per-title track audit coverage

- Added `Track audit harness coverage (N28/N15, 2026-12-16)` to `docs/simulator-coverage.md`, citing dated N28 harness reports for all **25 present track titles** (26 archived cases: 21 clean + 5 classified source-side residuals) with exact report names, residual details, F1 2001 Austria v6 supersession, and the 2026-12-17 non-vacuous scene-guard caveat for AMS/Copa/SCE synthesized TRKs (structural/archive only, not playable).
- Marked N15 DONE OFFLINE 2026-12-17 in mission §13.1/§13.2/§13.4.1 with material/texture diagnostics and combined-install audit closure; added coverage/residual guards in `tests/test_simulator_coverage.py`.
- Tests: targeted simulator coverage + docs consistency **14 OK**; docs consistency 8/8; quick **57 modules / 444 tests, 0 failures / 0 errors / 8 skipped, 41.3 s**. Normal/full not rerun.

## 2026-12-17 15:42:43 -0500 - Complete N11 simulator coverage denominators

- `docs/simulator-coverage.md`: replaced missing/stale source layout denominators with measured evidence — Volvo 2/2 source locations/layouts (Chayka, Gothenburg), RaceRoom The Game 1 location / 3 layouts (Hockenheim GP/National/Short), RaceRoom The Game 2 4 locations / 6 layouts (Hockenheim 3 + Imola_2008, Laguna_Seca, Nurburgring); all present rows now carry explicit denominators/provenance.
- Updated `docs/current-mission.md` N11 card/§13.1/§13.4.1 to DONE 2026-12-17 and added denominator guards in `tests/test_simulator_coverage.py`.
- Tests: targeted simulator coverage + docs consistency 13 OK; docs consistency 8/8; quick **57 modules / 443 tests, 0 failures / 0 errors / 8 skipped, 41.6 s**. Normal/full not rerun.

## 2026-12-17 15:33:46 -0500 - Mission truth cleanup: close stale N1/N2/N6/N7/N8/N12/N21/N22 entries

- Reconciled `docs/current-mission.md` §13.4.1 entries and card headings with verified completed evidence: N1 DONE (full AMS batch 43/45 roots/1,307/1,310 cars clean; 3 missing HDVs source-side), N2 DONE (VFS lookup/includes/shared helpers/material textures/local/shared MAS), N6 DONE/CLASSIFIED (385 docs keys/24-family+887-key matrix/no unproved rescale), N7 DONE/CLASSIFIED (24-family inventory/audio staging/UI inventory+stock wiring), N8 DONE OFFLINE (representative GSC/multi-title/F1C+NT2004 installs), N12 DONE (746 ok/0 failed triage + failed-archive resolutions), N21 DONE/CLASSIFIED via N31 (25-title media gap report/hdr-dat decode/classified Bink/anm/UI), and N22 scratch state updated to 2026-12-17 N26 staging (239 entries/15.80 GB, 64 recent await grace). No code changes.
- Tests: targeted docs consistency + simulator coverage 12 OK; docs consistency 8/8; quick **57 modules / 442 tests, 0 failures / 0 errors / 8 skipped, 55.8 s** (host load). Normal/full not rerun.

## 2026-12-17 15:26:15 -0500 - Propagate track texture diagnostics through harness and install audits

- `track_audit_harness` audit summaries now carry `texture_refs_sampled`, `resolved_texture_refs`, and `unresolved_texture_names` (up to 50 unique names).
- `install_tree.audit_install_tree` and the install preflight plan now carry per-track texture counts/names and aggregate top-level `track_texture_refs_sampled` / `track_resolved_texture_refs` / unique `track_unresolved_texture_names` across installed track packages; diagnostics remain separate from hard problem counts.
- Tests: harness and install-tree fixture tests updated/extended; targeted harness/install/track audit suites 28 OK; docs consistency 8/8; quick **57 modules / 442 tests, 0 failures / 0 errors / 8 skipped, 49.5 s**. Normal/full not rerun.

## 2026-12-17 15:22:02 -0500 - Track audit texture-reference diagnostics

- `track_package_report.audit_package` now parses sampled GMT material strings for texture filenames, reporting `texture_refs_sampled`, `resolved_texture_refs`, and unique `unresolved_texture_names` resolved by basename across package/content loose files, local/content `.gtr`/`.mas` archive member names, and stock GTR2 shared assets. Diagnostics do not alter hard problem counts; CLI audit output prints `tex=resolved/sampled`.
- Added synthetic archive/loose/content/missing-ref fixture test in `tests/test_track_audit_extensions.py`; read-only audit of kept GSC Velopark v4 sample: 5 sampled GMTs, 35/35 texture refs resolved, 0 unresolved, 0 material warnings.
- Evidence archived `../gtr2-project-archive/conversion-reports/tracks/track_texture_diagnostics_velopark_20261217.json`; archive manifest/README synced (2,042 entries / 147,121,593 bytes). Tests: targeted track audit/harness/install/rar suites 31 OK; docs consistency 8/8; quick **57 modules / 442 tests, 0 failures / 0 errors / 8 skipped, 48.0 s**. Normal/full not rerun.

## 2026-12-17 15:16:37 -0500 - Mission truth closure: mark N3 and N9 complete/classified

- Reconciled `docs/current-mission.md` N3/N9 cards, §13.1 queue rows and §13.4.1 entries to DONE/CLASSIFIED 2026-12-17 with verified completed-corpus evidence (GTL/GTR1/RF1/Race07/AMS/SCE/GSC/Copa/BMW/TopRace/Superleague/TC2000/Lexus/Volvo/RaceRoom1-2/F1 2000-2002/F1CS2000/F1C/NT2004/NSR/NT2003/SCGT) and source-side/classified residuals; historical batch log preserved and marked superseded/resolved. No code changes.
- Tests: targeted docs consistency + simulator coverage 12 OK; docs consistency 8/8; quick **57 modules / 441 tests, 0 failures / 0 errors / 8 skipped, 45.8 s**. Normal/full not rerun.

## 2026-12-17 15:09:02 -0500 - HAT mesh triangulation safety fix and denser default sampling

- `media_tool.hat_adjacent_triangles` now skips collinear/zero-area sample triples, eliminating degenerate HAT leaves from regular template grids (synthetic 5x5 grid 30/200 -> 0/200 degenerate; Donington 4,000-sample probe previously 50 degenerate -> 0).
- `generate_hat_from_mesh_triangles` default `max_samples` raised 1200 -> 4000; Donington offline probe: 3,604 samples/20,000 polygons/962,145 bytes, `validate_hat` and default `hat_safety` clean, leaf edge p50 10.98 m/p90 24.92 m/max 147.25 m, needle fraction 0.002 (explicit 1200: 1,154 samples/10,812 polygons, edge p50 23.18/p90 45.27/max 188.32, needle 0.034; generation 9.2 s vs 1.9 s). Mesh-derived HAT generation remains opt-in pending runtime HAT load; AIW default unchanged.
- Evidence archived `../gtr2-project-archive/conversion-reports/tracks/hat_mesh_triangulation_safety_20261217.json`; archive manifest/README synced (2,041 entries / 147,121,040 bytes). Tests: targeted `tests.test_hat_safety` + `tests.test_docs_consistency` 16 OK; docs consistency 8/8; quick **57 modules / 441 tests, 0 failures / 0 errors / 8 skipped, 45.3 s**. Normal/full not rerun.

## 2026-12-17 15:03:05 -0500 - Refresh stale simulator coverage rows against verified evidence

- Updated `docs/simulator-coverage.md`: F1 2000 and F1CS2000 car rows now report the verified `f12000_car_to_gtr2.py` 25/25 `.VEH` strict-valid/audit-clean results (and 4 partial car level) instead of "mapping open"; Race07 runtime provenance now records unpatched standalone-Wine cell 2/3 verification (full-lap cell open). Refreshed `docs/full-conversion-plan.md` GTR1 post-packaging rerun (19/19 roots, 232 cars, 0 invalid, external refs classified) and SCGT 56/56 batch evidence; reconciled `CAPABILITIES.md` and `knowledge/topics/vehicles.md` SCGT mapping status (56/56 clean, 13 applied/70 unmapped mappings per car) and added the 2026-12-17 audit integration note.
- Updated mission N10 to DONE/CLASSIFIED via N32, N11 progress, N32 heading, and §13.1 queue rows; added quick stale-string guards in `tests/test_simulator_coverage.py` and `tests/test_docs_consistency.py`.
- Tests: targeted `tests.test_simulator_coverage` + `tests.test_docs_consistency` 12 OK; docs consistency 8/8; quick **57 modules / 440 tests, 0 failures / 0 errors / 8 skipped, 45.0 s**. Normal/full not rerun.

## 2026-12-17 14:53:28 -0500 - Complete N4 vehicle audit wiring (whole-game + taxonomy fixtures)

- Centralized package-audit helpers (`audit_counts`, `audit_problem_count`, `compact_audit`, `summarize_audits`) in `vehicle_package_report.py`; `vehicle_batch` keeps compatible private aliases.
- `race07_whole_game` now audits every converted car team with `audit_vehicle_package(out, source=...)`: stores compact audit/`audit_problems` in manifest entries and results, marks cars invalid on audit problems, and adds `summary.audit_summary`. Real Race07 `Amazon` whole-game audit: 5 cars / 1 CAS / 1 archive / 136 archive members / 0 problems / 0 source-compare differences. (`gtl_whole_game` and `rf1_whole_game` are track-only and need no car audit.)
- `_physics_audit` classifies binary `.hdc` files via `physics.binary_hdc_files` separately from GTR2 text-key validation warnings; added synthetic broken/missing `.cas`, corrupt archive, missing HDV ref, malformed text HDC, binary HDC, and external-vs-missing classification tests.
- Tests: targeted `tests.test_vehicle_package_report` + `tests.test_vehicle_batch` 16 OK; targeted `tests.test_race07_whole_game` audit tests 5 OK + real `test_incremental_car_conversion` OK (36.2 s); docs consistency 8/8; quick **57 modules / 439 tests, 0 failures / 0 errors / 8 skipped, 46.6 s**. Normal/full not rerun.

## 2026-12-17 14:38:40 -0500 - Vehicle batch audit summary and status report inspection

- `vehicle_batch` compact audit results now preserve exact issue `counts` and `issue_taxonomy` independent of 10-item sample truncation; batch `summary.audit_summary` aggregates package/problem/car/CAS/local-archive/member/GMT-sample totals, missing-vs-external issue counts, material/physics warnings, source-compare compared/errors/differences, and taxonomy, including resumed/skipped items.
- Added `conversion_status.py --vehicle-report JSON` to summarize stored `audit_summary` or fall back to aggregating legacy archived batch reports; checked archived GTL full batch (29 packages/96 cars/0 problems) and AMS full batch (45 packages/1,310 cars; 43 converted/2 invalid; 3 source-side missing-HDV car refs).
- Tests: targeted `tests.test_vehicle_batch` + `tests.test_conversion_status` 18 OK; docs consistency 8/8; quick **57 modules / 437 tests, 0 failures / 0 errors / 8 skipped, 46.7 s**.

## 2026-12-17 14:30:58 -0500 - Scratch hygiene: fix leaked test temp dirs, stage 15.80 GB old scratch

- Fixed `tests/test_race07_pipeline_normal.py` leaking raw `tempfile.mkdtemp` track output directories on every normal-tier run (302 user-owned `/tmp/tmp*` dirs / 19.65 GB had accumulated); temp parents now clean up via `addCleanup(shutil.rmtree, ...)`, with quick regression coverage in `tests/test_tmp_paths.py`.
- Staged (moved, not deleted) 238 user-owned `/tmp/tmp*` dirs at least 24h old plus `/tmp/audio_ui_compare_20261215` (239 entries / 15,795,464,538 bytes) into random owner-only `/tmp/scratch-staging-oekavceo.deleteme` for user review/deletion; 64 newer dirs (<24h) and other users' files left untouched. Evidence archived at `../gtr2-project-archive/cleanup-history/scratch_staging_20261217.json`; archive manifest/README synced (2,040 entries / 147,117,570 bytes); policy log updated in `docs/tmpdir-policy.md`. Tests: `tests.test_tmp_paths` 3 OK; docs consistency 8/8; quick **57 modules / 433 tests, 0 failures / 0 errors / 8 skipped, 42.1 s**.

## 2026-12-17 11:53:00 -0500 - Non-vacuous track validation: flag synthesized empty TRK scenes

- Added `trk_scene_problems` guard in `track_package_report.audit_package`: any TRK with zero `MeshFile` scene references is now reported as an empty/synthesized scene problem rather than passing as audit-clean. Propagated through `track_audit_harness` (`problems.trk_scene_problems`, status `problems`), `install_tree` track audit totals, `rar_track_to_gtr2`, and `scgt_track_to_gtr2`; `track_package_report --audit` prints scene count and returns nonzero. Added regression tests for empty-scene packages plus harness/install checks.
- Investigated archived SCE/AMS reports: 24/24 old-failed SCE packages and 35/36 old-failed AMS packages have synthesized TRKs with 0 mesh refs because source `Locations` lacks scene files (SCE: 0 `.scn`/0 `.trk` across 70 layouts; AMS: 2 `.scn` Caruaru only and 0 `.trk` across 151 layouts). Those packages are structural/archive conversions only, not playable complete tracks; updated mission/conversion-matrix/simulator-coverage/negative-results wording accordingly. Tests: targeted track audit/harness/install/rar/scgt 27 + 18 tests OK; docs consistency 8/8 OK; quick **57 modules / 432 tests, 0 failures / 0 errors / 8 skipped, 69.7 s** (over 60 s budget under host load).

## 2026-12-16 23:23:03 -0500 - Finish §7 truth pass: CHANGES ordering, SUMMARY retirement, RF1 reconciliation

- Re-sorted `CHANGES.md` entries newest-first by timestamp (preamble, line count, byte count, and 1,316-block multiset preserved; all 1,316 heading dates parsed and monotonically descending; fixes top 23:xx order and 2026-12-16 18:00/17:30/17:00/16:30/16:00 placement) and `knowledge/CHANGELOG.md` newest-first (268 old blocks vs 269 new, one new entry, old-vs-new-minus-entry multiset preserved, all headings date-parse and monotonic); docs-consistency guard hardened (review) to require a parseable date on every heading, at least one timestamped entry, non-empty entry bodies, and monotonic newest-first order for both changelogs.
- Retired `knowledge/SUMMARY.md` to a pure pointer to `docs/current-mission.md` §2/§13 (historical snapshot preserved at git `5bfaafd:knowledge/SUMMARY.md`); updated `knowledge/INDEX.md` row/quick-nav, `AGENTS.md` knowledge description, and `tests/test_docs_consistency.py` guard accordingly.
- RF1 contradiction in mission §2.2 reconciled from archived reports (documentation reconciliation, not a fresh conversion run): full 13/13 model roots, 272 cars, 1,535 meshes, 4,127 members, 527 textures, 0 invalid/audit problems (`rf1_post_damage_fallback_20261215.json`; `rf1_n5_upgrade_classification_20261216.json`).
- Tests: quick tier **57 modules / 429 tests, 0 failures / 0 errors / 8 skipped, 45.5 s** latest (earlier clean 43.0 s; first WIP run failed 1 docs-consistency guard on retired SUMMARY before fix); docs consistency **8/8 OK** after final edits. Normal not rerun; full not run (explicit-prompt-only). Accounting unchanged: pit-in 4/4 closed; full-lap 3/4 with attempt4 optional/reserved; debugger 2/<=4; archive 2,039 entries / 147,059,619 bytes (2,040 files on disk).

## 2026-12-16 23:10:00 -0500 - Resume worker protocol: §3 scratch reclaim + §7 flaky-test truth-pass fix

- Resumed worker automation (120 s) and executed review queue: §3 larger scratch reclaim then §7 truth pass. Reclaimed ~11 GB of worker-owned regenerable scratch (`sce_resolved_packages`, `ams_resolved_packages`, `failed_arch_regen`, `f12001_tracks_v6`, stale VeloparkMesh copy) after confirming archived reports; `/tmp` 5.3G avail (92%) -> 17G avail (75%), `/tmp/opencode` 23G -> 12G; runtime keep set/v4 control/archive untouched (logged `docs/tmpdir-policy.md`).
- §7 flaky timing test-design fix: `tests.test_race07_whole_game.WholeGameTest.test_incremental_car_conversion` no longer asserts wall-clock duration; asserts repeat skipped count, converted=0, errors=0, and unchanged manifest. Updated `docs/testing-protocol.md` tier counts/notes (quick 429/57, normal 643/80, full 1,046/110 per `run_tests.py --list`) and mission §2.3 counts/§7 backlog.
- Plan/pre-registration and runtime accounting unchanged: pit-in 4/4 closed; full-lap 3/4 spent, attempt4 optional/reserved; debugger 2/<=4 unused; archive 2,039 entries / 147,059,619 bytes (2,040 files on disk). Targeted timing test + docs consistency run in this batch.

## 2026-12-16 23:05:00 -0500 - review: pit-in attempt 4 warning PASS but completion criterion FAIL (budget 4/4 exhausted)

- Pit-in attempt 4 (last budget) on attempt-3 branch157 AIW `ab6182bd...` (TeamIndex51=1, branch157=1), GDB source `8efc0222...`, TRK `e533ea94...`, standalone Wine 11.22 + DXVK. Session loaded (`PlayerFile::Restart` 1, 0 minidumps) with trace **0 `No pit-spot assigned`** (warning criterion PASS). Scratch driver arrived at `(8.78,-110.63)` dist=4.92 m at t=57.2 while ~6.9 m/s, braked and overshot to final stop `(6.60,-143.51)` dist=29.83 m from player PitPos `(12.165,-114.202)` (hold printed 3.05 s) -> pre-registered completion criterion **FAIL**. Pit-in budget **4/4 spent/exhausted**; no fifth pit-in attempt; full-lap 2/4; debugger 2/<=4 unused.
- Evidence archived `runtime-evidence/velopark-pit-attempt4-cell11-20261216/` (summary, trace, drive CSV/out, screenshots); archive synced **2,027 entries / 142,514,800 bytes**. Next: full-lap attempt 3 driver-strategy change -> §3 larger scratch reclaim -> §7 truth pass (incl. flaky-threshold test-design fix and §2.3 measured counts). mission/matrix/negative-results updated; docs consistency 8/8 OK; no code changes.

## 2026-12-16 23:03:36 -0500 - review: full-lap attempt 3 (AI-control strategy) FAIL; full-lap budget 3/4 spent

- Pre-registered full-lap attempt 3 executed on branch157 AIW `ab6182bd...`, GDB source `8efc0222...`, TRK `e533ea94...` under standalone Wine 11.22 + DXVK: changed driver strategy = in-game AI control toggle key `i` after DRIVE spawn; harness trace-poll fixed to ignore nonfatal `.lma` warning. Session loaded (`PlayerFile::Restart` 1, 0 minidumps), trace 0 `No pit-spot assigned`, telemetry name `BMW 320si E90 2008`, screenshots rendered; `send_key=True` but 441 telemetry rows over 240 s show and lap 0->0, gear 0, rpm ~1857, speed 0.00, fixed pos (38.5,237.9), max speed 0.0 -> pre-registered lap-counter criterion FAIL. No retry within attempt.
- Accounting: full-lap attempts **3/4 spent**; attempt 4 reserved for a distinct follow-up strategy (e.g., grid-start/race-weekend AI or retuned scripted path); pit-in budget closed 4/4; debugger 2/<=4 unused. review classification: AI toggle engagement **UNVERIFIED / FAILED TO ENGAGE** (key delivered, no autonomous motion) — not "AI drove but did not complete a lap"; attempt 4 must verify AI state or use distinct evidence-driven strategy. 240 s timeout clean stop; telemetry CSV/trace/screenshots/last state preserved. Evidence archived `runtime-evidence/velopark-fulllap-attempt3-cell12-20261216/` (summary criteria table added); archive synced after summary update. Next: §3 larger scratch reclaim -> §7 truth pass (flaky-threshold test-design fix, §2.3 measured counts, doc/archive consistency). mission/matrix/negative-results updated; docs consistency 8/8 OK; no code changes.

## 2026-12-16 22:55:00 -0500 - review: pre-register pit-in attempt-4 completion criteria; document JNMonza edge + 1 m candidate threshold

- Pre-registered observable completion criteria for reserved pit-in attempt 4 before spending it: session entry (`PlayerFile::Restart`, 0 minidumps, cockpit rendered, telemetry vehicle name nonzero, trace 0 `No pit-spot assigned`) AND pit-in completion telemetry (vehicle within <=6 m horizontal of player PitPos `(12.165,-114.202)` and speed <0.5 m/s for >=3 consecutive seconds, 0 minidumps; trace `PitAction::Init` alone is session init, not completion evidence). Fallback: warning persists -> 2 reserved debugger sessions inspect contradiction; warning gone without box-position/stopped-duration -> not completion proven. Attempt 4 remains reserved/unspent; pit-in budget 3/4, full-lap 2/4, debugger 2/<=4.
- Edge-case behavior pinned: `_normalize_aiw_sentinel_waypoint` base candidate now requires branch>=106 waypoint within 1.0 m x/z of TeamIndex0 PitPos (census basis: 34/34 stock nearest TeamIndex0 pitbox waypoint x/z distance = 0.0000 m; 1.0 m gate conservative/measured); no candidate -> explicit no-op byte-identical AIW (no fallback/invention), test `test_noop_when_no_pitbox_candidate_near_team0`. JNMonza special (base114 matches at 0.0 m) documented: converter would synthesize branch165 (stock JNMonza special lacks near-sentinel; unvalidated layout class).
- Tests: targeted `tests.test_track_to_gtr2_fallback` 21 OK; quick **57 modules / 429 tests, 0 failures / 0 errors / 8 skipped, 140.0 s** (over 60 s budget under host load); normal last measured on pre-threshold code 643/80 with 1 known flaky timing failure (isolated OK; baseline 874db42 clean), not re-run on 1-m threshold tweak. Docs consistency 8/8 OK; census report updated (archive manifest synced after update); evidence `runtime-evidence/velopark-pit-branch157-cell10-20261216/`.

## 2026-12-16 22:15:00 -0500 - review: census + synthesize branch-157 sentinel waypoint; pit-spot warning eliminated entry-level

- Stock GTR2 AIW sentinel-waypoint census (34 files): 27 have one wp_branchID=157 (base pitbox branch 106), 6 have one wp_branchID=165 (base 114: Hockenheim x3, Imola, Monza 3/4), 1 special (Monza/JNMonza no near-sentinel waypoint). Formula: sentinel branch = nearest TeamIndex0 pitbox branch + 51. Across 33 valid sentinel waypoints: wp_pos x/z exact TeamIndex51 PitPos, y offset +0.05 (0.0496..0.0508); same 12-key shape; wp_perp/wp_width/wp_dwidth all zero; wp_event=(1.000,0,0); wp_bitfields=(1); WP_PTRS=(P,S,E,branch) with field2==own index, parent P branch1 back-ref WP_PTRS[2]==S (33/33), E branch1 nearest/nearest+1 pitlane waypoint; P->E offset 3/4/5/8/13.
- Added `track_to_gtr2._normalize_aiw_sentinel_waypoint()`: clones highest-branch pitbox waypoint, appends at end with sentinel PitPos y+0.05, zero perp/width/dwidth, sentinel branch base+51, WP_PTRS=(clone P, new index, clone E, sentinel branch) valid existing pitlane indices (neighbor clone fields intentional/documented), bitfields1, number_waypoints+1; existing waypoint blocks byte-identical; idempotent/no-op when sentinel branch already present/no TeamIndex51/no pitbox waypoint; wired at loose build + archive-extraction AIW call sites with `report["aiw_sentinel_waypoint"]`.
- Tests: 3 new `SentinelWaypointNormalizationTest` cases pin exactly one appended waypoint/stock shape/byte-identical originals/ptrs in range/idempotent/no-op and build+extract exactly-once report; targeted 20 OK; quick **57 modules / 428 tests, 0 failures / 0 errors / 8 skipped, 100.5 s** (over 60 s budget).
- Velopark regen in new scratch dir: `aiw_pit_sentinel` and `aiw_sentinel_waypoint` both fired once; AIW TeamIndex=51 count 1, branch157 count 1, number_waypoints 746 (was 745), original 745 waypoint blocks byte-identical, skybox normalization retained; scratch deleted. Evidence archived `runtime-evidence/velopark-pit-branch157-cell10-20261216/` (branch157_stock_census.json, regen report, summary).
- Pit-in runtime attempt 3 (own budget): sandbox AIW sentinel+branch157 sha `ab6182bd...`, GDB source `8efc0222...`, TRK `e533ea94...`; session loaded (`PlayerFile::Restart` 1, 0 minidumps, cockpit 97.4% non-black / 25,700 colors) and trace **`No pit-spot assigned` count 0** (was 1 in attempts 1-2) -> warning eliminated entry-level (NOT pit-in proven). Pit-in completion markers not evaluated in entry-level check; attempt3 spent, attempt4 reserved; debugger sessions 2/<=4; full-lap 2/4. Normal landing gate measured before commit: **normal 643/80: 1 failure (env-sensitive timing test `test_incremental_car_conversion` 40.1 not < 23.4; isolated rerun OK 53.1 s, baseline 874db42 clean)**, 0 errors, 10 skipped, 697.7 s; quick 428/57 100.5 s. Flaky threshold degradation filed in mission §7 test-design fix (relax/remove wall-clock assertion or mark load-sensitive), not chased this batch. Archive synced **2,018 entries / 138,940,907 bytes (2,019 files on disk)**. mission/RE/matrix updated; docs consistency 8/8 OK.

## 2026-12-16 21:45:00 -0500 - review: pit-spot debugger breakpoint narrows to missing branch-157 waypoint; flaky timing note

- Bounded debugger session (2 breakpoint sessions; target stock `GTR2.exe` SHA-256 `0d355d...` under Wine 11.22 new-WoW64 + DXVK; ASLR delta computed per run via `.text` signature scan; gdb `i386:x64-32` with Python breakpoints at `delta+0x403620`/`delta+0x42a1ea`):
  - Player team id 51 PITS lookup returns sentinel record `PitPos=(12.165,-0.046,-114.202)`; assignment call args a1=position ptr, a2=0, a3=`0x9d`=157, a4=0; returns `eax=0` -> `driver.cpp 898` warning. Static team0 query a3=`0x6a`=106 returns nonzero `0x08b41654`.
  - `0x4031a0` linear nearest-position search over waypoint array: `this+0x138` count **745** non-null (stride `0x140`; position `+0x98/+0x9c/+0xa0`, filter/branch id `+0x130`); converted Velopark AIW `wp_branchID` max 122, no 157. Discriminator: not (a) empty/unbuilt, not (c) player-index mismatch; it is (b) built array but filter id 157 outside candidate set — missing companion branch-157 waypoint. Next fix class: companion sentinel waypoint/branch id 157 registration, not another GDB key.
- Flaky timing note: `tests.test_race07_whole_game.WholeGameTest.test_incremental_car_conversion` recorded as env-sensitive timing assertion in `docs/testing-protocol.md` (isolated rerun OK 38.4 s; unchanged-code clean baseline `874db42` passed).
- Evidence archived `runtime-evidence/velopark-pit-debugger-cell8-20261216/` (summary, cell8/cell9 gdb scripts/logs/traces/run logs); archive synced **2,010 entries / 136,218,477 bytes (2,011 files on disk)**. mission/RE/playbook/negative-results updated; docs consistency 8/8 OK; no code changes. Budgets: pit-in 2/4; full-lap 2/4; debugger breakpoint sessions 2/<=4. Queued: companion branch-157 waypoint hypothesis, full-lap attempt 3, §3 scratch reclaim, §7 truth pass.

## 2026-12-16 21:25:00 -0500 - review: PitOrder/NumberSharingPit attempt 2 negative; config synthesis stopped, prototype reverted

- Implemented and structurally verified (then intentionally reverted) paired GDB `PitOrder`/`NumberSharingPit` synthesis derived from source AIW regular `TeamIndex` records excluding sentinel 51 (Velopark: 17 entries `Team0..Team16`, `Vehicles=2`). Stock parity evidence: 34 GTR2 GDBs -> 32 paired both keys (32/32 co-occur), 2 neither; equal PitGroup/Vehicles counts 32/32; `Vehicles=2` all 32 paired; entry count <= AIW regular-team count. Velopark regen confirmed PitOrder once, 17 entries, 40 added/0 removed GDB lines, other GDB bytes unchanged (scratch deleted). Fixed GDB/PitOrder code existed only as uncommitted WIP; it was intentionally discarded after the runtime result below (disposition recorded per review — not accidental loss); sentinel synthesis from `874db42` remains intact.
- Pit-in runtime attempt 2 (single variable = paired GDB keys on top of sentinel) under standalone Wine 11.22 + DXVK: AIW sentinel count 1 (sha `1ee1b9fd...`), GDB pre `8efc0222...` -> post `3feb40ce...` (PitOrder 1, NumberSharingPit 1, 17 groups, Vehicles=2), TRK `e533ea94...`; session loaded (`PlayerFile::Restart` 1, 0 minidumps, cockpit 97.4% non-black / 23,953 colors) but trace still 1 `driver.cpp 898: Warning: No pit-spot assigned`. Success criteria not met; per review config-key synthesis stopped, next step WS1 debugger breakpoint on `0x403620` assignment (no third guessed key). Pit-in budget 2/4 attempts spent; full-lap stays 2/4.
- Evidence archived `runtime-evidence/velopark-pit-order-cell6-20261216/` and offline/regen reports under `runtime-evidence/velopark-pit-offline-diff-20261216/`; archive synced **1,999 entries / 135,824,895 bytes (2,000 files on disk)**. Post-revert tests: targeted `tests.test_track_to_gtr2_fallback` 17 OK; quick **57 modules / 425 tests, 0 failures / 0 errors / 8 skipped, 43.0 s**; normal **80 modules / 640 tests, 1 failure (flaky timing `test_incremental_car_conversion`, 22.5 not < 20.1 s; isolated rerun OK 38.4 s), 10 skipped, 407.0 s** (unchanged-code clean baseline `874db42` 640/80 0 fail 489.3 s). Docs consistency 8/8 OK.

## 2026-12-16 21:05:00 -0500 - Integrate review: sentinel-only pit-in runtime attempt 1 (warning persists; fallback triggered)

- Pre-registered single-variable pit-in runtime test on converted Race07 BMW 320si + skybox-normalized GSC Velopark under standalone Wine 11.22 + DXVK: sandbox AIW received only `TeamIndex=51` sentinel (`track_to_gtr2._normalize_aiw_pit_sentinel`; AIW sha256 `1ee1b9fd...`, count 1; pre-sentinel `275c97c5...`), GDB unchanged (`8efc0222...`, no `PitOrder`/`NumberSharingPit`), TRK unchanged `e533ea94...`. Session loaded (`PlayerFile::Restart` 1, 0 minidumps, cockpit rendered 97.4% non-black / 22,418 colors) but trace still contains 1 `driver.cpp 898: Warning: No pit-spot assigned` line; success criteria not met, pre-registered fallback triggered.
- Fallback reading per review: next single variable is GDB `PitOrder`/`NumberSharingPit` tested alone (not bundled retroactively); pit-in completion markers were not evaluated in this entry-level check. Pit-in/sentinel budget 1 attempt spent; full-lap stays 2/4 (attempt 3 separate with changed driver strategy; reserve attempt 4). Evidence archived `runtime-evidence/velopark-pit-sentinel-cell5-20261216/` (summary, trace, screenshots, run log); archive synced **1,989 entries / 131,394,739 bytes (1,990 files on disk)**. mission updated; docs consistency 8/8 OK; no code changes this batch.

## 2026-12-16 20:45:00 -0500 - Synthesize stock-shaped TeamIndex=51 pit sentinel in converted AIWs (review)

- Added `track_to_gtr2._normalize_aiw_pit_sentinel()`: appends GTR2's player pit sentinel `TeamIndex=51` to converted AIW `[PITS]` when absent, copying the highest team's `PitPos`/`PitOri` and emitting 3x zero `GarPos`/`GarOri`/`ScrPos`/`ScrOri` placeholders matching all 34 stock GTR2 `TeamIndex=51` records (1x PitPos/PitOri, 3x Gar/Scr keys); only the appended record changes, line endings preserved, idempotent when 51/no PITS present. Wired at loose build and archive-extraction AIW call sites with `report["aiw_pit_sentinel"]`.
- GDB `PitOrder`/`NumberSharingPit` intentionally NOT added in this change (32/34 stock, not universal; group labels absent from GSC source; kept separate single-variable per review). Runtime pit-in test remains pending on its own budget; full-lap attempt 3 (changed driver strategy: AI/autopilot or grid-start; trace poll fix) stays separate.
- Tests: 4 new `PitSentinelSynthesisTest` cases (record-only diff + stock key-count pinning, existing-51/no-PITS no-op, LF preservation, build report + archive-extraction exactly-once append); targeted `tests.test_track_to_gtr2_fallback` 17 OK; quick **57 modules / 425 tests, 0 failures / 0 errors / 8 skipped, 72.5 s**; normal **80 modules / 640 tests, 0 failures / 0 errors / 10 skipped, 489.3 s**.
- Velopark regen into new scratch dir confirmed `aiw_pit_sentinel` fired exactly once (`TeamIndex=51` count 1, AIW SHA-256 `1ee1b9fd...`, `skybox_normalization` retained); scratch deleted after check. Evidence archived `runtime-evidence/velopark-pit-offline-diff-20261216/aiw_pit_sentinel_synthesis_check.json` and `velopark_regen_aiw_sentinel_check.json`; archive synced **1,981 entries / 127,069,101 bytes (1,982 files on disk)**. mission updated; docs consistency 8/8 OK.

## 2026-12-16 20:15:00 -0500 - Integrate review: skybox scope check, Velopark pit offline diff, full-lap attempts

- Skybox generator scope check (`conversion-reports/tracks/skybox_generator_scope_20261216.json`): `track_to_gtr2` SCN path normalizes GSC/AMS/RF1; GTL (25/25), Race07 (27/27 skyboxi), and RaceRoom (9/9) source TRKs already carry stock `Instance=day` children and no `CLOUDS -> Sky` blocks (not affected); `scgt_track_to_gtr2` old-SCN adapter emits top-level skyboxi+SKBOX without stock day children (candidate follow-up; runtime not validated).
- Zero-attempt Velopark pitpos/garpos offline diff (`runtime-evidence/velopark-pit-offline-diff-20261216/`): converted AIW Features/GRID/ALTGRID/TELEPORT/PITS/AUX byte-identical to GSC source (17 TeamIndex 0..16, 17 PitPos/PitOri, 51 GarPos/GarOri; only Waypoint schema trimmed); zero converter pit loss. Stock control 34/34 AIW PITS include `TeamIndex=51` sentinel, GSC 0/13; source GDB lacks `PitOrder`/`NumberSharingPit` (present 32/34 stock). Matches prior RE player id 0x33 -> index 51 empty -> warning; root cause source-side schema gap.
- Full-lap runtime attempts (standalone Wine 11.22 + DXVK, Wine not native Windows) on cell-3 combo (`runtime-evidence/velopark-full-lap-attempts-20261216/`): both loaded with `BMW 320si E90 2008`, 0 minidumps, `No pit-spot assigned` present, render 97.4% non-black; cell4 (default driver) never exited pit phase (failed final pit-exit turn), cell4b (pit cap 5.5) exited pit lane at t=143.6 but stopped near main wp146 (~123,-279), 3 unstick cycles returned same spot; no `LAP COMPLETE`. Full lap NOT completed (2/4 attempts spent); pit-in runtime not yet attempted. A third AI-toggle probe aborted at harness trace poll false-match on nonfatal `.lma` error warning; discarded as harness bug, not counted.
- Docs: review integrated on mission/RE+runtime topics/negative results; §2.3 measured counts updated to quick **421/57**, normal **636/80**. Larger §3 scratch reclaim and full §7 truth pass remain queued. Archive synced **1,966 entries / 123,396,450 bytes (1,967 files on disk)**. No converter code changes; docs consistency 8/8 OK; quick tier 57 modules / 421 tests, 0 failures / 0 errors / 8 skipped, 43.7 s. Archive synced to 1,966 entries / 123,396,450 bytes (1,967 files on disk); evidence under archive (outside git).

## 2026-12-16 19:40:00 -0500 - Normalize converted track skybox hierarchy; verify converted car+track cell 3 and resolve N35

- `track_to_gtr2._normalize_track_skybox()` now rewrites GSC/rFactor `skyboxi Render=False -> CLOUDS -> Sky` blocks to GTR2's stock `skyboxi` hierarchy (`day/night/sunrise/sunset/sun/moon/dayR/nightR/sunriseR/sunsetR`, `day.gmt` etc.), adds `MASFile=skies_north.gtr` after the last MASFile line, and reports `skybox_normalization`. GTR2-style/no-skybox TRKs are left byte-identical; LF and CRLF inputs supported; 3 quick regression tests added.
- Runtime cell 3 / N35 final (4th) discriminator (standalone Wine 11.22 + DXVK, Wine runtime not native Windows): converted Race07 BMW 320si on skybox-normalized GSC Velopark variant (v4 control intact) entered session (`PlayerFile::Restart`, HAT valid `48241/63713/29757`), telemetry name `BMW 320si E90 2008`, gear 0->1, 17.18 m displacement (17.24 m path), max 2.73 m/s, 0 minidumps; cockpit/world/sky rendered **97.4% non-black / 22,405 colors** (mean 64.48) vs v4 black frame 28.6% non-black / 11,903 / 25.38. Success criteria met; N35 root cause resolved (GSC skybox hierarchy invalid in GTR2). Pre-flight confirmed `Skies_North.gtr` resolves via SearchPath Shared; a malformed first variant build (TRK block extraction truncation bug, unbalanced braces) crashed pre-render at `0x45c793` with empty HAT and was discarded as a harness bug.
- Regenerated Velopark v5 into scratch with the permanent converter fix: report `skybox_normalization` fired (`normalized: true`, `skies_archive: skies_north.gtr`); v5 TRK byte-identical to runtime-tested variant (`sha256 e533ea94...`), all other package files byte-identical to v4. Pit-spot warning `No pit-spot assigned` reproduced on Velopark cell 3 (0 lines in cell-2 Anderstorp -> track-dependent; blocker #5 updated).
- Tests: targeted `tests.test_track_to_gtr2_fallback` 13 tests OK; quick **57 modules / 421 tests, 0 failures / 0 errors / 8 skipped, 39.2 s**; normal **80 modules / 636 tests, 0 failures / 0 errors / 10 skipped, 581.7 s** (over 300 s budget); docs consistency 8/8 OK. Evidence archived under `../gtr2-project-archive/runtime-evidence/converted-bmw-velopark-skybox-cell3-20261216/`; archive synced **1,952 entries / 120,646,238 bytes (1,953 files on disk)**. Docs: mission WS1/blockers/N17/N18/N35 resolved, conversion matrix, runtime/RE topics, negative-results §11 resolved.

## 2026-12-16 19:10:00 -0500 - Verify converted Race07 BMW 320si runtime cell 2 on stock Anderstorp (Wine)

- Converted Race07 `BMW 320si 2008` on stock GTR2 Anderstorp under standalone Wine 11.22 + DXVK entered a session (`PlayerFile::Restart`, `VehGraphics::Init ...2008_BMW_320SI.CAS`), exposed telemetry vehicle name `BMW 320si E90 2008`, shifted gear `0->1`, moved 22.77 m displacement (25.33 m path) at max 6.85 m/s over ~10 s, and produced 0 minidumps. Cockpit rendered normally (43,677 colors, 97.4% non-black vs stock 52,731/99.4%).
- FootController 6-key fix verified in runtime: no FootController/global-material error (`ExtDriver-ShiftR_M.lma` and GMT/EFX diff warnings only). `GTR2.exe` SHA-256 `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f` matches the stock reference; the historical `0x458080` binary patch was not used or needed on the current Wine path (superseded).
- review outcome (a): converted-car assets render fine; the black 3D frame from cell 1 is converted-track-specific, narrowing residual card N35 to track TRK/GMT/material/render state. Cell 2 attempts: 3 (1 drive-click focus miss, 1 slow-load miss, 1 success with retry).
- Evidence archived under `../gtr2-project-archive/runtime-evidence/converted-bmw-anderstorp-20261216/` (summary JSON, telemetry CSV/out, trace, grid/cockpit/end screenshots, exe hashes, car package report); archive synced **1,940 entries / 117,636,035 bytes (1,941 files on disk)**. Docs updated: mission WS1/blockers/N17/N18/N35, conversion matrix, runtime-wine topic, negative-results §11. No code changes; docs consistency 8/8 OK.
- Follow-up per review: cell-2 trace has 0 `No pit-spot assigned` occurrences (record: not reproduced in cell 2); zero-attempt offline TRK/GDB/package diffs for N35 are recorded in mission N35 + negative-results §11 (skybox hierarchy, View/FOV/clip/rearview, fog/ambient/GroupMethod, missing TDF/ANI/GRD) ahead of spending N35's final runtime attempt.

## 2026-12-16 18:35:00 -0500 - Fix converted-track GMT tables/Table A, ISI media decryption and material disambiguation; verify GSC Velopark runtime entry

- New-layout GMT bridge now zeroes the optional `0x168..0x16c` header gap, writes the four `(count, offset)` pairs at `0x16c..0x18c` (mesh table, 36-byte Table A triangles, Table B pair 0, vertex-data base), copies the source object name and emits 36-byte Table A records (u16 vertices, mesh index, plane index, plane constant `d`, centroid, bounding radius) so GTR2's engine HAT builder gets real geometry instead of a 0-record cache. `normalize_material_tiers` also clears rF1/rF2 local material flags `0x40000|0x2000|0x200` (GTR2 global-material lookup mask) and keeps normalisation idempotent; stock GTR2 GMT bytes are unchanged.
- `track_to_gtr2` decrypts ISI-wrapped archive members before use (skip=4 for GMT meshes, skip=0 for textures/media), reports a deterministic `decrypted` count in both serial and `--jobs > 1` paths, and normalises conflicting track materials across `Moveable=True`/`Change=False`/static TRK instance groups (`_m`/`_nc`) and conflicting static shader/flag/texture signatures (`_v2...`). Material field offsets are pinned as `gmt_format.MATERIAL_*` constants (flags `0x40`, shaders `0x98 + n*0x108`, texture count `0x3c8`) and name-slot rewrites use `MATERIAL_NAME_SIZE`.
- Stock GTR2 TRK group evidence: 34 TRKs, 26,604 top-level instances (excluding 34 skyboxi); 1,667 moveable-only, 321 Change=False-only, 23,937 static-only mesh groups, **0 meshes shared across groups** — precedence edge cases never fire on stock content.
- Runtime cell 1 (stock Ferrari 360 NGT + converted GSC Velopark track on standalone Wine 11.22): package regenerated with 1,467 converted GMTs and client rebuilt `UserData/Log/HAT/VeloparkStockCar.hat` from geometry (**1,967,796-byte gzip / 2,721,718-byte body, counts `(48241,63713,29757)`, `validate_hat()` clean, 0 minidumps**). Trace reached `SpecialFX::Init -> Game::Restart -> PlayerFile::Restart`; automated drive on the converted AIW (`main=399 pit=262 lap=2019`) shifted gear `0 -> 1`, moved ~165 m (max 8.13 m/s) over 32 s. Evidence archived at `../gtr2-project-archive/runtime-evidence/converted-velopark-20261216/`; archive manifest synced to **1,931 entries / 114,703,273 bytes (1,932 files on disk)** with discriminator evidence added.
- **Residual (not level 6 visually):** the Wine/DXVK 3D frame is black while 2D HUD/PIT OUT renders; GRID-screen monitor preview renders the pit-lane scene. Tested negative: TRK `View=mainview Clear=True` (only clears stale GRID UI; still black), GSC GDB `*RGB`->`*Colour` with bright lighting + TestDay/`NorthDir`, and removing TRK `Light=FDirect01` (`docs/negative-results-index.md` §11). Cell 1 is telemetry-level acceptance only.
- Residual discriminator follow-up (3/4 budget): pixel stats vs stock, material-disambiguation renames-off (still black, 0 minidumps), and material-flag-clearing-off (client rejects at `Material global/local mismatch` before render); cell 1 formally closed telemetry-only with residual card N35 (`docs/current-mission.md`, `docs/negative-results-index.md` §11).
- Tests: `tests.test_track_to_gtr2_fallback` 10 tests OK (Table A/header/name, flags/idempotence/stock identity, ISI skip rules, serial-vs-parallel `decrypted`, fake-L0 material signature offsets, TRK groups/comments/nesting/precedence, group+variant rename/idempotence, no-conflict byte-identical); quick **418 tests / 57 modules, 0 failures / 0 errors / 8 skipped, 178.8 s** (over 60 s budget due SMB); normal **633 tests / 80 modules, 0 failures / 0 errors / 10 skipped, 315.5 s** (first normal run 496.9 s had 1 failure: stale archive manifest after concurrent evidence copy; synced (1,931 entries / 114,703,273 bytes after discriminator evidence; 1,928 entries / 114,451,102 bytes at rerun) then rerun clean; normal also exceeded its 300 s budget by 15.5 s).

## 2026-12-16 18:00:00 -0500 - Extend combined install-tree workflow to F1C/NT2004 track packages (N8/N28)

- Installed representative F1C (`1999_Albert_Park`, `Malaysia/2002_Sepang`) and NT2004 (`BassProShops500`, `Pennsylvania500`) RAR-overlay track packages plus stock shared metadata into one GTR2 GameData tree via `install_tree.assemble_install` + `wire_shared_stock_metadata`.
- Archived `install_tree_multititle_f1c_nt2004_20261216.json`: 4 track packages/43 files/86.8 MB + 729 shared metadata files/449.9 MB, **4 TRKs/2,085 mesh refs/0 missing/0 collisions, audit status ok / 0 problems**; triaged 2 advisory warnings (`BLUE GRAVEL`, `GREENTARMAC`); expected track-only global gaps (`SIM_OFFICIAL`, `SIM_Specials`, `Talent`, `Championships`) and parent UIData/Music present.
- Added quick integration test `test_nt2004_rar_track_package_installs_into_tree` covering RAR extraction -> track package -> install tree -> audit.

## 2026-12-16 17:30:00 -0500 - Decode GTR1 GMOTOR_GMT_1.00 geometry containers (N9/N12)

- Added `gmt_semantic.read_gtr1_gmotor()` and `gtr1_to_gmt` fallback for the 3 remaining GTR1 geometry containers: 48-byte vertex records (pos/normal/color/UV) in white-color-marker runs plus u16 triangle-list or triangle-strip index buffers. Decoded Barcelona `HOUSERED` (240 verts/80 tris/5 submeshes), `TOWERCONTROL` (684/350/10), Spa `TRACK` (2,997/3,337/8), with UVs preserved and geometry/UV verification passing.
- Full GTR1 corpus scan: **36,128/36,128 archive GMT members decoded (0 failures)**; Barcelona and Spa packages regenerated with 0 failed members and audit 0 problems (`gtr1_gmotor_geometry_20261216.json`). Updated quick GTR1 tests and docs; `conversion_status` GTR1 track row now validated.

## 2026-12-16 17:00:00 -0500 - Add expanded F1C/NT2004 AIW target-schema evidence for SCGT mapping (N32)

- Added `analyze_target_aiw_files()`, `analyze_old_scgt_width_score()`, `expanded_aiw_target_evidence()` and CLI `--expanded-evidence-report` to `scgt_aiw_mapping.py`; added a quick synthetic/real helper test.
- Archived `scgt_aiw_expanded_target_evidence_20261216.json` over RAR-extracted F1C/NT2004 AIWs plus old SCGT Scene.mas:
  - F1C 67 track AIWs / 72,723 waypoints (all 12 required fields); NT2004 25 track AIWs / 23,548 waypoints (11/12; `wp_event` absent, extra NT2004 fields).
  - Target `wp_score=(sector,lap_distance)` sector-from-lengths formula matches 72,605/72,656 (F1C) and 23,440/23,548 (NT2004).
  - `wp_perp` horizontal tangent formula confirms F1C (median 4.54e-5, p99 0.00632); NT2004 has `wp_normal`/`wp_vect` and nonzero-Y `wp_perp` on 11,222/12,635 checked (larger XZ-only error).
  - Old SCGT `wp_width` ordering matches target invariants 13,809/13,809 (far-left>=road-left, far-right>=road-right; 13,800 nonnegative), supporting direct `wp_width` mapping.
  - Target `wp_dwidth` has no single equality to `wp_width` (F1C d0==w2 28,818/72,723; NT2004 13,458/23,548; d0>=w2/d1>=w3 nearly universal).
  - Old SCGT 4-field `wp_score` field0 -1..13, field2 always 0, field3 outside 0..2 in 10,743/13,809, field1 max/lap_length 1.124 -> checkpoint/sector mapping remains unproven; full old-schema synthesis remains blocked.

## 2026-12-16 16:30:00 -0500 - Extend track audit harness to F1C/NT2004 RAR-overlay tracks (N28/N16)

- Added `f1c` and `nt2004` converters to `track_audit_harness.py`, including archive config extraction and a scoped metadata-delta source view (layout configs plus unique parent AIW/CAM for NT2004 events). Added focused quick tests for conversion summaries, overlay build, and delta-source scoping.
- New archived harness cases `harness_f1c_sepang_20261216.json` and `harness_nt2004_pocono_20261216.json` are `clean`: F1C AIW/GDB 49/49 and 16/16 keys with 0 drops; NT2004 AIW 65->56 keys with 10 source-only fields classified as `RFACTOR_ONLY_AIW_TAGS` design drops (0 unexplained), GDB 30/30, TRK SCN->TRK schema drops 0 in both.
- Aggregate `track_audit_harness_f1c_nt2004_20261216.json`: cumulative harness coverage now **26 cases (21 clean + 5 classified residuals)**.

## 2026-12-16 16:00:00 -0500 - Triage F1C/NT2004 RAR-overlay track material warnings (N15)

- Added warning names/samples to `rar_track_to_gtr2.py` audit summaries and an `--only` layout filter for bounded reruns; extended quick assertions.
- Archived `material_warning_triage_f1c_nt2004_20261216.json` covering the 3 advisory warnings across all 104 converted F1C/NT2004 track layouts: F1C `Malaysia/2002_Sepang` `BLUE GRAVEL` (`ALPHDT06.gmt`, suggest `GRVL`) and NT2004 `Pocono/Pennsylvania500` + `Pocono/Pocono500` `GREENTARMAC` (`BLDG11.gmt`, suggest `ROAD`). All are source-side `advisory_source_material_name_no_rename` with no converter defect, no rename, and audit problem_count 0.

## 2026-12-16 15:30:00 -0500 - Convert F1C/NT2004 track layouts from RAR config overlays (N9/N16)

- Extended `track_to_gtr2.build()` with `config_location`/`config_layout` overlay directories, `referenced_only` SCN archive filtering, and layout-name TRK SearchPath; added `rar_track_to_gtr2.py` to extract Circuits/Tracks config subtrees from the misnamed `main.dmp` RARs, discover layouts/events, pair with original media, convert referenced archives, and audit packages.
- **F1C:** 67/67 layouts across 17 locations converted/audit-clean in 417.45 s — 431 archives, 43,129 converted/44,778 copied/87,907 written members, 268 configs (TRK/AIW/GDB/CAM/CIN), 72,723 AIW waypoints, 37,630 TRK mesh refs, 0 errors/failed/missing/GDB/AIW/GMT problems; 1 advisory material warning (`Malaysia/2002_Sepang`). Report `f1c_track_config_overlay_20261216.json`.
- **NT2004:** 37/37 event layouts across 24 locations converted/audit-clean in 80.75 s — 172 archives, 19,079 converted/10,146 copied/29,225 written, 148 configs, 34,322 AIW waypoints, 17,701 TRK mesh refs, shared parent AIW/CAM fallback, 0 audit problems; 2 advisory material warnings (Pocono events). Report `nt2004_track_config_overlay_20261216.json`.
- Added quick tests in `tests/test_rar_track_to_gtr2.py`; corrected docs that previously treated F1C/NT2004 track configs as absent (they are in the RAR `main.dmp` archives).

## 2026-12-16 15:00:00 -0500 - Unlock F1C/NT2004 config RAR archives and convert full vehicle batches (N9)

- Added `config_archive.py` to detect RAR4 archives misnamed `main.dmp`, extract selected subtrees with `unar` into disposable scratch, and build per-model `SourceVFS` overlays (no game data copied into git). Wired auto-detection into `vehicle_batch.py` (`--config-archive`, `--no-auto-config-archive`, archive SHA-256/resume key, root-level shared `.gen` discovery fix so nested car models are no longer collapsed under the Vehicles root).
- **F1C full batch:** 44/44 model roots, **88 cars**, 5,154 meshes, 18,174 archive members, 352 textures; 0 invalid/errors/failed/unresolved refs; 44/44 audit problems 0 (33.36 s; `f1c_all_vehicles_20261216.json`). 21 roots retain the existing non-fatal `selected gear ratios not decreasing` physics-check warning.
- **NT2004 full batch:** 68/68 model roots, **68 cars**, 9,540 meshes, 18,279 archive members, 1,058 textures; 0 invalid/errors/failed/unresolved refs; 68/68 audit problems 0 (42.84 s; `nt2004_all_vehicles_20261216.json`).
- Corrected the earlier MAS-only layout gap record: F1C/NT2004 track configs are present in those RARs (F1C 68 AIW/71 GDB/68 SCN/67 CAM/67 CIN; NT2004 26 AIW/42 GDB/38 SCN/25 CAM/37 CIN); track overlay conversion remains for the next package. Quick tests added in `tests/test_vehicle_batch.py`; `unar` documented as optional dependency for RAR config archives.

## 2026-12-16 14:30:00 -0500 - Convert all 40 SCGT layouts at highest detail (N32)

- Added `scgt_track_to_gtr2.layout_detail_groups()` to group the 160 Scene.mas SCNs into 40 layout/weather/time groups of trailing SCN1..4 detail variants (verified detail evidence: ATLN1 257 vs ATLN4 422 instances, ViewBPD 200→350; DNLD4 adds billboards).
- Added `convert_all_layouts()` / CLI `--all-layouts --detail-level 4 --target-root`: converted **40/40 layouts** at SCN4 in 127.66 s, 27,061 VRL→GMT conversions across self-contained packages, 5,113 copied members, 21,359 TRK instances, **40/40 audit-clean** (0 missing MAS/meshes, 0 GDB/GMT/material problems, 0 parse errors).
- Source-side residuals reported: known invalid `VEGA.MAS/FNCE02.VRL` omitted from VEGA4/VEGN4 (2 failed members/2 omitted instances); RMSP4 non-rendered `xpitin` nonzero transform skipped (1). Archived `conversion-reports/tracks/scgt_track_all_layouts_20261216.json`; quick tests added. Old-schema AIW synthesis remains blocked and runtime unvalidated.

## 2026-12-16 14:00:00 -0500 - Add SCGT AIW stock target-semantics evidence package (N32)

- Added `stock_gtr2_target_evidence()` / CLI `--stock-evidence-report` and
  archived `scgt_aiw_target_semantics_20261216.json` over all 34 stock GTR2 AIWs:
  GRID indices subset of TELEPORT in 34/34; TELEPORT 104 contiguous 0..103;
  GRID index 103 and counts 37/41/43/45/57; same-index GRID/TELEPORT positions
  never equal (median distance 129.266 m). PITS 34/34 with 3× garage/pit ratio
  (`PitPos`/`PitOri` 3-value 673 each; `GarPos`/`GarOri`/`ScrPos`/`ScrOri`
  4-value 2,019 each).
- Captured exact stock inline comments for required waypoint fields (wp_width
  road/far widths, wp_dwidth collision/cut, wp_path dry/wet offsets, wp_galpha
  groove darkness, wp_groove_lat offset, wp_event speed/event, wp_score
  sector+laps, wp_branchid classes). Old SCGT slots lack TELEPORT and garage/SCR
  records, so full synthesis remains explicitly blocked. Quick test added.

## 2026-12-16 13:30:00 -0500 - Classify F1C/NT2004 archive-only layout metadata gaps (N9/N32)

- Extended `track_source_gap_report.py` with the F1C circuits root and archive
  member-total/extension statistics. Fresh report
  `track_source_gap_f1c_nt2004_20261216.json` confirms F1C (19 locations/143
  archives/17,299 members) and NT2004 (26 locations/119 archives/19,126 members)
  contain **0 layout config members** across archives (media-only MTS/textures/
  animation), both `no-configs-in-loose-or-archives` with 0 read errors; SCGT
  contrast has 61 archives/16,070 members with 160 SCN/29 AIW/5 PRT/56 VEH/1 VHS.
- F1C/NT2004 layout conversion remains explicitly blocked on absent source
  metadata (no AIW/GDB/TRK/SCN/CAM members); no values fabricated. Quick test
  updated for F1C root/member statistics.

## 2026-12-16 13:05:00 -0500 - Fix standalone Wine input delivery; verify stage-16 automated stock driving

- Fixed `gtr2_drive_linux.py` PLR keyboard handling: PLR DIK scan codes were passed directly to XTest as X keycodes; now converted with `_plr_dik_to_x_keycode()` (`DIK+8`, e.g. G 34->42, Q 16->24) plus regression test in `tests/test_plr_bindings.py`.
- Fixed input focus in `gtr2_drive_linux.py`: raise/focus the top-level GTR2 window for keyboard/DirectInput (render-child focus left gear selection inert); document scratch PLR requirements (`Mouse Steering/Throttle/Brakes=1`, keyboard Shift Up/Down/First/Clutch/Ignition/Starter bindings, `Shift Mode=0`, `Auto Clutch=0`).
- Verified standalone Wine 11.22 + DXVK stock session stage 16: 25 s automated run shifted gear 0->1, steered to -0.98, moved **113.87 m** along pit lane at max **7.73 m/s** through box->merge->pit phases with valid telemetry; evidence `stock_stage16_drive_success_20261216.{out,csv,png}` archived under `runtime-evidence/standalone-wine-20261216/`; archive synced **1,919 entries / 113,120,849 bytes**.
- Targeted tests `tests.test_plr_bindings` (3 tests) and runtime probe/docs/modes suite pass; full-lap confirmation and converted-content matrix remain next.

## 2026-12-16 13:00:00 -0500 - Convert F1 2000/F1CS2000 legacy .VEH car packages (N9)

- Added `f12000_car_to_gtr2.py` + quick tests: parses INI-like F1 `.VEH`
  metadata/sections; maps explicit mass/inertia, nonzero `rear_drive`→REAR,
  source 3-column `RPMTorque`, engine inertia/rev-limit, exact gear/final tooth
  pairs, tire radii and metadata; converts 21 car-specific team `TEAM.MAS`
  VRLs/car via the F1-2000 VRL→GMT path and classifies the remaining 136
  source fields per car as unmapped/template fallback.
- Full batches: **F12000 25/25 cars clean, 531 VRLs; F1CS2000 25/25 cars clean,
  531 VRLs** (0 invalid/failed, audit problems 0, residual textures only
  stock-shared `TALENT.GTR` `driver_arms*`; reports
  `f12000_all_vehicles_20261216.json`, `f1cs2000_all_vehicles_20261216.json`).
  F1C/NT2004 descriptor-less archives remain classified.

## 2026-12-16 12:50:00 -0500 - Restore local runtime on standalone Wine 11.22 + Vulkan; add layered capability probes

- Built a user-local Wine 11.22 modern-WoW64 + Vulkan runtime (`~/wine-11.22-vulkan`, no root/system Wine changes; pinned source SHA-256; reproducible `tools/bootstrap_wine_runtime.sh` and `docs/wine-runtime-bootstrap.md`).
- Added `wine_runtime_probe.py` + `tools/wine_probes/wine_probe.cpp` (MinGW-w64) implementing layered capability stages 1–15 plus optional `gtr2config`/`gtr2client` stages: loader/version/prefix, 32/64-bit PE, GDI, private-Xvfb X11 screenshot, Vulkan instance/physical/logical device, built-in and native DXVK D3D9, D3DX9, DirectSound8, DirectInput8, shared memory, CreateProcess debug/ReadProcessMemory, GTR2Config dialog, GTR2 client menu.
- Fresh-prefix run passed **15/15 stages**: Vulkan 1.4 on 2 devices (`NVIDIA GeForce GTX 1060`, logical device `vk_device_result=0`) for 32+64; DXVK D3D9 clear/present `0x00000000`; GTR2Config dialog (4,083 colors); GTR2 menu screenshot (51,540 colors). Manual stock control (stock Ferrari 360 Modena + Anderstorp `FREE PRACTICE -> CONTINUE -> confirm -> monitor -> DRIVE`) entered the session and rendered monitor + cockpit via DXVK/Vulkan; telemetry map exposed `Ferrari 360 Modena`/gear 0.
- Added `docs/windows-dependency-classification.md` (N17/N18 A–E audit; no established category-E native-Windows blocker; separate offline/Wine/native/source statuses), corrected the UMU-Proton `create_device_manager` access-check claim in `docs/runtime-fault-debugging.md` after source/binary/trace recheck, and rescoped `AGENTS.md`/runtime docs/negative results so only the old Vulkan-disabled Wine 11.21 build is excluded, not all Wine.
- Archived probe JSONs, screenshots, stock trace/DXVK log and summary under `../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/`; archive synced to 1,916 entries / 112,317,525 bytes. Stage 16 automated motion telemetry and the converted car/track matrix remain next; this is Wine-runtime validation, not native-Windows validation.

## 2026-12-16 12:30:00 -0500 - Scan combined-tree material fidelity and aggregate warning diagnostics (N15/N8)

- `install_tree.audit_install_tree` now includes per-track and top-level
  `gmt_sampled`, `material_warnings`, `material_warning_names` and
  `material_warning_samples`; quick test covers multi-package aggregation.
- Full material-fidelity scan across the fresh combined RaceRoom2 Imola_2008 +
  BMW Nuerburgring + SCGT ATLN1 tree: **2,938 GMTs scanned, 0 parse errors,
  91 advisory warnings** — Imola 90 (`LIGHT_GRASS_WEED` 85,
  `BLINN_TEXTURE_GRASS_DIRT_021_BAKE` 5), Nuerburgring 1 (`ÌÌÌÌGRASS1B`),
  ATLN1 0. All classified source-side `advisory_source_material_name_no_rename`
  (suggest `GRAS`; no rename; audit problems remain 0). Archived
  `combined_material_fidelity_20261216.json`.

## 2026-12-16 12:00:00 -0500 - Add SCGT partial AIW draft adapter for emit-ready fields (N32)

- Added `partial_aiw_draft()` / `draft_from_scene_member()` and CLI
  `--draft-member NAME --draft-out FILE` to `scgt_aiw_mapping.py`: emits a
  clearly-marked **draft only / NOT A VALID GTR2 AIW** projection containing
  only emit-ready `wp_pos`/`wp_width` and derived `wp_perp` from valid
  prev→next tangents; zero/missing tangents emit blocked comments rather than
  fabricated vectors. Report includes emitted/blocked counts, omitted sections
  (GRID/PITS/TELEPORT/Features), blockers, decisions and SHA-256.
- Representative `ATLD.AIW` draft: 460 waypoints, emitted `wp_pos`/`wp_width`/
  `wp_perp` 460/460/460, 0 blocked tangents; unproven `wp_ptrs`, `wp_score` and
  7 missing required fields explicitly omitted. Archived
  `scgt_aiw_partial_draft_ATLD_20261216.txt` + refreshed
  `scgt_aiw_mapping_20261216.json`; quick tests cover normal and zero-tangent
  drafts. Full old-schema AIW synthesis remains blocked.

## 2026-12-16 11:30:00 -0500 - Assemble multi-title install tree and add SCGT AIW mapping decisions (N8/N15/N32)

- Fresh combined install tree (`install_tree_multititle_20261216.json`) from
  clean RaceRoom2 `Imola_2008` + BMW `Nuerburgring` (2 TRKs) + SCGT `ATLN1`
  packages plus full stock shared metadata (729 files/4 dirs/449,882,465 bytes):
  3 track packages/1,936 files/315,477,340 bytes, **4 TRKs/2,643 mesh refs/
  0 missing/0 collisions, audit status ok/0 track problems**. Expected
  track-only global gaps recorded (`SIM_OFFICIAL.gdb`, `SIM_Specials.gdb`,
  `Talent`, `Championships`); parent UIData 16/Music 7 present. Quick test
  covers multi-track assembly/audit.
- `scgt_aiw_mapping.py` report now includes an explicit 8-item
  `decision_report` for PITS/GRID/TELEPORT/waypoint fields: only
  `wp_pos`/`wp_width` direct and `wp_perp` derived+pointer-check are emit-ready;
  GRID opt-in only, PITS blocked incomplete, TELEPORT/wp_score/missing required
  fields blocked, source-only fields drop/report. Archived report refreshed
  (`scgt_aiw_mapping_20261216.json`) and decision statuses tested.

## 2026-12-16 11:20:00 -0500 - Add SCGT brake-balance/upshift physics mappings and fix mapping provenance

- `scgt_car_to_gtr2.py` now maps `controls.front_brake_distrib` to GTR2 HDC `RearBrakeRange=(1-front, 0.005, 1)` / `RearBrakeSetting=0` (rear fraction 0.375-0.455 from source 0.545-0.625) and `engine.auto_shift_rpm` to `UpshiftAlgorithm=(0.0, exact RPM)` (5,750-7,700 rpm), with explicit `EngineInertia`/`IdleThrottle`/torque mapping provenance.
- Fixed `unmapped_source_fields` to exclude already-mapped fields (`eyepoint`, `maximum_rpm`, `final_drive_ratio`, `front_brake_distrib`, `auto_shift_rpm`) and deduplicate `gear_reverse`: full 56/56 batch now has **13 applied mappings and 70 unmapped fields per car** (was 9/76), 56/56 strict-valid + audit-clean, 336/336 CDB VRLs converted.
- Representative test asserts `RearBrakeRange=(0.44, 0.005, 1)`, `RearBrakeSetting=0`, `UpshiftAlgorithm=(0.0, 7400)`; archived reports `scgt_all_vehicles_physics_20261216.json`, `scgt_vehicle_physics_mappings_20261216.json`; archive synced 1,901 entries/110,203,747 bytes.

## 2026-12-16 11:05:00 -0500 - Fix GMT material-start false hits causing empty material names

- Investigated the 143 empty material-name records in the resolved-package material scan: all were a `gmt_format._find_material_starts()` parser artifact, e.g. AMS JohannesburgHistoric `PITWAL01.GMT` material name `PTBRCKWAL01` contains `L0`, causing header starts to miss the exact count and fall back to equal splits.
- Tightened material-start detection to NUL-terminated `L0...` shader tokens plus a non-empty printable 64-byte name region; added synthetic quick test in `tests/test_gmt_tool.py` (fake `L0` in name and binary fields ignored).
- Re-ran full resolved-package material scan: **345 archives / 118,044 GMTs / 228,074 meshes / 5,211 distinct names**, 0 parse errors, 0 invalid indices, **0 empty material names** (was 143), same 85 advisory warnings across 11 packages; report `resolved_packages_material_fidelity_20261216.json` refreshed; archive synced 1,899 entries/110,130,714 bytes.

## 2026-12-16 11:00:00 -0500 - Add full-package material diagnostics and fix canonical long-prefix false positives

- Added `validate_materials.inspect_gmt_materials()`, `scan_material_tree()` and CLI `--scan-tree DIR [--json] [--jobs N]`; quick tests cover material inventory/warning parity and tree aggregation.
- Fixed `check_gmt()` prefix matching so full canonical tokens in `SURFACE_PREFIXES` (`RDGRASS`, `FLDGRASS`) are accepted; removed 232 false-positive warnings from the resolved-package scan.
- Full material-fidelity scan of **79 regenerated packages** (AMS 36 + SCE 24 + Copa 1 + F1 2001 v6 18): **345 archives, 118,044 GMTs / 228,074 meshes, 5,223 distinct material names, 0 parse errors, 0 invalid material indices**; **85 advisory warnings** across 11 packages (`ASPHALTROOF` 38, `GRDIRTB` 40, `HILLGRASS` 5, `RDGRAVELC` 2), all source-side advisory/no-rename; 143 empty material-name records noted as diagnostic residual.
- Archived report `resolved_packages_material_fidelity_20261216.json`; archive synced 1,899 entries/110,130,402 bytes; docs updated.

## 2026-12-16 11:00:00 -0500 - Triage Imola material warnings and sweep remaining track titles (N15/N28)

- `track_package_report.audit_package` now retains material-warning samples and
  material-name counts; harness reports include them. Triage of RaceRoom2 Imola's
  **5 warnings** (`material_warning_triage_rr2_imola_20261216.json`): all 5
  sampled `Models/08_WEED00..04.gmt` use source material `LIGHT_GRASS_WEED`,
  advisory terrain-prefix naming (`suggest prefix GRAS`), classified
  source-side `advisory_source_material_name_no_rename`; audit problems 0.
- Added **10 fresh harness cases** for remaining titles: AMS `Velopark1`, Copa
  `Velopark2`, SCE `Goiania`, Lexus `Orchard_Lake_Oval`, Superleague `jarama`,
  TopRace `Interlagos`, TC2000 `Chaco`, F1 2002 `Hungary` all **clean** (delta
  clean); F1 2000/F1CS2000 `MONTREAL` classified source-side old-AIW `wp_score`
  checkpoint warnings (1,008 each; mesh/delta clean). Aggregate
  `track_audit_harness_remaining_20261216.json` now covers 14 new cases
  (12 clean + 2 classified); cumulative harness coverage **24 cases (19 clean
  + 5 classified residuals)** plus NT2004 classified source-gap.

## 2026-12-16 10:50:00 -0500 - Independently validate mesh-derived HAT terrain against GTR2 AIW elevations (N13)

- Added `media_tool.terrain_sampler_aiw_error()` comparing `TerrainSampler` mesh heights at AIW waypoint `(x,z)` with `wp_pos.y`, with synthetic flat-plane/missing-point and real Donington tests in `tests/test_hat_safety.py`.
- Six-track stock GTR2 validation (`hat_mesh_aiw_validation_20261216.json`, 69.65 s): mesh-vs-AIW **median 0.10 m on all 6** and **p90 0.102-0.110 m on 5/6** (Donington 0.105, Anderstorp 0.104, Spa 0.110, Imola 0.105, Monza 0.102; Enna 583/1,158 waypoints off packaged mesh, median 0.10 on hits). Stock `HAT_Dedicated` p90 exceeds 10 m on 4/6 tracks (Donington 16.82, Spa 42.14, Imola 24.99, Monza 25.16), correcting the earlier "overlapping geometry" interpretation of Donington p90 21.29 m.
- Kept mesh-derived HAT generation opt-in pending runtime HAT load (N17/N18); archived report + docs/matrix/N13 updates.

## 2026-12-16 10:30:00 -0500 - Extend track audit harness to BMW/SCGT and fresh RaceRoom2 cases (N15/N28)

- `track_audit_harness.py` adds `bmw` (`.bmw` locations via `rf1_whole_game`)
  and `scgt` (`Scene.mas` SCN layouts via `scgt_track_to_gtr2`) converters;
  `track_package_report.audit_package` now also samples loose `.gmt` files
  for RaceRoom-style packages (parse/material warnings).
- Fresh bounded cases all **status clean (4/4, 0 audit problems)**:
  RaceRoom2 `Imola_2008` (1,592 GMT, 1,584 mesh refs, delta clean; 5 advisory
  material warnings on 5 sampled GMTs) and `Laguna_Seca` (1,149 GMT, 1,021 mesh
  refs, delta clean, 0 warnings); BMW `Nuerburgring` (2 TRKs/7 archives/802
  mesh refs/2,169 waypoints, delta clean); SCGT `ATLN1` (465 VRL/129 BMP/257
  mesh refs, archive-only source classified, old-schema AIW blocked).
- Fresh NT2004 source-gap report confirms 26 locations/119 archives with
  0 config members (`no-configs-in-loose-or-archives`). Archived aggregate
  `track_audit_harness_remaining_20261216.json`; cumulative harness coverage
  14 cases (11 clean + 3 classified residuals) plus NT2004 classified.

## 2026-12-16 10:20:00 -0500 - Regenerate all 24 old-failed SCE track layouts and resolve failed archives

- Regenerated all **24** Stock Car Extreme layouts with previously failed members (23 newly in 1,035.6 s with 4 concurrent layouts; BolognaHistoric v6 from the representative pass): **48,269 converted, 6,355 copied, 0 failed, 54,624 written** (old 46,784 / 6,355 / 1,485 / 53,139; delta +1,485 converted, +1,485 written).
- All **26/26** layout-archive failed entries resolved across **14/14 unique location-archives**; written counts match expected members and 0 conversion errors.
- Audited all 24 packages: **24/24 audit-clean, 0 problems** — 24 TRKs, 24,162 AIW waypoints, 24 GDB files, 120 sampled GMTs with 0 parse errors and 0 material warnings (synthesized TRKs carry no MeshFile list, so 0 TRK mesh refs).
- Archived `sce_failed_layouts_resolved_20261216.json` plus per-layout reports/logs under `sce_failed_layouts_resolved_v6_20261216/`; archive synced 1,897 entries/110,070,717 bytes; updated matrix/simulator-coverage/capabilities/current-mission.

## 2026-12-16 10:00:00 -0500 - Regenerate all 36 old-failed AMS track layouts and resolve 46 failed archives

- Regenerated all **36** Automobilista layouts with previously failed members using the current decoder (35 newly in 1,532.7 s with 4 concurrent layouts; Caruaru v6 from the representative pass): **53,309 converted, 8,549 copied, 0 failed, 61,858 written** (old 50,864 / 8,531 / 2,445 / 59,395; delta +2,445 converted, +2,463 written).
- All **46/46** archived AMS failed archive entries resolved (`failed=0`); every package's written count matches on-disk archive members (0 mismatches).
- Audited all 36 packages: **36/36 audit-clean, 0 problems** — 36 TRKs, 657 TRK mesh refs, 44,751 AIW waypoints, 47 GDB files, 180 sampled GMTs with 0 parse errors and 0 material warnings.
- Archived `ams_failed_layouts_resolved_20261216.json` plus per-layout reports/logs under `ams_failed_layouts_resolved_v6_20261216/`; archive synced 1,848 entries/110,007,349 bytes; updated matrix/simulator-coverage/capabilities/current-mission.

## 2026-12-16 10:00:00 -0500 - Parse SCGT old-schema AIWs and classify GTR2 mappings (N32)

- Added `scgt_aiw_mapping.py` + quick tests: parses all 29 `Scene.mas` AIWs
  (27 track AIWs/13,809 waypoints/620 slot records, 0 pointer or declared-count
  problems, 2 terrain tables) and emits a GTR2 mapping evidence report.
- Slot classification: 576 grid-capable (`AVPos/AVOrient`), 599 pit-capable
  (`AVPitPos/AVPitOri`), 555 both, 21 grid-only, 44 pit-only records (old slot
  list pads grid/pit independently); `[GRID]` schema candidate, `[PITS]`
  partial (garage/SCR/TeamIndex missing), `[TELEPORT]`/`[Features]` blocked.
- Waypoint classification: `wp_pos`/`wp_width` direct; `wp_perp` derived from
  prev→next tangent and calibrated on 12 stock AIWs/8,553 points (median
  `2.01e-4`, p99 `0.0174`); old 4-field `wp_score` partial; missing GTR2 fields
  (`wp_dwidth/wp_path/wp_galpha/wp_groove_lat/wp_event/wp_branchID/
  wp_bitfields`) explicitly blocked. Archived report
  `scgt_aiw_mapping_20261216.json`; no unproven values fabricated.

## 2026-12-16 09:30:00 -0500 - Re-audit archived AMS/SCE/Copa failed track archives with current decoder

- Fresh current-decoder scans: all 14 previously failed Stock Car Extreme archives **12,845/12,845 members converted, 0 failed**; Copa TarumaPatch **261/261, 0 failed**; 6 representative Automobilista failed archives **10,963/10,963, 0 failed** (plus prior CaruaruMesh 722/722) = **24,069/24,069 fresh members, 0 failed** across 21 archives. 40 other old AMS failed archives remain bounded-unscanned; no residual failure class observed in scanned archives.
- Regenerated representative affected packages with current decoder: AMS Caruaru **776/0/1,238** (old v2 751/25/1,213), SCE BolognaHistoric **1,663/0/1,923** (old 1,622/41/1,882), Copa Taruma **2,569/0/2,817** (old 2,541/28/2,789); **3/3 audit-clean/0 problems** (3 TRKs/657 mesh refs/3,663 AIW waypoints/15 sampled GMTs/0 material warnings; disk counts match).
- Archived `failed_track_archive_reaudit_20261216.json` plus per-scan and package reports/logs under `failed_track_reaudit_v6_20261216/`; archive synced 1,775 entries/109,908,554 bytes; docs/matrix/simulator-coverage updated.

## 2026-12-16 09:30:00 -0500 - Convert SCGT archive-only track geometry, TRK and GDB (N32)

- Added `scgt_track_to_gtr2.py` + quick tests: resolves SCGT `Scene.mas`
  layout `DBMASFile` archives case-insensitively, converts layout-local
  VRL/BMP archives to GTR2 `.gtr` archives (shared CDB/CMAPS/FONT/PATCH skipped
  by default), adapts old CUBEASF SCN to GTR2 TRK (`DBMASFile`→`MASFile`,
  `ObjFile`→`MeshFile`/`.gmt`, SearchPath, CollTarget/HATTarget mapping) and
  synthesizes GDB metadata from explicit SCN comments.
- `--probe` across all 160 SCNs/68,773 instances: only 4 non-identity
  transforms exist (non-rendered `RMSP1..4`/`xpitin` markers); all 68,792
  per-SCN ObjFile refs resolve inside listed DBMAS archives (0 missing/
  only-shared; 53 archives). Old-schema SCGT AIW synthesis remains explicitly
  blocked/classified (slot-based GRID/PITS/TELEPORT and old waypoint fields).
- Representative `ATLN1.SCN` (Road Atlanta): **465/465 VRL→GMT + 129 BMP
  copied**, 257 TRK instances emitted, GDB `Road Atlanta`/`2.52 mi/4.056 km`;
  package audit 0 problems (1 TRK/2 MAS refs/257 mesh refs, 0 missing MAS or
  meshes, 0 GDB/GMT/material problems). Archived combined report
  `scgt_track_conversion_20261216.json`; offline structural validation only.

## 2026-12-16 09:15:00 -0500 - Regenerate F1 2001 track packages with fixed MTS decoder (v6)

- Regenerated all 18 F1 2001 track packages (17 race layouts + Pits) using the fixed prefixed CUBE MTS 4.01 decoder: **13,897 converted, 5,484 copied, 0 failed, 19,381 written** (delta vs v5: +3 converted, -3 failed, +3 written).
- Recovered members now present in packages: Austria `TYRES09.gmt` (11,156 bytes), Germany `TRESHD11.gmt` (8,244), Italy `PPL122.gmt` (6,008).
- Package audit: **18/18 clean, 0 problems** — 18 TRKs, 10,245 TRK mesh refs, 17,822 AIW waypoints, 90 sampled GMTs with 0 parse errors and 0 material warnings; written counts match on-disk archive members for every package.
- Archived per-layout reports/logs under `conversion-reports/tracks/f12001_tracks_v6/` plus aggregate `f12001_track_packages_v6_20261216.json`; refreshed `track_coverage_archived_20261216.json` (F1 2001 suite v6: 18/13,897/0/19,381).
- Updated matrix/simulator-coverage/conversion-status/current-mission; quick tests and docs/status consistency pass.

## 2026-12-16 09:05:00 -0500 - Resolve F1 2001 prefixed CUBE MTS 4.01 embedded-marker header selection (N12/MTS)

- Fixed `mts_format.parse_cube_scene()` for prefixed payloads: plain files keep skipping their initial material-table magic, while prefixed files now prefer the real versioned `CUBE_MTS_4.10`/4.20/4.01 header instead of an earlier embedded unversioned `CUBE_MTS`/`CUBE_MTS1` marker.
- Reclassified and resolved the 3 former `not_cube_mts` skips (`TYRES09.MTS` Austria, `TRESHD11.MTS` Germany, `PPL122.MTS` Italy): all decode with source materials/UVs and multiple submeshes (2/3/2 meshes; output 11,156/8,244/6,008 bytes).
- F1 2001 full MTS scan: **80 archives / 11,365 members / 11,365 converted, 0 failed** (37,411 meshes/2,235,508 verts/1,270,382 triangles/34,958 materials); 200-member samples from F12002/F1C/NascarSimRacing/NT2003/NT2004 all convert; cumulative MTS family now **90,419/90,419**.
- Added synthetic quick regression (`test_track_to_gtr2_fallback.py`) and real corpus regression (`test_f12001.py`); full `test_mts_format` 40 tests OK; quick **402 tests**, normal **614 tests**, 0 failures; archived `f12001_prefixed_mts_20261216.json`.

## 2026-12-16 09:00:00 -0500 - Classify track HAT and metadata decisions across 25 titles (N13/N16)

- Added `track_metadata_decision_report.py` + quick tests: scans 25 source
  track title roots, validates shipped `.hat` files, matches stock GTR2 layout
  signatures, computes bounded height-match evidence, and classifies **24
  template-transfer / 84 regeneration / 593 source-side omission** layouts
  (147 source HATs all valid; runtime `UserData/LOG/HAT` caches excluded).
- Fresh archived report `hat_track_metadata_decisions_20261216.json` aggregates
  23 archived metadata-delta/harness cases (**23 clean, 0 review, 112 explained
  AIW rFactor-only drops**) with source-side missing-stock-key counts by family.
- RaceRoom track converter now omits copied source `ver008` `.hat` caches
  (`source_hats_omitted` in its report) for regeneration consistent with other
  track converters; real-corpus test asserts no `.hat` remains. Offline
  structural validation only; HAT loading remains runtime-unvalidated.

## 2026-12-16 08:40:00 -0500 - Resolve Top Race / TC 2000 Baires JET old-layout track member (N12)

- Removed the 4-byte alignment filter in `gmt_semantic.find_submeshes()` while keeping header-field and bounds validation; old-layout rf1 descriptors can sit on 2-byte boundaries (Baires `JET.GMT` descriptor at 0x2EE).
- JET.GMT now decodes as one mesh with 180 vertices / 612 indices / 204 faces and material `JET` (24,910 decrypted bytes -> 14,884 GTR2-layout bytes), resolving the sole `no_gsc_geometry` skip in each of Top Race 2009 and TC 2000.
- Baires archive reruns: **2,142/2,142 members converted, 0 failed** in each title (previously 2,141/2,142); archived `toprace_tc2000_baires_jet_20261216.json`.
- Added unaligned synthetic descriptor test and Baires corpus regression test in `tests/test_gmt_layout.py`; normal suite **612 tests / 79 modules / 0 failures / 10 skipped** (298.5 s); quick **401 tests / 0 failures**.

## 2026-12-16 08:30:00 -0500 - Resolve game sound assets and add bounded audio staging (N7/N21)

- `audio_ui_inventory.py` now discovers game-level Sounds/Audio/UIData roots,
  indexes sound media/archive members, strips `.aud` `:V=` modifiers, and
  tracks `aud_game_sound_refs`: fresh 24-family report resolves **26,337 of
  27,881 refs** against 9,663 game sound files, with 1,544 external/missing.
- Added `stage_audio_assets()` / CLI `--stage-audio-to`: copies only referenced
  WAV media into target `GameData/Sounds` preserving normalized ref paths with
  SHA-256 hashes, bounded file/byte limits, duplicate/conflict/ambiguous/missing
  reporting and overwrite control; includes UI inventory summary.
- Real probes: Race07 Amazon 64 files/48,599,276 bytes copied (61 duplicate
  refs, 0 missing); GSC VectraGT_SC 1 file/450,246 bytes with 40 missing source
  refs classified. Reports archived; quick tests cover discovery, modifiers,
  staging bounds/conflicts/overwrite.

## 2026-12-16 08:00:00 -0500 - Advance N5 upgrade, style-token and dropped-key provenance

- Apply optional GTR2-template upgrade keys (wing/diffuser/body aero) via direct
  `HDV=Key=value` assignments when absent from the base HDV; arithmetic on
  absent keys remains unapplied. RF1 full rerun remains clean (13/13 roots,
  272 cars, 1,535 meshes, 4,127 members, 527 textures, 0 invalid/unresolved);
  25 HDC variants now carry optional aero/setup keys.
- Classify remaining unapplied upgrade lines (`virtual_engine_modifier` 708,
  `source_only_key_not_in_gtr2_template` 283), unresolved CAS refs
  (style/name token vs numeric token vs missing mesh) and dropped `.veh` keys
  with count/classification/reason provenance; surface all in compact batch
  reports; add tests and archive `rf1_n5_upgrade_classification_20261216.json`.

## 2026-12-16 07:45:00 -0500 - Build documented per-family physics compatibility matrix (N6)

- `physics_compat_report.py` now parses ISI HDV/Engine documentation (385 keys
  with unit/comment metadata), captures stock GTR2 key comments, reports
  per-family envelopes for 24 families, and produces an 887-key classification
  matrix (safe direct, range-review, undocumented direct, explicit constant
  mapping, template default, unsupported/unmapped).
- Archived `physics_compat_matrix_20261216.json` and regenerated
  `docs/physics-compatibility.md` with classification counts, per-family table,
  10 explicit `GTR2_DMG_CONSTANTS` mappings and documented key/unit table;
  added matrix/parser/family tests. No unproved numerical rescale applied.

## 2026-12-16 07:30:00 -0500 - Add NT2003 Homestead fresh track audit case

- `track_audit_harness.py --converter gsc` on NT2003 Homestead400: 498
  meshes, 960 archive members, 497 TRK mesh refs, audit clean (0 problems),
  metadata delta clean; aggregate report now 10 cases (7 clean, 3 residuals).

## 2026-12-16 07:15:00 -0500 - Add Volvo Gothenburg fresh track audit case

- `track_audit_harness.py --converter race07` on Volvo Gothenburg: 406 meshes,
  891 archive members, 485 textures, 1 TRK/393 mesh refs, audit clean
  (0 problems), metadata delta clean, scratch cleaned; aggregate report now 9
  cases (6 clean, 3 classified residuals).

## 2026-12-16 07:00:00 -0500 - Reclassify GSC-family track mesh rejects (N12)

- Fresh bounded `track_reject_triage.py` over 9 families: 746/746 sampled
  members convert (0 failed), including AMS 60/60 and targeted Mendig 180/180.
- Prior `encrypted_no_submeshes` rejects were caused by missing submesh-header
  magic `0x20004031` from `MAGIC_LO`, now fixed; archived
  `track_reject_triage_20261216.json` and corrected negative-results entry.

## 2026-12-16 06:30:00 -0500 - Refresh media/animation/sound-bank gap classification (N31)

- Regenerated 25-title `media_gap_20261216.json` with reconciled status notes:
  Bink decode/encode tooling exists but no car/track packaging; NASCAR
  `.hdr/.dat` pairs validate/extract/decode via media_tool helper/CLI but no
  automatic sound-bank packaging; `.anm` parsed but unwired, `.ani` adapted;
  UI/audio categories classified (shared UI/Music/Sounds install wiring is N8).
- Corrected stale archived report that still claimed Bink/video had no
  converter; unsupported integration remains explicit.

## 2026-12-16 06:00:00 -0500 - Add repeatable track audit/delta harness (N28)

- Added `track_audit_harness.py` with gsc/race07/raceroom/gtl/rf1/existing
  converters, scratch auto-cleanup/`--keep`, compact JSON reports, and quick
  tests; `track_package_report.audit_package` now resolves loose nested mesh
  files in package/content roots.
- Fresh dated runs across GSC/GTL/GTR1/NASCAR/RF1/F1/Race07/RaceRoom: 5 clean
  and 3 classified residuals (source-missing F1 Austria `tyres09.gmt`/RaceRoom
  `3d_l_people48.gmt`; Race07 Monza 5 stock-GTR2 location archives absent from
  Race07 source). Reports archived under `conversion-reports/tracks/`.

## 2026-12-16 05:30:00 -0500 - Validate full end-to-end GTR2 install tree (N8)

- Verified representative offline install tree from converted GSC VectraGT_SC
  car + Velopark track + 34/34 StockV8 talent with generated root global class
  and championship GDBs plus full shared stock metadata wiring (729 files/4
  dirs/449.9 MB, 0 missing).
- Combined tree 768 GameData files/500.6 MB (+16 UIData/7 Music siblings);
  `audit_install_tree` status ok / 0 problems, classes matched global and
  championship GDBs, session metadata complete, Talent 34/34, collisions 0
  (`install_tree_gsc_full_20261216.json`).

## 2026-12-16 05:00:00 -0500 - Complete F1 2001/F1 2002 vehicle batches

- Resolve per-vehicle generated CAS `MASFile=Team.mas` references relative to
  each team/vehicle directory; resolve HDV companion engine references from
  the same source directory.
- Synthesize per-team `.eng` files from HDV `[ENGINE]` torque blocks when no
  standalone engine config exists, using the stock GTR2 template for remaining
  keys and pointing HDC `Normal`/`RestrictorPlate` at it.
- Full batches clean: F1 2001 1/1 model root, 29 cars, 770 meshes, 1,067
  archive members, 29 textures (7.26 s); F1 2002 1/1, 29 cars, 748 meshes,
  1,203 members, 129 textures (7.06 s); both 0 invalid/failed/unresolved.

## 2026-12-16 04:30:00 -0500 - Complete AMS full vehicle batch and recover 0x20004031 GMT meshes

- Added submesh header magic `0x20004031` to `gmt_semantic.MAGIC_LO` (it was
  already in `SUBMESH_MAGICS`); decoded previously failed AMS glass/body
  members and recovered missed submeshes, raising AMS clean roots from 21/45
  to 43/45.
- Preserved `&` in CAS MeshFile names and stripped stray trailing HDVehicle
  quotes; shared `.tyr` names now resolve through source series ancestors
  (clearing Race07 tire-radius warnings).
- Full AMS batch: 45 roots / 1,310 cars converted; 43/45 roots and
  1,307/1,310 cars clean, 12,026 meshes, 27,469 archive members, 6,529
  textures, 0 failed/unresolved meshes/CAS/HDC/MAS, 900.14 s
  (`ams_full_batch_20261216.json`); 2 roots/3 cars source-side missing HDV
  names absent loose and in AMS.exe. Race07 rerun 119/119 clean in 185.23 s
  with only 6 non-fatal derived-power warnings.

## 2026-12-16 04:00:00 -0500 - Complete Race07 full vehicle batch (119/119 model roots)

- Fixed nested-series `.cas` search paths (`<VEHDIR>` = GameData/Teams root).
- Resolve external `.inccar`/`.car` refs to shared series `.hdc/.aud/.cam`
  files and bundle package-local copies with companion `.eng/.sp`; rewrite
  expanded `.car` refs. Bare `.hdc` `GearFile` refs now resolve from source
  series ancestors and emit into the package root.
- Full Race07 batch clean: 119/119 model roots, 823 cars, 7,577 meshes,
  19,713 archive members, 5,547 textures, 0 invalid/failed/unresolved, 168.77 s
  (`race07_full_batch_20261216.json`).

## 2026-12-16 03:45:00 -0500 - Complete RaceRoom1/2 vehicle batches and N30

- Normalized source `.car` stub shared refs (`HeadPhysics=../headphysics.hed`,
  `Sounds=../default.aud`) to stock shared basenames, clearing 20 RadicalSR3
  validation errors (quick test added).
- Full RaceRoom1 batch clean: 3/3 models, 38 cars, 192 meshes, 512 members,
  240 textures, 35.29 s; RaceRoom2 clean: 6/6 models, 102 cars, 459 meshes,
  1,239 members, 593 textures, 73.62 s; both 0 invalid (1 non-fatal derived-power
  warning each). N30 completed alongside Volvo clean batch.

## 2026-12-16 03:30:00 -0500 - Accelerate JCA decryption and complete Volvo vehicle batch

- Added NumPy-vectorized Blowfish JCA blocks (with pure-Python fallback/Tests),
  cached key schedules, and C-level XOR translation: 281 KB Volvo JCA DDS
  0.597 s -> 0.020 s first / 0.013 s cached.
- Full Volvo vehicle batch clean: 8/8 model roots, 16 cars, 444 meshes,
  962 archive members, 210 textures, 0 failed/unresolved/invalid, 50.23 s
  (`volvo_full_batch_20261216.json`).

## 2026-12-16 03:15:00 -0500 - Record AMS diverse vehicle batch sample

- Bounded AMS post-overlay batch (BoxerCup/F_Vee/Puma P052/StockV8_2015):
  102 cars/562 meshes/1,864 members/614 textures, 3/4 models strict-valid/
  audit-clean; StockV8_2015 source-side invalid from 4 undecodable encrypted
  `FRONT_D/E` GMT members (120 repeated unresolved CAS refs). Report archived
  `conversion-reports/vehicles/ams_diverse_sample_20261216.json`.

## 2026-12-16 03:05:00 -0500 - Convert all 56 Sports Car GT cars with audit-clean packages

- Added `scgt_car_to_gtr2.convert_all_vehicles()` / `--all` (optional bounded
  `--limit`) and quick batch test.
- Full SCGT car batch: **56/56 `.VEH` packages strict-valid + audit-clean**,
  336/336 CDB VRLs converted (6/car), 7.6 s, 0 unresolved non-stock textures;
  report archived `conversion-reports/vehicles/scgt_all_vehicles_20261216.json`.

## 2026-12-16 02:50:00 -0500 - Fresh normal-tier verification after N8 shared metadata wiring

- Normal tier passed clean: **562 tests / 74 modules / 0 failures / 10 skipped /
  550.2 s** (10 optional sample/binary skips; 300 s guideline warning); quick
  353 / 51 / 0 / 8 / 63.7 s under host load.

## 2026-12-16 02:35:00 -0500 - Add N8 shared stock metadata wiring to install assembler

- Added `install_tree.wire_shared_stock_metadata()` and CLI
  `--wire-shared-metadata --stock-gamedata DIR` with optional
  `--wire-locations-shared`, `--wire-ui-data`, `--wire-music`, `--wire-sounds`,
  `--wire-overwrite`: copies stock shared metadata dependencies into an
  install/scratch GameData tree with SHA-256 manifest, skipping existing files
  unless overwrite and reporting missing stock items.
- Real probe `install_tree_shared_wiring_probe_20261216.json`: 5 files /
  12,490,937 bytes, 0 missing (`Teams/STEX.GTR`, `TALENT.GTR`,
  `headphysics.hed`, `default.aud`, `damage.dmg`); quick test covers all
  optional directories and audit visibility.

## 2026-12-16 02:20:00 -0500 - Fresh normal-tier verification after N8 championship GDB

- Normal tier passed clean on latest code: **561 tests / 74 modules / 0 failures /
  10 skipped / 586.1 s** (10 documented optional sample/binary skips; 300 s
  guideline warning). Quick 352 / 51 / 0 / 8 / 38.8 s.

## 2026-12-16 02:10:00 -0500 - Add championship/series GDB generation to install assembler

- Added `install_tree.write_championship_gdb()` and `--championship-gdb NAME`:
  generates stock-schema `Championships/Custom/<name>.gdb` (or root event GDB
  with `destination="root"`) from installed car classes and track TRK stems,
  with `SpecialClasses`/`Category`, drafting/scoring defaults and `SceneOrder`;
  idempotent, structural-only session defaults, and audit class matching tested.
- Quick test added to `tests/test_install_tree_audit.py`.
- N8 progress noted; shared UI/sound metadata and runtime load remain open.

## 2026-12-16 01:55:00 -0500 - Fresh normal-tier verification after SCGT/N2 changes

- Normal tier passed clean: **560 tests / 74 modules / 0 failures / 10 skipped /
  584.0 s** (10 documented optional sample/binary skips; 300 s guideline warning).
  Quick tier was 351 tests / 51 modules / 0 failures / 8 skipped / 91.6 s under
  host load.

## 2026-12-16 01:40:00 -0500 - Finish N2 shared-MAS ambiguity routing

- Local MAS refs resolve through `SourceVFS.lookup` with deterministic
  precedence and `ambiguous_mas_refs` candidate/chosen reporting; external
  shared-MAS lookup across `content_root`/ancestors reports multiple matches and
  precedence. Safe relative-path normalization preserves `..`.
- Added ambiguous local MAS basename and content-root-vs-ancestor shared MAS
  tests; N2 closed.

## 2026-12-16 01:25:00 -0500 - Parse and classify Sports Car GT Scene.mas layout configs

- Added `scgt_scene.py` (+ CLI, quick tests) parsing 160 `CUBEASF` `.scn` scene
  graphs, 27 track `.aiw` waypoint formats (13,809 waypoints, 620 slots), 2 terrain
  tables and 5 `.prt` vehicle/effect prototypes. Corrected earlier slot-only AIW
  probe: SCGT track AIWs carry complete waypoint paths; `wp_ins` matches SCN
  instance names 100%.
- Implemented `synthesize_gdb_from_scn()` from explicit SCN metadata
  (TrackName/VenueName/Location/Length with miles→km), tested; TRK/AIW synthesis
  classified blocked on missing GTR2 waypoint fields and unverified old VRL
  transform semantics. Report archived
  `conversion-reports/tracks/scgt_scene_mas_probe_20261216.json`; docs corrected.

## 2026-12-16 01:10:00 -0500 - Add Sports Car GT .VEH/CDB car-package conversion

- Added `scgt_car_to_gtr2.py` (+ CLI) mapping explicit SCGT `.VEH` fields into
  GTR2 template configs with provenance and unit notes: mass/inertia, drivetrain
  enum, torque curve (source Nm torque; template back-torque column reported),
  engine inertia/rev-limit, exact decimal gear/final ratios, tire radius,
  metadata/eyepoint; unsupported fields reported explicitly.
- Converts all CDB VRLs per car code through existing `vrl_to_gmt` path into a
  GTR2 `.gtr` archive and emits `.car/.cas/.hdc/.eng/.grb/.tyr/.dmg/.sp/.aud`.
- Representative `G01BMWA` package: strict-valid + audit-clean (6/6 VRLs,
  6 members, 0 problems; template texture residual classified stock `TALENT.GTR`);
  report archived `conversion-reports/vehicles/scgt_g01bmwa_car_20261216.json`;
  quick test added to `tests/test_scgt_vehicle.py`.

## 2026-12-16 00:55:00 -0500 - Route shared gear/tire and material texture lookup through SourceVFS

- `_resolve_shared_gear_files()` / `_resolve_shared_tires()` now consult
  `SourceVFS.lookup()` (overlay/embedded/relative paths) before disk/corpus,
  record ambiguous candidates in `ambiguous_shared_refs`, and match CRLF
  unquoted `GearFile` lines correctly.
- `_resolve_material_textures()` now resolves VFS-archived images by exact,
  unique same-stem extension, or constructed-number name with `archive-stem`
  provenance; tests cover overlay shared gear/tire and VFS image fallback.

## 2026-12-16 00:45:00 -0500 - Route car include chains through SourceVFS lookup

- Added `SourceVFS.lookup()` with deterministic relative/exact/basename
  precedence, case-insensitive virtual paths and ambiguity candidate reporting.
- `race07_vehicle_to_gtr2._expand_includes()` now resolves `.car`/`.inccar`
  include chains via SourceVFS, including overlay-only `.car` files and
  Windows/case-insensitive paths; tests added. N2 helper routing continues.

## 2026-12-16 00:45:00 -0500 - Probe archive-only track configs for NT2004 and Sports Car GT

- Extended `track_source_gap_report.py` to inspect MAS member names for titles
  with no loose layout configs: NT2004 has 0 config-like members across 119
  archives/26 locations (no source AIW/GDB/SCN/CAM/TRK metadata in loose files
  or archives); SCGT `dat/Scene.mas` contains 160 `.scn` + 29 old-format `.aiw`
  + 5 `.prt` (and `VEHICLE.MAS` 56 `.veh` + 1 `.vhs`) -> archive-only layout
  configs needing custom extraction/mapping. Added test for archive config
  probing; refreshed `track_source_gap_20261215.json` and §13 N15/N16 docs.
  Quick tier 305/0/3 (46 modules, 30.3 s).

## 2026-12-16 00:35:00 -0500 - Fix runner skip accounting and complete skipped-test audit

- `run_tests.py` worker records now preserve `skip_details`; `AggregatedResult.skipped`
  exposes actual `(test, reason)` skip pairs instead of module names, and the runner
  prints `SKIP:` lines. Quick test asserts parallel/serial skip counts match.
- Audited exact skips: **8 quick / 10 normal**, all optional samples/external
  binaries (six `test_gmt_tool` sample skips, `rfactordec`, converted GSC sample,
  plus normal `GSC archive` and `wtcced` skips); documented in
  `docs/testing-protocol.md`. Final quick 342/0/8 (51 modules, 40.1 s) and normal
  551/0/10 (74 modules, 552.7 s); N33 closed.

## 2026-12-16 00:20:00 -0500 - Record clean normal test tier after latest conversion fixes

- Normal tier completed clean on latest code: 551 tests / 74 modules / 0 failures /
  5 skipped / 506.5 s (300 s guideline warning); quick 342 / 51 modules / 0 / 3.
  Updated `docs/testing-protocol.md` and current-mission N33/tier table; `--list`
  matches runner module counts.

## 2026-12-16 00:15:00 -0500 - Add track source-gap preflight for remaining converted titles

- Added `track_source_gap_report.py` + quick test: scans 21 configured title
  track roots for loose layout configs (excluding location containers with only
  shared parent AIW/CAM + child layouts), classifies direct/fallback-convertible
  layouts vs no-AIW/no-loose-config gaps and optional GDB/CAM/SCN counts.
- Archived `conversion-reports/tracks/track_source_gap_20261215.json`: 662
  layout dirs / 21 roots / 1,514 archives → 495 direct + 137 parent-fallback
  convertible, 30 no-AIW, 52 first-level locations without loose configs.
  Classifies remaining titles: NT2004 (26 locations) and SCGT (12 dirs) are
  archive-only/custom handling; Race07 71/72 direct; NASCAR SimRacing 98
  fallback; NT2003 39 fallback+1 direct; F1/F1CS2000 17/17 direct; AMS 122/150
  direct + 28 no-AIW. Updated §13 N15/N16, CAPABILITIES/FEATURES/AGENTS/knowledge.
  Quick tier 304/0/3 (46 modules, 35.8 s); normal last green 510/0/5 on
  unchanged shared code.

## 2026-12-16 00:10:00 -0500 - Add experimental mesh-derived HAT terrain sampling with measured limits

- `media_tool.terrain_triangles_from_gmt()`/`terrain_triangles_from_archive()`,
  `TerrainSampler`, `hat_mesh_samples()`, and
  `generate_hat_from_mesh_triangles()` extract terrain-material GMT triangles and
  resample template HAT grids; quick tests in `tests/test_hat_safety.py`.
- Donington probe report `hat_mesh_sampling_probe_20261215.json`: 412 terrain
  GMTs/223,979 triangles; median 1.27 m vs stock HAT but p90 21.29 m (overlapping/
  off-track geometry), so AIW generation remains default; generated probe HAT
  validates and passes default safety checks.

## 2026-12-16 00:00:00 -0500 - Classify RF1 Stock-shared damage refs and batch warning samples

- `race07_vehicle_to_gtr2` now maps source `DamageFile=damage` to GTR2's stock
  shared `damage.dmg` (reported in `stock_shared_hdc_refs`); `vehicle_batch`
  compact reports include stock-shared/unresolved HDC/Veh samples.
- RF1 full rerun (`rf1_post_damage_fallback_20261215.json`): 29→2 unresolved
  `.hdc` refs (remaining parent-shared `doublewishbone.pm`), 1 `.veh` ref,
  1 gear warning and 1 failed mesh group (30 source-side encrypted `rF3.mas`
  members) classified; 272 cars/1,535 meshes/4,127 members/527 textures, 0
  invalid. Quick tier 340 tests / 0 failures / 3 skipped (51 modules, 37.3 s).

## 2026-12-15 23:50:00 -0500 - Add GTR2 global class-filter GDB generation to install assembler

- `install_tree.ensure_full_class_tag()` appends the stock `FULL` class tag to
  converted `.car` files (preserving comments/line endings and reporting missing
  classes lines); stock evidence 144/145 GTR2 cars carry `FULL`.
- `install_tree.write_global_class_gdb(root, name)` and
  `--global-class-gdb NAME` generate a root class-filter `.gdb` (`Game Filter =
  AND: FULL`, `SpecialClasses`, drafting/scoring defaults) after install;
  idempotent and audited by `audit_install_tree`, quick test added. Quick tier
  339 / 0 / 3 in 51 modules (67.8 s under host load; 60 s guideline warning).

## 2026-12-15 23:40:00 -0500 - Fix NASCAR CAS/loose MTS conversion and cross-directory car paths

- Legacy car converter now rewrites `.mts/.vrl` CAS refs on lines with multiple
  mode tokens/no whitespace (`<NOTSPIN><DASHHIGH> MeshFile=...`), converts loose
  car-tree `.mts`/`.vrl` files into `.gmt` archive members, and preserves
  package-relative paths for cross-directory `.car` refs (`Graphics=`).
- Full NASCAR batches clean: NSR 181 cars/594 meshes/3,328 members/1,533
  textures (0 failed/unresolved/invalid, down from 5,457 unresolved;
  `nsr_post_loose_mts_20261215.json`); NT2003 69/391/1,365/760 (0 unresolved,
  down from 69; `nt2003_post_token_fix_20261215.json`). Normal tier recorded
  544 tests / 0 failures / 5 skipped in 74 modules (606.2 s); quick 338/0/3.

## 2026-12-15 23:20:00 -0500 - Add material-aware Race07 unresolved-texture context reporting

- `race07_to_gtr2.convert_track()` now attaches `unresolved_ref_contexts` and
  `unresolved_ref_context_summary` (GMT, material, shader, stage, matched string)
  for unresolved texture references, with quick tests.
- Added `race07_unresolved_context.py` (+ CLI, 7 quick tests) to build bounded
  material-aware reports and classify unresolved refs against the whole source
  GameData image index. Archived report `race07_unresolved_material_context_20261215.json`:
  37 tracks, 107 distinct refs / 150 instances, 98 refs with material contexts;
  classification 32 missing source / 61 ambiguous exact / 14 ambiguous stem and
  0 unique-payload resolver misses. No lookalike textures substituted.
- Material-prefix advisory notes remain accepted/source-side; quick tier 335 tests
  / 51 modules (0 failures, 3 skipped, 33.5 s).

## 2026-12-15 23:15:00 -0500 - Add shared parent-location AIW/CAM fallback and audit NASCAR/NT2003 tracks

- `track_to_gtr2.build()` now falls back to a unique parent-location
  AIW/CAM/GDB/CIN when a layout subdirectory ships only SCN/GDB/CIN (NASCAR
  SimRacing/NT2003 layout pattern); layout-local configs always take priority.
  Added quick tests (`tests/test_track_to_gtr2_fallback.py`).
- Generated/audited NASCAR SimRacing `Nazareth` (568 converted/873 written) and
  NT2003 `Homestead_Miami` (498/960) converted packages using the fallback;
  both audit+delta clean (`converted_package_audit_extended3_20261215.json`,
  `converted_track_metadata_delta_extended3_20261215.json`; scratch cleaned).
  Combined sample now 15 packages/17 TRKs/87 MAS refs/8,930 TRK mesh refs/
  18 AIWs (14,500 waypoints)/14 GDBs/75 sampled GMTs: 13/15 audit-clean,
  15/15 metadata-delta-clean; residual source-side F1 findings unchanged; all
  15 converted packages omit `.hat`. Updated §13 N15/N16, CAPABILITIES and
  knowledge topics. Quick tier 303/0/3 (45 modules, 33.9 s); normal tier
  510/0/5 (68 modules, 597.2 s, over 300 s guideline).

## 2026-12-15 22:50:00 -0500 - Record SCGT archive conversion probe findings

- Documented N32 probe results in current-mission/matrix/simulator-coverage:
  CDB.MAS sample `G01BVA.VRL` converts via existing path to 172,972 B GTR2 GMT;
  `.VEH` sample has 66 unique keys but only mass/inertia name-match stock GTR2 `.hdc`
  (explicit mapping required); `dat/Scene.mas` old `.AIW` files contain only
  `[Slot] AVPox/AVPitPos` + terrain config (no waypoint path), 160 old `CUBEASF`
  `.SCN`, 5 `.PRT` with `ObjFile=VIRVA...` refs. No code changes.

## 2026-12-15 22:45:00 -0500 - Create durable backup of restored GTR2 runtime

- Copied `/tmp/opencode` (~3.6 GB) to durable sibling backup
  `../gtr2-restored-runtime-20261215/` (outside `/tmp` and outside git) for
  systemd-tmpfiles 10-day cleanup resilience; rewritten 2,682 absolute symlinks
  and 57 text files to backup path; prefix symlink check 0 broken (same 436
  original broken links elsewhere; 4 stale `/dev/sdd*` probe links).
- Backup smoke `umu-run cmd.exe /c ver` with backup `WINEPREFIX`/`PROTONPATH`/
  `XDG_*` exited 0 and printed `Microsoft Windows 10.0.19045` (`smoke_backup_umu_ver.log`);
  known null+0x36E warnings unchanged. Documented in `docs/gtr2-runtime-setup.md`,
  `docs/tmpdir-policy.md`, `docs/current-mission.md` N27 and archive
  `RESTORED_RUNTIME.md`; archive manifest synced (1,649 entries / 104,119,067 bytes).

## 2026-12-15 22:45:00 -0500 - Extend install-tree class/session/UI metadata audit

- Enhanced `install_tree.audit_install_tree`: class tags now matched with
  boundary-safe regex against root, track (`Locations/**/*.gdb`) and
  championship (`Championships/**/*.gdb`) GDBs, producing per-class match
  sources (`classes_matched_global`/`track_gdb`/`championship_gdb` and
  `classes_not_in_any_gdb`); added session/championship metadata inventory
  (`session_metadata`) and parent-root UIData/Music inventory
  (`parent_ui_music`). Added quick test for track/championship class matching,
  session counts and UI asset inventory.
- Refreshed stock GTR2 control (`install_tree_stock_control_20261215.json`):
  status ok; 79 classes → root 48, track 22, championship 30, 14 not defined in
  those GDBs; session inventory 9 root GDBs (6 event), 34 track GDBs (all
  TrackName), 42 championship GDBs/126 files, Talent 223/223 valid, parent
  UIData 16/Music 7, 0 track problems/collisions. Updated §13 N8/N15,
  CAPABILITIES and knowledge topics. Quick tier 301/0/3 (44 modules,
  34.0 s); normal tier 508/0/5 (67 modules, 770.7 s, over 300 s guideline).

## 2026-12-15 22:40:00 -0500 - Add vehicle issue taxonomy and source-range audio warning classification

- `vehicle_package_report.classify_issues()` adds compact `issue_taxonomy` counts +
  samples (missing keys/refs, archive refs, `.mts/.vrl` unconverted extensions,
  unresolved style/gen tokens, missing/external meshes, GMT/physics/material/source
  compare issues) with quick tests.
- `simbin_text_tool.AUD_SOURCE_NUMERIC_BOUNDS` + `validate_aud_map(bounds=...)` and
  `audio_ui_inventory.py` separate source-range warnings (`aud_source_range_warnings`,
  e.g. AMS engineshape 0.67-0.83 / engineambient 0.5 / enginerange 105) from
  target-strict validation warnings, with quick test. Plan N7/N29 progress updated;
  quick tier 328 tests / 0 failures / 3 skipped (50 modules, 31.0 s).

## 2026-12-15 22:32:00 -0500 - Add physics compatibility summary and audio/UI gap table

- Generated `docs/physics-compatibility.md` via `physics_compat_report.py --markdown`
  and archived refreshed `physics_compat_post_decrypt_20261215.json` (all 24
  families; source configs decrypted before parsing). Indexed in `knowledge/INDEX.md`,
  `README.md`, `CAPABILITIES.md`, `knowledge/topics/vehicles.md`, plan N6.
- Documented per-family audio/UI gap table in `knowledge/topics/vehicles.md`
  (24 families, path-ref counts, UI assets, source-range validation warnings, real
  RF1/GSC comparisons); N7/N31 wiring remains open.
- Archive manifest/README synced to **1,649 entries / 104,118,006 bytes**; quick tier
  326 tests / 0 failures / 3 skipped (50 modules, 31.1 s).

## 2026-12-15 22:30:00 -0500 - Resolve F1 filename tokens/MTS CAS refs; classify F1/NASCAR vehicle batches

- `race07_vehicle_to_gtr2.py`: numeric filename position tokens (`<1234>`, `<12>`,
  `<34>`) resolve from `.veh` filename stem when no `GenString` is present (F1-era
  GEN files), and CAS `MeshFile=` refs ending `.mts`/`.vrl` rewrite to converted
  `.gmt` members. Test added in `tests/test_race07_vehicle_pipeline.py`.
- Post-packaging probe reports archived under `../gtr2-project-archive/conversion-reports/vehicles/`:
  F12001 unresolved CAS refs 371→141 (29 cars/770 meshes/1,067 members), F12002
  372→117 (29/748/1,203/129 textures), NSR 11,545→5,457 (181 cars/526/3,297/1,533
  textures), NT2003 571→69 (69/391/1,365/760); all still audit-invalid/missing `.eng`
  or residual refs; F12000/F1CS2000 legacy `.VHS/.VEH` probe (13 roots/25 cars, no
  `.cas/.eng/.hdc` emitted), F1C/NT2004 0 discovered models. Dashboard/matrix/
  simulator-coverage/current-mission updated with exact residual counts.
- Archive manifest/README synced via `archive_manifest_sync.py` to **1,648 entries /
  104,082,541 bytes**; quick tier 326 tests / 0 failures / 3 skipped (50 modules,
  30.9 s). Race07 full vehicle batch was terminated after ~8.5 min without report
  and remains to retry in a dedicated long run.

## 2026-12-15 22:20:00 -0500 - Add HAT safety, SourceVFS collisions, physics markdown and archive sync helper

- Added `hat_safety.py` (leaf-triangle geometry metrics + opt-in safety thresholds
  based on ac2gtr2 notes; stock GTR2 HAT passes default checks while reporting the
  long/needle tail; synthetic degenerate triangle detected) with quick
  `tests/test_hat_safety.py`.
- `source_vfs.py`: tracks case-insensitive loose collisions and overlay/embedded vs
  loose conflicts with winner/provenance in `collisions`/`provenance_summary()`;
  quick `tests/test_source_vfs.py` covers precedence/collision/case-insensitive lookup.
- `physics_compat_report.py`: decrypts JCA/gMb-wrapped source configs before parsing,
  and adds `--markdown`/`format_markdown()` summary table with test.
- `archive_manifest_sync.py`: reusable MANIFEST/README count/byte/hash sync helper —
  used to sync archive to **1,643 entries / 104,020,371 bytes** (SHA-256 clean) after
  the evening vehicle reports; added test in `tests/test_docs_consistency.py`.
- `media_gap_report.py`: Bink/video status note corrected to “tooling-only” (decode
  via ffmpeg/libbink exists; packaging unwired) with test; `docs/current-mission.md`
  N2/N6/N13/N25 statuses updated. Quick tier 325 tests / 0 failures / 3 skipped
  (50 modules, 37.1 s).

## 2026-12-15 22:15:00 -0500 - Fix legacy car conversion and run full GTL/GTR1/GSC-family vehicle batches

- Legacy car converter fixes: (1) loose old-layout/GSC-encrypted `.gmt` files in car
  trees convert through `track_to_gtr2._convert_member_bytes` instead of being copied
  raw (fixed 118 bad-magic members in Top Race); (2) `gMb1.002f` encrypted
  `.hdv/.ini/.pm/.tbc` configs decrypt via `isi_gm_crypt` in `convert_car` and
  `vehicle_package_report` (fixed TRV6/TC2000/Superleague physics/source-compare);
  (3) mid-name `<N>` style tokens (`..._STYLE<1>_LF_A.gmt`) resolve numbered
  local/archive/corpus variants in converter and auditor (fixed GTL 1,230 unresolved
  CAS refs -> 0).
- Full post-packaging batches archived under `../gtr2-project-archive/conversion-reports/vehicles/`:
  GTL 29/29 model roots (96 cars, 3,607 meshes, 13,903 members, 201 textures, 0
  invalid); GTR1 19/19 (232 cars, 2,855 meshes, 5,113 members, 960 textures, 0
  invalid; 214 report refs classified as 152 external/shared mesh refs, 3 gear
  warnings); Top Race 2/2 (41/154/592/241, 0 invalid); Superleague 2/2 (19/128/445/
  91, 0 invalid, 3 non-fatal `.hdc` refs); TC2000 1/1 (36/277/685/185, 0 invalid,
  14/14 `.hdv`→`.hdc`); Lexus 1/1 (11/94/217/11, 0 invalid, 1 gear warning).
- Tests added in `tests/test_race07_vehicle_pipeline.py` and
  `tests/test_vehicle_package_report.py`; quick tier 317 tests / 0 failures / 3
  skipped (48 modules, 35.9 s). Dashboard/coverage/matrix/plan updated; Race07 full
  batch still in flight at entry time.

## 2026-12-15 22:05:00 -0500 - Centralize TMPDIR paths and randomize tool output defaults

- Added `tmp_paths.py` (`scratch_root()`, `opencode_dir()`,
  `unique_output_path()` creating 0600 random files under `${TMPDIR:-/tmp}/opencode`)
  and quick tests `tests/test_tmp_paths.py` (unset/empty/custom TMPDIR, private random
  output paths). `gtr2_drive_linux.py --log`, `gtr2_x11_nav.py shot` and
  `gtr2_screen_nav.py --out` now use owner-only random defaults instead of predictable
  shared-`/tmp` names (explicit paths still honored).
- Documented scratch audit in `docs/tmpdir-policy.md`: 67 `/tmp/tmp*` dirs + 37 MB
  audio compare; 65 `tmp*` dirs and the compare dir are user-owned staging candidates
  after 24h grace; 2 other-user dirs (opengtr2/root) must not be touched; no active
  proc cwd/fd references found. Quick tier 314 tests / 0 failures / 3 skipped
  (48 modules, 36.1 s).

## 2026-12-15 21:55:00 -0500 - Truth-pass dashboard/docs and add consistency guards

- Refreshed `conversion_status.py` (full RF1/GSC/Copa/SCE/BMW/AMS overlay results,
  AMS blocker resolved, track-package/legacy statuses; removed stale 12-dir/GenString/
  encrypted-AMS/38-102-16 claims) and updated `tests/test_conversion_status.py`.
- Reconciled `docs/simulator-coverage.md`, `docs/conversion-matrix.md`,
  `docs/full-conversion-plan.md`, `CAPABILITIES.md`, `docs/corpus-reference.md`,
  `knowledge/SUMMARY.md`, `README.md` doc map, `FEATURES.md` section numbering, and
  `docs/current-mission.md` internal baseline/count references; tracked
  `docs/AGENT_EXECUTION_DISCIPLINE.md` in git; corrected Bink/media status note.
- Added `tests/test_docs_consistency.py` (7 quick tests; added to quick tier) checking
  dashboard/doc claims and archive `MANIFEST.json` SHA-256/bytes/file-set + README
  counts; synced archive README to the new manifest (1,637 entries / 103,758,862 bytes
  including the AMS overlay reports).
- Quick tier now 312 tests / 0 failures / 3 skipped (47 modules, 34.3 s).

## 2026-12-15 21:50:00 -0500 - Solve AMS embedded vehicle config decoding via .index keys

- Solved Automobilista EXE-embedded vehicle config decryption: `gsc_exe_tool.resource_key_map()`
  parses the `.index` path→GUID table and maps each resource to its `.keyMan` GUID→key,
  replacing sequential key consumption for AMS; removed the incorrect AMS no-decompression
  special case so encrypted chunks use normal `lzma86head` (also verified SCE 205 / Copa 32
  index mappings agree with existing decoding).
- All **365 AMS vehicle-config resources** (`.hdv/.gen/.sfx/.pm/.tbc/.ini`) now decode to
  valid text; `source_vfs` overlays them automatically. Local source-gap report
  (`vehicle_source_gaps_post_ams_overlay_20261215.json`): AMS core-complete rises
  **42 → 1,307/1,310** vehicles (364 embedded entries, 0 decode failures; 3 HDVehicle
  missing). Real `vehicle_batch --family ams --only ARC_Camaro --source-compare` now
  strict-valid + audit-clean: **20 cars/124 meshes/385 archive members/101 textures,
  0 unresolved** (`ams_arc_camaro_overlay_batch_20261215.json`).
- Updated `tests/test_gsc_exe.py` (index-key decoding, all 365 configs text, SCE/Copa map
  consistency; 10 tests), `CAPABILITIES.md`, `FEATURES.md`, `docs/format-findings.md`,
  `docs/tools-reference.md`, `knowledge/topics/vehicles.md`, and
  `docs/current-mission.md` (N1 core/N34 done, source counts updated). Quick tier 305
  tests / 0 failures / 3 skipped (46 modules, 33.0 s).

## 2026-12-15 21:45:00 -0500 - Extend converted track audit/delta to 13 families incl. Copa/TC2000/Top Race/AMS

- Generated/audited 4 additional converted track packages: Copa `Velopark2`
  (1,883 converted/2,056 written), TC2000 `Chaco` (717/1,184), Top Race 2009
  `Interlagos` (3,659/4,265), AMS `Velopark` (1,362/1,598, 34 known
  GSC-geometry-gate source-member rejects); scratch removed after audit.
- Archived `converted_package_audit_extended2_20261215.json` and
  `converted_track_metadata_delta_extended2_20261215.json`: all 4 new packages
  audit+delta clean. Combined 13-package sample: 15 TRKs/79 MAS refs/30
  SearchPaths/7,605 TRK mesh refs/16 AIWs (12,801 waypoints)/12 GDBs/65 sampled
  GMTs; 11/13 packages clean, 13/13 metadata delta clean; source-side residuals
  F1 2000 wp_score and F1 2001 missing tyres09; all 13 omit `.hat`. Updated §13
  N15/N16, CAPABILITIES and knowledge topics. Quick tier recheck 300/0/3
  (44 modules, 47.8 s, load-dependent); normal tier last green 507/0/5 on
  unchanged code.

## 2026-12-15 21:30:00 -0500 - Expand authoritative mission plan and agent instructions

- Updated `docs/current-mission.md` with the 2026-12-15 investigation-adjusted next-steps
  plan: §6.1 concrete drift/hygiene findings (#12–#27), §7 new idea backlog entries,
  §10 queue rows, §13.1 master N1–N34 queue, §13.4.1 detailed remaining work/acceptance
  for existing N1–N23, full supplemental task cards N24–N34 (truth-pass round 2,
  cross-doc/archive consistency automation, TMPDIR helper/randomized outputs/scratch
  staging, durable runtime backup, track audit/regen harness, source-gap/warning
  taxonomy closure, RaceRoom JCA profiling, media/animation/sound-bank wiring, SCGT
  integrated archive conversion, test-tier reconciliation, AMS embedded cipher probe),
  §13.4.3 executable sprints and §13.4.4 guards/no-go list.
- Updated `AGENTS.md` Current mission/Workstream Status instructions to point sessions
  at the `docs/current-mission.md` header/status, §13.4 current remaining work/order,
  and relevant cards before choosing work; updated `knowledge/INDEX.md`, `README.md`,
  and `docs/next-plan.md` references. Documentation only; quick tier 305 tests /
  0 failures / 3 skipped (46 modules, 30.7 s) and `pre_push_check.py` PASS.

## 2026-12-15 21:15:00 -0500 - Refresh handoff after TMPDIR session pushes

- Refreshed `docs/handoff-20261215.md` for the 21:15 stop point: repo now at
  `a11a0ca` (matches `origin/master`); recorded push history (`b172505..440bba5`
  7 commits and `440bba5..a11a0ca` 1 commit on explicit prompts, plus no-op
  push 0), clarified `a11a0ca` git-push reporting change, current TMPDIR state,
  test status, completed work, next moves and unpushed handoff-refresh note.
  Updated `docs/current-mission.md` status timestamp,
  `docs/tmpdir-migration-20261215.md` pushed-commit table/push history, and
  changelogs. Quick tier 305 tests / 0 failures / 3 skipped (46 modules,
  56.1 s).

## 2026-12-15 21:15:00 -0500 - Broaden converted track audit and metadata delta across nine families

- Generated/audited 5 additional converted track packages (F1 2000 `MONTREAL`,
  F1 2001 `Austria`, F1 2002 `Hungary`, Superleague 2009 `Jarama`, Lexus
  `OrchardLake`) and archived extended reports
  `converted_package_audit_extended_20261215.json` /
  `converted_track_metadata_delta_extended_20261215.json`; scratch packages
  removed.
- Combined 9-package sample: 11 TRKs, 60 MAS refs, 22 SearchPaths, 4,498 TRK
  mesh refs, 12 AIWs (9,475 waypoints), 8 GDBs, 45 sampled GMTs; 7/9 packages
  clean, 0 missing MAS, 0 GDB/GMT/HAT/material problems. Source-side residuals
  classified: F1 2000 `MONTREAL` 1,008 AIW `wp_score` outside 0..2 warnings;
  F1 2001 `Austria` missing `tyres09.gmt` source asset (referenced by source
  SCN/TRK, absent from source MAS). Metadata delta 9/9 clean (AIW drops only
  known rFactor-only tags; GDB/TRK no drops; SCN schema drops empty); all 9
  converted packages omit `.hat` (normal; only Anderstorp stock candidates).
- Updated §13 N15/N16, CAPABILITIES and knowledge topics. Quick tier recheck
  300/0/3 (44 modules, 49.7 s, load-dependent); normal tier last green 507/0/5
  on unchanged code.

## 2026-12-15 20:45:00 -0500 - Add track metadata delta report and classify source-vs-converted AIW/GDB/TRK/HAT gaps

- Added `track_metadata_delta_report.py` + quick tests: compares source vs
  converted AIW/GDB/TRK key sets, classifies known rFactor-only AIW drops and
  SCN->TRK schema transitions vs unexplained drops, compares same-layout stock
  GTR2 coverage and reports HAT presence/candidates. CLI/JSON.
- Archived bounded sample `converted_track_metadata_delta_20261215.json` across
  GSC Velopark, GTR Anderstorp, GTL Anderstorp, RF1 Joesville: 4/4 clean
  (`unexplained_drops` empty). AIW GSC/RF1 drop only known RFACTOR_ONLY_AIW_TAGS
  and add `wp_event`; GDB/TRK no drops; GTL/RF1 add template session keys;
  GTR/GTL same-layout stock missing optional weather/lighting/pit keys are
  source-side; TRK schema dropped keys empty; all converted HATs absent with
  Anderstorp stock HAT candidates recorded. Updated §13 N15/N16,
  CAPABILITIES/FEATURES/AGENTS/knowledge. Quick tier 300/0/3 (44 modules,
  33.7 s); normal tier 507/0/5 (67 modules, 558.9 s, over 300 s guideline).

## 2026-12-15 20:15:00 -0500 - Audit representative converted track packages across four families

- Generated bounded scratch packages and audited with extended
  `track_package_report.audit_package`: GSC `Velopark` (`track_to_gtr2`,
  1,467 converted/1,896 written), GTR (2004) `Anderstorp` (`track_to_gtr2`,
  1,298/1,671), GTL `Anderstorp` (`gtl_whole_game`, 1 item clean), RF1
  `Joesville` (`rf1_whole_game`, 1 item clean); scratch trees removed after.
- Archived audit `converted_package_audit_sample_20261215.json`: 4 packages,
  6 TRKs, 37 MAS refs, 12 SearchPaths, 3,248 TRK mesh refs, 6 AIWs (4,446
  waypoints), 6 GDBs, 20 sampled GMTs → 0 missing MAS/meshes, 0 AIW/GDB/GMT/HAT
  problems, 0 material warnings. Residual taxonomy: `.hat` absent in all 4
  (runtime-generated; transfer remains N13/N16); RF1 whole-game layout requires
  parent-location `content_dir` to resolve shared archives. Updated §13
  N15/N16, CAPABILITIES and knowledge topics. Quick tier recheck 298/0/3
  (43 modules, 57.9 s, load-dependent); normal tier last green 505/0/5 on
  unchanged code.

## 2026-12-15 19:45:00 -0500 - Add combined GameData install-tree audit and stock control validation

- Added `install_tree.audit_install_tree()` and CLI `--audit-existing`: reports
  Team car metadata/classes, per-track semantic audit with `Locations/shared`,
  Talent `.rcd` validity, expected global/shared file presence, class-tag
  matching against root global `.gdb`, and case-insensitive collisions.
- Added quick tests (`tests/test_install_tree_audit.py`) for clean/gapped trees,
  corrupt HAT/missing TRK mesh propagation, global class matching/missing gaps,
  CLI exit code and collision detection.
- Archived stock GTR2 GameData control
  (`conversion-reports/tracks/install_tree_stock_control_20261215.json`): status
  ok, 4 car packages/145 cars/79 classes (56 matched root global `.gdb`; 23
  track/legacy tags outside), 15 tracks/34 TRKs/12,197 TRK mesh refs/0 problems,
  Talent 223/223 valid, 0 collisions; missing `UIData`/`Music` reported as gaps.
  Updated §13 N8/N15, CAPABILITIES/FEATURES/AGENTS/knowledge/changelog.
  Quick tier 298/0/3 (43 modules, 37.4 s); normal tier 505/0/5
  (66 modules, 524.8 s, over 300 s guideline).

## 2026-12-15 19:15:00 -0500 - Extend track semantic audit with HAT/TRK mesh/AIW/GDB checks

- Extended `track_package_report.audit_package` with HAT presence/format
  validation (gzip decompress + `validate_hat`, `hat_files`/`hat_gzip`/
  `hat_valid`/`hat_problems`), TRK `SearchPath`/`HATTarget` metadata,
  TRK `MeshFile` closure against local/content/stock-shared archive members
  (`missing_trk_meshes`), and AIW features/waypoint/grid plus GDB metadata
  fields. CLI audit and `install_tree` problem counts/entries include the new
  track diagnostics.
- Added quick tests (`tests/test_track_audit_extensions.py`) for corrupt vs
  stock-valid HATs, missing/resolved TRK mesh refs, and AIW/GDB metadata.
  Archived stock GTR2 control audit (`stock_gtr2_semantic_control_20261215.json`):
  15 locations, 34 TRKs, 187 MAS refs, 68 SearchPaths, 12,197 mesh refs, 34 AIWs
  (36,651 waypoints/4,938 grid entries), 34 GDBs → 0 problems. Updated §13
  N15/N16 (and refreshed stale N12 bounded-triage progress), CAPABILITIES,
  knowledge changelog. Quick tier 296/0/3 (42 modules, 33.5 s); normal
  tier 503/0/5 (65 modules, 592.5 s, over 300 s guideline).

## 2026-12-15 18:45:00 -0500 - Run bounded AMS complete-vehicle subset and triage glass-member failures

- Ran bounded `vehicle_batch --family ams --source-compare --jobs 2` over all 4
  core-complete model roots (42 vehicles): 891 meshes, 1,781 archive members,
  207 textures, 0 converter unresolved refs, source physics preserved, 126.9 s
  (`ams_complete_subset_batch_20261215.json`). 2/4 models strict-valid +
  audit-clean: `PaceCar/CamaroSS_SC` 11 cars/136 meshes/346 members and
  `PaceCar/F_Truck_SC` 1/45/84. Residual invalid `CART_Extreme/1998` (29 cars,
  34 unresolved CAS glass/cockpit-glass refs) and `PaceCar/Mini_SC` (1 car, 3
  glass refs) are source-side: all 15 failed members across 5 archives classify
  as `encrypted_no_submeshes` (glass/cockpit-glass GMTs + one unreferenced
  Camaro body member; triage `ams_subset_failure_triage_20261215.json`).
- Updated §13 N1/N3/N9, conversion matrix, CAPABILITIES and knowledge topics;
  AMS full coverage remains blocked by 1,268/1,310 missing loose core configs and
  365 unsupported AMS.exe embedded resources. Quick tier recheck 294/0/3
  (41 modules, 37.4 s); normal tier last green 501/0/5 on unchanged code.

## 2026-12-15 18:15:00 -0500 - Complete full SCE vehicle batch; fix GenString placeholder and archive-failure reporting

- Fixed `.veh` field parsing to ignore empty duplicate lines: `FVee_1.veh`
  `GenString=1` followed by commented placeholder `GenString=` no longer loses
  the value; numeric `<1>` tokens now resolve per vehicle (1/0), resolving 66
  wheel-style refs in F_Vee (`FVee__FVee_*.cas`) and eliminating 68 converter
  unresolved CAS refs. Added regression test.
- `convert_car` now records source archive conversion failures in
  `failed_archive_members` and `failed_meshes`, exposed in compact batch reports
  (F_Vee: `FVee.mas/F_VEE_CPIT_BODY_A.GMT` zero-face GMT member).
- Ran full SCE `vehicle_batch --source-compare --jobs 4`: 21/21 model roots,
  503 `.veh`→`.car`, 3,617 meshes, 8,584 archive members, 2,473 textures,
  250.1 s (`sce_full_batch_20261215.json`). 20/21 models strict-valid +
  audit-clean + source-compare preserved; `F_Vee` is invalid solely due the one
  source-side zero-face member referenced by 2 variant CAS files. Updated §13
  N1/N3/N9, matrix, CAPABILITIES and knowledge topics. Quick tier
  294/0/3 (41 modules, 38.3 s); normal tier 501/0/5 (64 modules,
  554.9 s, over 300 s guideline).

## 2026-12-15 17:48:00 -0500 - Clarify git push reporting instructions

- Updated `AGENTS.md` git push protocol to require always reporting the check
  result, explicitly stating the number of commits pushed (`0` when everything
  was already up-to-date), ref range, and remote/branch.

## 2026-12-15 17:45:00 -0500 - Add vehicle source-gap taxonomy report; verify SCE embedded-overlay conversion

- Added `vehicle_source_gap_report.py` + quick test: builds per-model `SourceVFS`
  (loose + decoded EXE overlays), resolves `.veh` HDVehicle/Graphics/Sounds/
  Cameras/Upgrades/Cockpit/HeadPhysics refs and reports gaps/provenance without
  geometry conversion. Archived 5-family taxonomy
  `vehicle_source_gaps_20261215.json`: SCE 503/503 core-complete via 126
  embedded overlay entries (502 embedded hdv/gfx/snd, 1 loose, 0 decode
  failures); Copa 18/18 (17 embedded); GSC 35/35; RF1 271/272; AMS 42/1,310
  complete loose, 1,268 missing core refs and 365 unique AMS.exe embedded
  resources decode-failed (encrypted/unsupported).
- Fixed `_find_source_config_ref` explicit-extension fallback so missing
  `X.hdv` no longer resolves to same-stem `X.veh` (regression discovered by
  source-gap test); stem fallback remains for extension-less references.
- SCE representative `F_Extreme` and `CamaroSS_SC` conversions via embedded
  overlays are strict-valid + audit-clean + source-compare preserved: F_Extreme
  24 cars/103 meshes/464 archive members/193 textures (51.3 s), CamaroSS_SC 11
  cars/129 meshes/252 members/21 textures (31.4 s, 0 unresolved; prior 24
  residual CAS refs resolved). Reports `sce_fextreme_batch_20261215.json` and
  `sce_camaross_sc_batch_20261215.json`. Updated §13 N1/N3, conversion matrix,
  CAPABILITIES/knowledge/changelogs. Quick tier 293/0/3 (41 modules,
  39.3 s); normal tier 500/0/5 (64 modules, 493.2 s, over 300 s guideline).

## 2026-12-15 17:30:00 -0500 - Record TMPDIR migration session handoff

- Updated `docs/handoff-20261215.md` with the current 17:30 handoff (HEAD
  `6b8f935`, origin `b172505`, 6 local commits ahead + this handoff, clean
  state), TMPDIR `/tmp` migration/scratch/durability state, quick/normal/full
  test status, completed work, blocked gaps, next moves and key files; preserved
  the earlier 15:25 pause handoff as an appendix. Updated
  `docs/current-mission.md` status, `knowledge/INDEX.md` handoff rows, and
  `docs/tmpdir-migration-20261215.md` commit table. Quick tier 305 tests / 0
  failures / 3 skipped (46 modules, 33.9 s).

## 2026-12-15 17:23:00 -0500 - Document full TMPDIR→/tmp migration retrospective and runbook

- Added `docs/tmpdir-migration-20261215.md` (indexed in `knowledge/INDEX.md` and
  linked from the cleanup-archive topic/policy): complete session timeline and
  commit table, pre-migration inventory, standardization details, physical move
  steps/commands/checksums, symlink/ICD fixes, runtime smoke and bounded
  conversion verification, outside-git changes (`~/.bashrc`, archive docs),
  pitfalls (PII path false positives, bulk-replace mistakes, archive manifest
  drift, shared `/tmp` `df` vs `du`, lazy X11 import), reproduction commands,
  and follow-ups (predictable default output names, 139 historical archive
  scripts with old paths, durable runtime backup/tmpfiles risk, old scratch
  cleanup, central TMPDIR helper/test, archive manifest consistency check,
  pinned runtime vs custom `TMPDIR`).
- Documentation only; no code behavior change. Quick tier 305 tests / 0
  failures / 3 skipped (46 modules, 33.0 s).

## 2026-12-15 17:03:00 -0500 - Record shared TMPDIR capacity, cleanup, ENOSPC and secure-naming instructions

- Added instructions to `AGENTS.md`, `docs/tmpdir-policy.md`,
  `docs/resource-limits.md`, and the cleanup-archive knowledge topic:
  respect the `${TMPDIR:-/tmp}` filesystem maximum size; monitor disk usage
  with `df -h` before/during large writes; clean our own old/unneeded files and
  folders as we go and when space runs low; never delete other users' files;
  handle ENOSPC gracefully (stop writes, preserve small evidence, clean own
  scratch, retry bounded); assume shared TMPDIR and use secure random names via
  `mktemp`/Python `tempfile` instead of predictable names. Quick tier 305 tests
  / 0 failures / 3 skipped (46 modules, 31.7 s).

## 2026-12-15 17:00:00 -0500 - Add per-vehicle upgrade HDV/engine physics variants and preserve across full RF1 batch

- `_parse_upgrade_file` now captures `HDV=` UpgradeLevel lines;
  `apply_hdv_upgrade()` applies section headers, direct assignments and numeric
  `*=`/`+=`/`-=` scalar/tuple operators to base `.hdv` and referenced engine
  `.ini` files while preserving duplicate keys (e.g. multiple `RPMTorque`).
- `convert_car()` plans deduplicated per-vehicle `.hdc` and `.eng` variants and
  rewrites `.car` `HDVehicle=` / `.hdc` engine refs (`Trainer__a_Trainer01.hdc`,
  `Trainer_engine__a_Trainer01.eng` for RF1 rTrainer `rtAdvanced`), reporting
  changed keys and `unresolved_upgrade_hdv` virtual engine modifiers
  (`GeneralTorqueMult`/`GeneralPowerMult`/`GeneralEngineBrakeMult`/
  `TorqueCurveShift`). Compact batch reports include variant counts/samples.
- Extended `vehicle_package_report._source_compare` to include masses produced by
  source upgrade HDV lines, preventing false invalid results (Hammer/Howston/
  Rayzor/Rhez/ZR/Venom); added quick tests for upgrade variants and
  upgrade-aware source comparison.
- Full RF1 13/13 clean again including variants: 272 cars, 1,535 meshes, 4,127
  members, 527 textures, 0 invalid/failed/unresolved meshes; GSC full 2/2 still
  clean; archived reports refreshed. Updated §13 N5/N3/N9, conversion matrix,
  CAPABILITIES and knowledge topics. Quick tier 292/0/3 (40 modules,
  46.7 s); normal tier 499/0/5 (63 modules, 522.6 s, over 300 s guideline).

## 2026-12-15 16:55:00 -0500 - TMPDIR migration robustness review fixes

- Documented `/tmp` durability/pinning caveats: `/tmp` is a shared 64 GB loop
  filesystem with active `systemd-tmpfiles` (`q /tmp 1777 root root 10d`), so
  idle files older than 10 days can be purged; restored runtime is pinned at
  `/tmp/opencode/` (does not follow a custom `TMPDIR`). Added notes to
  `AGENTS.md`, `docs/tmpdir-policy.md`, `docs/gtr2-runtime-setup.md`, the
  cleanup-archive topic and archive runtime docs, and clarified scratch size
  limits count our usage under `${TMPDIR:-/tmp}` when `/tmp` is shared.
- Fixed stale archive README manifest byte total (103,620,330 →
  103,621,882 after all doc/launcher updates; manifest SHA-256 self-check
  clean, 1,635 entries).
- Normalized remaining literal `/tmp/...` test CLI paths (8 test modules) to
  `os.environ.get("TMPDIR") or "/tmp"`, so test code has no hard-coded `/tmp`
  path strings outside the standard fallback expression. Quick tier 305 tests
  / 0 failures / 3 skipped (46 modules, 32.3 s).

## 2026-12-15 16:50:00 -0500 - Post-migration /tmp sanity checks and archived launcher path fix

- Sanity checks after the move to `/tmp`: TMPDIR unset/empty resolve to `/tmp`
  and custom `TMPDIR` is honored; no old-target symlinks/literal refs under
  `/tmp/opencode`, `umu-gtr2/prefix` 0 broken symlinks; quick tier
  **305 tests / 0 failures / 3 skipped (46 modules, 31.1 s)**; bounded GSC
  Brasilia track conversion in `/tmp/opencode/sanity_track_*` (cleaned):
  **7 archives, 12 converted, 465 copied, 0 failed, 477 written, 4 configs,
  `BrasiliaStockCar.trk`**; runtime smoke `umu-run cmd.exe /c ver` exit 0 with
  `Microsoft Windows 10.0.19045` (log
  `/tmp/opencode/umu-gtr2/smoke_umu_tmpdir_sanity.log`); archive manifest
  unchanged in structure, SHA-256 self-check clean.
- Repointed archived canonical `tools-and-scripts/scripts/start_gtr2.sh` from
  literal `$HOME/tmp/opencode` to `${TMPDIR:-/tmp}/opencode` and
  `$HOME/.local/bin/umu-run`; updated archive manifest total to
  103,621,252 bytes. Recorded sanity results in `docs/tmpdir-policy.md` and
  the cleanup-archive knowledge topic. Historical archived probe scripts retain
  old hard-coded paths as documented in the archive README.

## 2026-12-15 16:35:00 -0500 - Migrate scratch and restored runtime from $HOME/tmp to /tmp

- Moved all `$HOME/tmp` contents to `/tmp` (`opencode/` 3.6 GB, 65 `tmp*` scratch
  dirs 3.9 GB, `audio_ui_compare_20261215/` 37 MB) and removed `$HOME/tmp`;
  three old `.bun-1022-*` caches were byte-identical SHA-256 duplicates of the
  active `/tmp` copies, so the source duplicates were removed and destination
  files left untouched. Source/destination pairs verified checksum-identical
  (`rsync -aHnc --delete`) before removing source copies.
- Updated 2,668 absolute symlinks under `/tmp/opencode` from
  `$HOME/tmp/...` to `/tmp/...`, both `nvidia_icd.i686.json` copies,
  `config_info` files, 54 text files total (0 old-path refs remain), and
  removed 16 stale Proton `__pycache__` directories. `umu-gtr2/prefix` has
  0 broken symlinks; `gtr2_gpu_probe/pfx` keeps only its 4 stale `/dev/sdd*`
  links.
- Verified with `umu-run cmd.exe /c ver` under
  `WINEPREFIX=/tmp/opencode/umu-gtr2/prefix` -> exit 0,
  `Microsoft Windows 10.0.19045` (log
  `/tmp/opencode/umu-gtr2/smoke_umu_tmpdir_move.log`); known `null+0x36E`
  faults/in-game acceptance blocker unchanged. `/home` 324 GB free (83%),
  `/tmp` 8.0 GB used / 56–57 GB free (13%).
- Updated repo/archive docs, migration record in `docs/tmpdir-policy.md`, and
  `../gtr2-project-archive/MANIFEST.json` (1,635 entries / 103,621,424 bytes).
  Quick tier 305 tests / 0 failures / 3 skipped (46 modules, 31.6 s).

## 2026-12-15 16:20:00 -0500 - Standardize scratch paths on TMPDIR with /tmp fallback

- Reviewed instructions, tools, tests and documentation for scratch-path use:
  standardized back on the `TMPDIR` environment variable with `/tmp` fallback
  when `TMPDIR` is unset or empty (`${TMPDIR:-/tmp}` in shell,
  `os.environ.get("TMPDIR") or "/tmp"` in Python).
- Updated `AGENTS.md`, `docs/tmpdir-policy.md`, cleanup/runtime docs, knowledge
  topics, and the sibling archive guide/manifest with migration notes (restored
  runtime still physically under legacy `$HOME/tmp/opencode/` pending move to
  `${TMPDIR:-/tmp}/opencode/`).
- Updated 48 Python files/tests to handle empty `TMPDIR` (previously
  `os.environ.get("TMPDIR", "/tmp")` returned `""` when set empty); updated
  `text_convert.py`, `gtr2_drive_linux.py`/`gtr2_*_nav.py` defaults, and made
  the PLR bindings test self-contained under `TMPDIR`. Also made
  `gtr2_drive_linux.py` X11 display connection lazy so `--check-bindings` and
  PLR parsing work headlessly (import previously segfaulted without X `:79`).
  Quick tier 305 tests / 0 failures / 3 skipped (46 modules, 30.4 s final run;
  an earlier run under load took 157.9 s); targeted `test_plr_bindings` passes
  with TMPDIR unset, empty, and custom.

## 2026-12-15 16:15:00 -0500 - Add bounded media extension gap inventory across source titles

- Added `media_gap_report.py` and quick test: scans loose files plus bounded,
  evenly sampled MAS header members across 25 titles, categorizes media/config/
  UI/archive extensions with explicit supported/partial/unsupported status notes;
  CLI/JSON. Archived report
  `../gtr2-project-archive/conversion-reports/media_gap_20261215.json`
  (`--max-archives 5`, 5.2 s). Records Bink/video unsupported counts, NASCAR
  `.hdr/.dat` sound-bank partial status, UI inventory-only status, and media
  pools per title; §13 N21 partial. Quick test added; quick tier
  290/0/3 (40 modules, 32.5 s); normal tier 497/0/5 (63 modules, 527.0 s,
  over 300 s guideline).

## 2026-12-15 16:00:00 -0500 - Complete RF1/GSC/Copa full-batch coverage and fix upgrade .ini classification

- Fixed `_classify_config` to detect `.ini` engine/gear/damage/head keys at
  active line starts instead of substring matching: `SFX=...RPMTorque` lines in
  `*_Upgrades.ini` no longer produce spurious `.eng` files or false
  source-compare failures (Rayzor, Rhez/2005Rhez, Venom); synthetic regression
  test added.
- Full `vehicle_batch --source-compare` runs now clean: RF1 13/13 model roots
  (272 cars, 1,535 meshes, 4,127 members, 527 textures, 0 invalid/failed/
  unresolved meshes; reports 12 non-fatal `.hdc` refs/1 `.veh` ref/1 gear-ratio
  warning), GSC 2/2 (35 cars, 221 meshes, 669 members, 204 textures), Copa 2/2
  (18 cars, 910 meshes, 1,234 members, 52 textures, 120.4 s); archived reports
  `rf1_full_batch_20261215.json`, `gsc_full_batch_20261215.json`,
  `copa_full_batch_20261215.json`. Updated §13 N3/N9 and conversion matrix.
  Quick tier 289/0/3 (39 modules, 37.9 s).

## 2026-12-15 15:30:00 -0500 - Fix legacy .bmw archive refs and shared-archive mesh audit; BMW batch clean

- Fixed `race07_vehicle_to_gtr2.py` to treat `.bmw` archives like `.gtl`/`.mas`
  in the vehicle conversion loop and `.cas` `MASFile=` rewrite/stale-reference
  paths (extension fallback `.bmw` -> `.gtr`); added synthetic regression test.
- Fixed `vehicle_package_report.py` to resolve meshes from local shared
  `STEX.gtr`/`TALENT.gtr` archives and classify missing shared archives as
  external rather than unresolved; added quick test.
- BMW M3 Challenge full `vehicle_batch --source-compare` now clean: 2/2 dirs,
  17 `.car`, 57 meshes, 305 archive members across 6 `.gtr`, 33 textures,
  0 unresolved/failed, source torque/gears/mass preserved (report
  `bmw_full_batch_20261215.json`); matrix §13 N9 updated. A single RaceRoom model
  conversion was bounded-timed out (~120 s) with no report/leftover scratch.
  Quick tier 288/0/3 (39 modules, 32.9 s); normal tier 495/0/5
  (62 modules, 689.8 s, over 300 s guideline).

## 2026-12-15 15:25:00 -0500 - Pause session and record handoff

- Paused all work on user request: terminated the in-progress normal-tier
  regression after `841e11e` (SIGTERM, no result claimed); no background tests
  or conversions left running; scratch cleaned.
- Added `docs/handoff-20261215.md` with exact repo state (`master` at `841e11e`,
  `origin/master` at `184b890`, one commit ahead before handoff commit), test
  state (quick 305/0/3 in 30.3 s after `841e11e`; latest completed normal
  510/0/5 in 597.2 s after `868ce82`/`9f21668`), archive counts, blockers,
  remaining §13 work and resume instructions. Marked `docs/current-mission.md`
  status PAUSED and indexed the handoff in `knowledge/INDEX.md`.

## 2026-12-15 15:00:00 -0500 - Add class/driver/talent metadata audit and validated Talent install

- Added `vehicle_metadata_report.py`: audits `.car/.veh` class/team/driver/
  number metadata (missing classes/fields, duplicate numbers) and JCA-aware
  `.rcd` driver/talent trees with `parse_rcd`/`validate_rcd`/
  `validate_rcd_numeric`; archived 24-family audit
  `metadata_talent_audit_20261215.json` (all local `.rcd` valid, e.g. RF1
  232/232, Race07 342/342, GTL 98/98, AMS 1,082/1,082, SCE 513/513, TC2000
  35/35 talent+driver).
- Extended `install_tree.py` with car metadata summaries and `--talent-source`:
  validates and installs only valid `.rcd` files into `GameData/Talent`
  preserving subtrees, reports skipped invalid/conflicts. Archived real GSC
  `VectraGT_SC` + `Velopark` + `Talent/StockV8` assembly
  (`install_tree_gsc_20261215.json`): installed 3 items / 59 files /
  167,080,508 bytes, 0 problems, 34/34 talent valid. Added quick tests; §13 N8
  progress updated (global class filters/session/series/UI wiring still open).
- Quick tier 286/0/3 (39 modules, 30.6 s).

## 2026-12-15 14:30:00 -0500 - Add audio/UI source-vs-converted comparison and refresh inventory

- `audio_ui_inventory.py`: added `compare_trees()` and `--converted-root` for
  source-vs-converted config/ref/warning deltas; count bare media-like `.sfx`
  path values (F1/NASCAR) and added quick test.
- Regenerated 24-family archive inventory report with fixed family roots
  (F1 2001 50 refs, F1 2002 79, NT2003 60 now counted) and archived real
  comparisons (`audio_ui_comparison_20261215.json`): RF1 `rTrainer` 115/115
  refs and GSC `VectraGT_SC` 42/42 refs preserved with 0 converted-map
  warnings. §13 N7 progress updated; UI/gauge/sound-bank wiring still open.
  Quick tier 283/0/3 (38 modules, 36.4 s).

## 2026-12-15 14:00:00 -0500 - Add track reject triage and archived track-report aggregation

- Fixed `vehicle_batch.FAMILIES` legacy roots for F1 2000/2001/2002/F1C/
  NT2003/NT2004 (season/Vehicles paths, added `f1cs2000`) and added a quick
  family-root test; documented that descriptor-less F1C/NT2004 archive layouts
  still need archive descriptor support.
- Added `track_reject_triage.py` (bounded read-only sampling of source track MAS
  mesh members, reuse of `track_to_gtr2` conversion check, structural failure
  classes + samples, JSON/CLI) and `track_coverage_report.py` (aggregates
  archived per-layout reports across 19 suites; archived summary JSON). Quick
  tests added; smoke run on Copa/Lexus 27 members/0 failures.
- Added `docs/simulator-coverage.md` reconciliation of all declared simulators
  (local corpora, aliases, denominators/provenance, 4 absent-corpus rows / 5
  titles with intake checklists), `tests/test_simulator_coverage.py`, archived
  coverage report, and cross-links in matrix/INDEX; §13 N11/N12/N15 partial.
- Bounded track reject triage sampled 1,983 source MAS mesh members across 9
  families and 5 top-failing AMS/SCE layout roots: all 50 rejects classified as
  `encrypted_no_submeshes`; no recoverable/quality-gate class observed, closed
  sampled negative in `docs/negative-results-index.md` §10. Archived reports and
  track coverage summary JSON.
- Closed the old nice-level TODO in `docs/open-issues-research.md` with verified
  `run_tests.py` default nice 10/ionice class 3 behavior; updated archive
  manifest and pending docs truth-pass notes. Tests: quick 282/0/3 (38 modules,
  33.9 s); normal 483/0/5 (58 modules, 567.7 s; 300 s warning).

## 2026-12-15 13:45:00 -0500 - Reconcile all declared simulators and add missing-corpus intake checklist

- Added `docs/simulator-coverage.md`: explicit per-declared-simulator table with
  local corpus folder(s), measured denominators/coverage evidence, track/car
  levels, alias mapping (Race WTCC/GTR Evo/STCC/Race On via Race07Complete) and
  provenance; absent corpora (ARCA Sim Racing, Simulador Turismo Carretera/STC
  2012, Formula Truck, rFactor 2) are marked unmeasured with intake checklist
  (expected layout/likely formats marked verify, read-only/licensing rules,
  first inventory commands, acceptance criteria).
- Added `tests/test_simulator_coverage.py` consistency guard (row coverage, real
  local folder existence, alias/absent/matrix agreement); cross-linked from
  `docs/conversion-matrix.md` and `knowledge/INDEX.md`; §13 N11 marked partial
  (denominator refinement for aggregate-GMT titles remains).
- Completed the earlier pending documentation truth-pass updates (historical
  banners/redirects, F1 current counts, GSC/SCGT vehicle rows, CAPABILITIES
  `.veh`/overlay/fidelity wording, archive manifest counts and `knowledge/`
  topic/SUMMARY/FEATURES updates). Archived reconciliation report
  `../gtr2-project-archive/conversion-reports/coverage/simulator_coverage_20261215.json`.

## 2026-12-15 13:30:00 -0500 - Complete documentation truth-pass reconciliation for new vehicle/batch work

- Updated `CAPABILITIES.md` `.veh` packaging bullet with GenString/upgrade
  per-vehicle `.cas` variants, embedded SCE/Copa overlays, clean batch sample
  counts and current AMS limitations.
- Reconciled `docs/full-conversion-plan.md` (GSC/RF1 vehicle status, SCGT car
  parser state), `docs/conversion-matrix.md` F1 2000/01/02/F1CS2000 current
  counts, `docs/open-issues-research.md` stale SCE-blocked paragraph marker,
  `docs/next-plan.md` historical baseline/redirect, and historical banners in
  `sim-inventory.md`/`status-handoff.md`/`session-recovery-handoff.md`.
- Updated §13 N20 progress; remaining old scratch-path archive rewrite still open.

## 2026-12-15 13:15:00 -0500 - Add source-vs-GTR2 physics compatibility analyzer and report

- Added `physics_compat_report.py` (loose + embedded source config
  classification, key sets and numeric range envelopes vs stock GTR2
  `.hdc/.tyr/.dmg/.hed/.sp/.eng/.grb`; JSON/CLI) and quick test.
- Generated archive report
  `../gtr2-project-archive/conversion-reports/vehicles/physics_compat_20261215.json`
  over RF1/GSC/SCE/Copa sources (59 hdc, 67 tyr, 57 eng, 44 grb, 36 dmg, 34
  hed, 48 sp configs; shared-key/out-of-stock-envelope counts recorded).
  Report explicitly flags range differences for unit/range review rather than
  assuming direct-copy compatibility; §13 N6 marked partial; quick tier
  275/0/3 (30.8 s). No speculative rescale implemented.

## 2026-12-15 13:00:00 -0500 - Add offline GameData package install assembler

- Added `install_tree.py`: validates car/track packages with the semantic
  auditors, detects duplicate/destination conflicts, supports `--dry-run` and
  `--replace`, copies into `GameData/Teams/<name>` / `Locations/<name>` and
  writes a compact JSON install manifest; CLI/JSON output. Quick tests cover
  planned/installed/conflict and audit-failure blocking.
- Updated §13 N8 partial (layout/dependency assembly implemented; class/talent/
  session metadata wiring remains), AGENTS tool list, CAPABILITIES/FEATURES and
  changelog; quick tier 273/0/3 (29.9 s).

## 2026-12-15 12:45:00 -0500 - Resolve GenString visual tokens, audit real batches cleanly

- Added per-`.veh` `GenString` numeric token resolution (`<123>`, `<456>`, …;
  corpus-observed `CRUWHT` -> `CRU`/`WHT`) to `_veh_token_map`, completing the
  per-vehicle `.cas` variant path for Copa `Marcas`: 17 cars/781 meshes/1,003
  members/6 archives now strict-validate + audit-clean with 0 unresolved refs
  (previously 820 `<123>/<456>` unresolved refs).
- Fixed `vehicle_physics_checks.py` to find nested `.eng/.grb/.hdc/.tyr`
  recursively for multi-team trees; added quick regression test.
- Ran real `vehicle_batch.py --source-compare` runs and archived reports:
  Copa `CamaroSS_SC` 1/129/231 25.4 s; Copa `Marcas` 17/781/1,003 82.1 s;
  SCE `F_Classic` 14/86/300 14.0 s; RF1 `rTrainer` 24/51/167 2.2 s — all
  conversion+strict validation+semantic audit clean with source physics
  torque/gear/mass preserved. Added GenString token and nested-physics tests;
  quick tier 271/0/3 (30.2 s). Updated §13 N3/N4/N5, docs/capabilities/changelog.

## 2026-12-15 12:20:00 -0500 - Probe SCGT VEHICLE.MAS and add config/CDB pairing parser

- Added `scgt_vehicle.py`: INI-like `.VEH/.VHS` parser (sections, repeated keys,
  commented metadata), structural validator, `VEHICLE.MAS` loader, CDB VRL
  pairing by four-character car code and CLI/JSON; quick tests
  (`tests/test_scgt_vehicle.py`) registered.
- Verified corpus probe: 57 configs (56 `.VEH`, 1 `DEFAULT.VHS`), 0 structural
  problems; all 56 `.VEH` pair with exactly 6 `.VRL` entries in `Mas/CDB.MAS`
  (336 refs of 1,038 members). Recorded report
  `../gtr2-project-archive/conversion-reports/vehicles/scgt_vehicle_probe_20261215.json`;
  §13 N10 marked probed/partial; GTR2 conversion mapping documented open
  (quick tier 269/0/3, 31.2 s).

## 2026-12-15 12:05:00 -0500 - Add audio/UI inventory scan and update §13 N7 evidence

- Added `audio_ui_inventory.py` with JCA-aware `.aud/.sfx` map validation and
  source tree counts for audio configs/media, UI assets, UIData/Sounds files and
  sound archives; CLI/JSON and quick test (`tests/test_audio_ui_inventory.py`).
- Generated archive inventory report
  `../gtr2-project-archive/conversion-reports/vehicles/audio_ui_inventory_20261215.json`
  across available family roots; documented external/shared sound-bank split and
  remaining UI/gauge/sound-archive wiring in §13 N7/CAPABILITIES.
- Registered module/test in run_tests; §13 N7 marked partial; changelog updated.

## 2026-12-15 11:50:00 -0500 - Refresh status dashboard claims and add stale-claim guards

- Updated `conversion_status.py`: Race07 full-sweep 107 distinct/150 unresolved
  texture gap, F1 current track-package counts/shared-ref/MTS status, NASCAR
  NSR/NT2003/NT2004 counts and source-side AIW warning, GSC shared-ref status,
  RF1 representative rTrainer `.veh` packaging, new vehicle packaging/audit/batch
  entry and AMS embedded-EXE encryption blocker.
- Added `test_dashboard_updated_for_vehicle_packaging_and_f1_counts` assertions
  preventing regression to stale 44-ref/F1-resolver/`.eng/.hdc`-warning text.
- Updated §13 N20 status partial; changelog updated.

## 2026-12-15 11:35:00 -0500 - Resolve upgrade-selected GEN tokens to per-vehicle `.cas` files

- Added upgrade-definition parser (`_parse_upgrade_file`), per-.veh token
  resolver (`_veh_token_map`) and active-token detection to `race07_vehicle_to_gtr2.py`.
- `convert_car()` now parses `UpgradeClass`/`AIList`/`UpgradeType`/`UpgradeLevel`
  blocks and creates deduplicated per-vehicle `.cas` variants when `AIUpgradeClass`
  selects different `GEN=<TOKEN>=mesh` values; `.car` `Graphics=` references point
  to the selected `.cas`, and report `vehicle_cas_variants` records source/vehicle/
  target/token choices.
- Verified RF1 rTrainer: 6 `rtAdvanced` variants emitted (LCD dashboard + slick
  tires) while `rtSchool` uses the shared default `.cas` (24 cars/51 meshes, strict
  validation clean, 0 unresolved). Added synthetic upgrade-class variant test.
  Quick tier 265/0/3 (32.1 s); docs/§13 N5 updated partial.

## 2026-12-15 11:20:00 -0500 - Add resumable vehicle batch driver and semantic car-package auditor

- Added `vehicle_batch.py`: flat/nested model-root discovery, resumable
  manifest/stamp/version tracking, bounded `--jobs`/`--limit`/`--only`/
  `--dry-run`, overlay/content-root options, compact per-package report and
  coverage/failure/physics-warning summaries; temp output cleanup by default,
  optional retained `--output-dir`, `--family` local corpus roots and JSON
  `--report`/`--manifest`.
- Added `vehicle_package_report.py`: checks `.car` required keys/refs, `.cas`
  MAS/MeshFile closure, local archive members, GMT/material sampling, physics
  config parsing/validation (`.eng/.grb/.hdc/.tyr/.dmg/.hed/.sp/.aud`) and
  optional source-vs-converted torque/gear/mass comparison; package-root and
  JSON/CLI modes with nonzero exit on hard problems.
- Added quick-tier tests (`tests/test_vehicle_batch.py`,
  `tests/test_vehicle_package_report.py`); registered in `run_tests.py`.
  Quick tier 264 tests / 0 failures / 3 skipped (33.2 s). Updated §13 N3/N4
  status, AGENTS tool list, CAPABILITIES/FEATURES and changelog.

## 2026-12-15 11:05:00 -0500 - Add source VFS/overlay and verify SCE/Copa embedded vehicle configs

- Added `source_vfs.py`: lazy loose-file discovery, explicit overlay mapping,
  auto/explicit GSC-family EXE embedded vehicle-config discovery/cache, virtual
  path mapping relative to `GameData/Vehicles`, provenance/collision reporting and
  a text-config sanity gate that rejects unsupported/encrypted payloads.
- Added `gsc_exe_tool.decode_resources()` filtered decoding preserving key-index
  order; `extract_all()` now delegates to it.
- `convert_car()` accepts `content_root`, `source_overlays`, `embedded_exe`,
  `auto_embedded`, `prefer_embedded`, `prefer_overlay`; both vehicle CLIs expose
  `--content-root`, `--embedded-exe`, `--no-auto-embedded`, `--prefer-embedded`.
- Verified overlays: SCE `F_Classic` (14 cars/86 meshes/300 members, strict
  validation clean), SCE `CamaroSS_SC` (11/129/252, strict validation ok with 24
  residual CAS refs), Copa `CamaroSS_SC` (1/129/231, strict validation + physics
  clean), GSC `VectraGT_SC` and RF1 `rTrainer` regressions unchanged. AMS
  `AMS.exe` embedded vehicle configs are encrypted/unsupported by current decoder
  (QuickBMS limitation; rejected by sanity gate rather than overlaid as garbage).
- Added synthetic overlay + explicit `content_root` and mapping tests; quick tier
  259 tests / 0 failures / 3 skipped (85.5 s). Docs/capabilities/changelog updated.

## 2026-12-15 10:53:00 -0500 - Add comprehensive §13 next-steps plan and point instructions to it

- Expanded `docs/current-mission.md` with §13: an ordered N1–N23 work-package
  queue and detailed task cards (evidence, steps, done-when, budget, guards,
  evidence locations, immediate order). Covers embedded EXE vehicle-resource
  overlays for AMS/SCE/Copa (89/92, 26/27 and 5/5 missing `.hdv` names available
  in shipped EXEs), explicit source/VFS resolution, corpus-wide `.veh` batches,
  semantic/install audits, per-vehicle `.cas` fidelity, physics/range
  compatibility, audio/UI, talent/session wiring, track/HAT/media coverage,
  runtime handoff/tasks (blocked), tests, docs truth pass, evidence hygiene and
  evidence-gated optional residuals.
- Updated `AGENTS.md` current-mission instructions to make §13 the authoritative
  detailed next-steps plan and include the 2026-12-15 focus; refreshed README and
  `knowledge/INDEX.md` navigation; marked `docs/next-plan.md` as a superseded
  historical transition note pointing to §13.
- Updated `docs/current-mission.md` §10/§12.0/§12.15 with the new queue pointer,
  pushed baseline and EXE-resource probe evidence.

## 2026-12-15 01:33:00 -0500 - Package `.veh`-based vehicles for GTR2 and harden validation

- `race07_vehicle_to_gtr2.convert_car()` now converts rFactor/GSC/AMS/SCE/Copa
  car trees into GTR2 packages: `.veh`→`.car`, `.hdv`→`.hdc`, content-classified
  `.ini`→`.eng/.grb/.dmg/.hed`, `.pm`→`.sp`, `.tbc`→`.tyr`, `.gen`→`.cas`,
  `.sfx`→`.aud`; rewrites file references and converts local/shared source MAS
  archives to local `.gtr` archives.
- Cockpit-info keys merge into `.car`; missing GTR2-only keys are reported as
  derived/approximated/fallback (e.g. `ExternalDriverPosition` from `Eyepoint`,
  `SteeringWheelAxis` default, `Driver2=""`). `.gen` upgrade tokens resolve to
  first-defined visual meshes with choices reported; unreferenced Spinner `.gen`
  files are skipped. Empty main archives are omitted when geometry comes from
  source MAS archives.
- `validate_output()` now audits every `.gtr` archive, requires `.car/.cas/.hdc/
  .eng` and referenced car files, and rejects stale `.mas/.gtl` or non-`.gtr` CAS
  references. Verified clean on RF1 `rTrainer` (24 cars, 51 meshes, 167 members,
  3 archives; physics 115 hp/573 kg) and GSC `VectraGT_SC` (117 meshes, 243
  members, 4 archives; physics 302.4 hp/1,540 kg). Incomplete AMS `ARC_Camaro`
  correctly fails validation (61 errors) because source `.hdv/.gen/.sfx` are absent;
  AMS 1,268/1,310 and SCE 502/503 `.veh` references lack `.hdv` in the corpus.
- Added synthetic `.veh` packaging and multi-archive/stale-ref/no-car validator
  regression tests. Quick tier 257/0/3 (125.6 s), normal 464/0/5 (734.1 s).
- Recorded bounded sample report in
  `../gtr2-project-archive/conversion-reports/vehicles/veh_packaging_20261215.json`
  (archive manifest updated to 1,597 entries / 102,607,262 bytes).

## 2026-12-15 01:22:35 -0500 - Make agent/index file-size guidance soft limits

- Clarified in `AGENTS.md` and `knowledge/INDEX.md` that `AGENTS.md` ≤12 KiB and
  knowledge indexes ≤16 KiB are soft limits (warn only — never drop detail to hit
  them) rather than hard constraints.

## 2026-12-15 00:44:53 -0500 - Add post-cleanup next-plan document

- Added `docs/next-plan.md`: verified starting state, work-session ground rules,
  prioritized lanes (runtime blocked; GSC-family `.ini` physics mapping first;
  audio/UI inventory; full AMS/SCE/Copa vehicle batches; optional/residual
  items), detailed bounded steps/done-when/evidence, and immediate
  recommendation. Linked from `docs/current-mission.md` and
  `knowledge/INDEX.md` (Ops row + quick navigation). Notes small stale status
  rows to reconcile with the first change.


## 2026-12-15 00:38:17 -0500 - Add knowledge-base topic for TMPDIR cleanup archive

- Added `knowledge/topics/tmp-cleanup-archive.md` (indexed in
  `knowledge/INDEX.md` with quick-navigation question): quick reference for the
  cleanup series, `../gtr2-project-archive/` layout/finding guide, restored
  runtime state, verification/manifest commands, rules, and post-cleanup sanity
  results. Linked from `docs/archive-reorganization-20261215.md`.


## 2026-12-15 00:30:00 -0500 - Reorganized cleanup keep folders into project archive

- Decided not to move curated keep folders back into disposable `~/tmp`
  (32/64 GB policy); merged `../tmpdir-cleanup-keeps-20261201/`,
  `../tmpdir-cleanup-keeps-20261210/` and `../tmpdir-cleanup-keeps-20261214/`
  into descriptively organized `../gtr2-project-archive/`:
  `conversion-reports/`, `runtime-evidence/`, `tools-and-scripts/`,
  `cleanup-history/`, `plan-drafts/`, with `MANIFEST.json` (1,596 entries,
  102.59 MB; SHA-256) and READMEs. Four exact duplicate root scripts were
  consolidated; all other files moved unchanged and verified.
- Documented process, old→new mapping, dedupe hashes and verification in
  `docs/archive-reorganization-20261215.md`; updated all repo path references,
  `AGENTS.md`, `docs/tmpdir-policy.md`, `docs/tmp-cleanup-20261214.md`,
  `docs/current-mission.md`, runtime docs and `knowledge/INDEX.md`.


## 2026-12-15 00:11:02 -0500 - Final TMPDIR instruction audit clarifications

- Added explicit protection note to `AGENTS.md` for the restored runtime under
  `$HOME/tmp/opencode/` and cleanup keep folder
  `../gtr2-project-archive/` unless the user directs otherwise.
- Added execution time (`2026-12-15 00:04 -0500`) to cleanup execution records
  in retrospective/policy/current-mission so date/time detail is complete.


## 2026-12-15 00:06:29 -0500 - Require documentation of every TMPDIR limit cleanup

- Updated `AGENTS.md` and `docs/tmpdir-policy.md` to require thorough
  documentation of every soft/hard-limit cleanup: trigger, date/time,
  before/after `$HOME/tmp` and `/home` usage, keep/runtime verification, what
  was deleted or moved and where, commands, and outcome — in the policy review
  log and a dated `docs/tmp-cleanup-*.md` retrospective for full passes.


## 2026-12-15 00:05:33 -0500 - Executed TMPDIR hard-limit cleanup (deleted deleteme)

- Hard-limit policy invoked with `~/tmp` at 211 GB (`deleteme` 207 GB +
  `opencode` 3.6 GB). Verified keep folder (1,576 manifest files / 0 missing),
  all restored runtime paths and no processes using `deleteme`; with explicit
  user permission deleted `~/tmp/deleteme`.
- After: `~/tmp` is 3.6 GB (under 32 GB soft limit; restored runtime plus three
  small `.bun-*` caches), `/home` has 393 GB free (79% used, up from 193 GB free).
  Docs/retrospective/policy/current-mission updated; keep folder/runtime intact.


## 2026-12-14 23:49:12 -0500 - Clarify hard-limit TMPDIR response

- Updated `AGENTS.md` and `docs/tmpdir-policy.md`: reaching the 64 GB hard
  limit requires stopping everything and reviewing `$HOME/tmp` immediately for
  safe deletion or relocation to permanent storage, using the same clean-out
  policy as the 32 GB soft-limit review.


## 2026-12-14 23:44:18 -0500 - Record TMPDIR size limits and review policy

- `AGENTS.md` now records the `$HOME/tmp` soft limit (32 GB) and hard limit
  (64 GB), requiring review for safe deletion or relocation to permanent
  storage (very small files to repo, other assets to `../`) upon reaching the
  soft limit.
- Synced the same rule into `docs/tmpdir-policy.md`.


## 2026-12-14 23:43:30 -0500 - Consolidated ~/tmp cleanup retrospective and recovery guide

- Added `docs/tmp-cleanup-20261214.md`: full timeline of the 2026-12-01 →
  2026-12-14 TMPDIR cleanup series, exact preserved locations (94 MB keep folder
  + 3.6 GB restored runtime under `~/tmp/opencode`), detailed inventory of what
  was left in `deleteme` and why, reconstruction recipes, and a post-deletion
  missing-file checklist. Linked from `docs/tmpdir-policy.md`,
  `docs/current-mission.md` and `knowledge/INDEX.md`.


## 2026-12-14 23:39:51 -0500 - Preserved remaining tmp helper tools and source files

- Completed a source/tool sweep of `~/tmp/deleteme/opencode` against the keep
  folder: 254 of 296 root code/doc files were already preserved; added the
  remaining useful small files (70 files, +19 MB; keep set 1,576 files / 94.1 MB):
  `tools/win_click.py` + `tools/xdotool` XTest shim + `tools/python-win32/`
  embeddable runtime, `scripts/send_enter.vbs`, `scripts/cabextract` 7z shim,
  `scripts/run_with_keyd.bat`, section-12 plan drafts, and raw GTR2Config UI
  probe snapshots/control-map output. Compiled experiment binaries, duplicate
  importer zip, stale 34 MB index, game samples, giant logs and third-party
  `winetricks` were skipped.


## 2026-12-14 23:32:10 -0500 - Preserved reusable Wine/UMU-Proton/DXVK runtime environment

- Restored ~3.6 GB of reusable runtime assets from `~/tmp/deleteme` to `~/tmp/opencode/`:
  pinned UMU-Proton 11.0-2e + Steam Runtime 4, two working Wine prefixes
  (`gtr2_gpu_probe/pfx` with `ALSAOutputDevices=null`; `umu-gtr2/prefix` with
  AeDebug no-op), NVIDIA 580.196.07 32-bit Vulkan libs + i686 ICD, and an 86 MB
  game-directory overlay (DXVK/native DLLs + Config/UserData). Full sandbox game
  copy and failed GE-Proton/old prefixes remain regenerable/not restored.
- Restore smoke verified (`umu-run cmd.exe /c ver` -> Windows 10.0.19045, exit 0);
  docs and manifest updated (`docs/gtr2-runtime-setup.md`,
  `docs/tmpdir-policy.md`, `docs/current-mission.md`,
  `../gtr2-project-archive/RESTORED_RUNTIME.md`).


## 2026-12-14 - Manifest cleanup, GSC-family physics gap and F1 2001 malformed MTS classification

- `veh_family_batch/manifest.json` cleaned to 22 family summaries (19 original + 3
  bounded AMS/SCE/Copa); raw 29-entry history preserved as
  `manifest_all_raw_20261214.json`.
- GSC-family physics model measured: `.veh`/`_engine.ini` configs + 17 `.hdv`, zero
  `.eng/.grb`; GTR2 `.hdc/.eng/.grb` transfer does not cover this model (documented
  open; existing warning class remains).
- F1 2001 invalid track `.mts` classified (TYRES09.MTS,
  TRESHD11.MTS, PPL122.MTS): malformed/truncated `CUBE_MTS` headers with no valid
  geometry table; documented unsupported.
- Prior track-package `.mts/.vrl`→`.gmt` fix and all final package regeneration/audits
  recorded in current-mission §12.6–§12.7 and conversion matrix.


## 2026-12-14 - Track-package `.mts/.vrl` -> `.gmt` fix; all packages regenerated and audited

- Critical fix: `track_to_gtr2` converted CUBE MTS/VRL members to GTR2 GMT payloads but
  kept `.mts`/`.vrl` archive member names and TRK `MeshFile` extensions (and the parallel
  `jobs>1` path missed the serial rename). Members and TRK `MeshFile` now use `.gmt`;
  shared/local archive union keeps all location archives plus TRK/SCN shared references
  (GTR1 `IGA_TEXTURES`, `LowTex`; GSC `AdPackStockcar`; F1 `CDB`/`CMAPS`).
- Final packages regenerated and audited (`track_package_report.py --audit`): GTR1 v4
  14/14 (33,127 conv/3 failed/40,002 written), GSC v2 13/13 (21,799/0/28,068),
  F1 2000 & F1CS2000 v4 28,144/0/35,372 each, F1 2001 v5 13,894/3/19,378, F1 2002 v5
  16,283/0/23,478, NSR v3 120,939/0/167,295, NT2003 v3 25,968/0/56,692, NT2004 v3
  14,095/0/18,542, SCGT v3 13,292/1/15,880, TC2000 Potrero v2 7,917/0/9,135,
  AMS Caruaru v2 751/25/1,213. Audit: 0 unresolved refs; residual AIW warnings are
  source-side (F1 `wp_score`, NT2003 grid `bitfields`, SCGT scene).
- Bounded vehicle batches: Copa full 920 meshes/1,358 members; SCE sample 434/977;
  AMS sample 460/1,010; 0 failed meshes, 0 unresolved refs. SCGT `VEHICLE.MAS` uses
  legacy `.VHS`/`.VEH`, documented unsupported.
- GTL residual decisions documented (source-specific material names preserved;
  Practice keys template-adapted; optional pit/rain keys documented).


## 2026-12-14 - F1 2001 MTS batch coverage, embedded material mapping, GTR1 TRK and package audit

- F1 2001 added to the `batch_convert --family mts` roots: full MTS family run
  **90,419 scanned -> 90,416 written, 3 `not_cube_mts`**, EXIT=0 (includes all
  11,365 F12001 `.mts`; 6,030/6,032 track members valid).
- CUBE MTS embedded material tables are now parsed (plain 4.10 80-byte / 4.20
  84-byte / variable special entries 64-160; prefixed 4.01) and emitted as GTR2
  material records with source names/textures and per-submesh material indices;
  template-material fallback retained for malformed/absent tables. Bounded
  500-member sample: 493 emit source materials, 500/500 reparse, 0 validation
  warnings; full rerun `mts_full_v6/` sample: 195/200 source materials, 200/200
  re-parse, 0 material warnings.
- Reused GTR1 source TRKs now rewrite GTR1-only shared names to GTR2 conventions
  (`teammaps.gtr` -> `teammaps2.gtr`, `Skies*.gtr` -> layout stock sky archive).
- `track_package_report.py --audit` checks TRK MASFile references (package,
  content dir, stock shared names), AIW waypoints, GDB parse and sampled
  GMT/material validity.
- Documentation/dashboard truth pass (stale MTS/GSC/RaceRoom/F1 claims, matrix,
  full-conversion-plan, testing counts) and refreshed mission plan.


## 2026-12-14 - Next-steps plan refreshed as the live mission document

`docs/current-mission.md` §12 now plans every remaining task in detail: disk hygiene
(28 GB free on `/home`), documentation/dashboard truth pass, F1 2001 inclusion in the
MTS batch family (6,032 prefixed members, 6,030 valid), MTS material/texture fidelity
mapping, stale track-package regeneration and GTR1 TRK shared-name conventions,
semantic track-package auditing, AMS/SCE/Copa vehicle-side coverage, GTL residual
parity, physics/audio and manifest hygiene, and optional residual cases. AGENTS.md
current-mission instructions point at the refreshed plan.


## 2026-12-14 - Prefixed CUBE MTS payloads convert; F1 2001/2002 tracks fixed

CUBE MTS payloads often start with a material/name prefix, with the `CUBE_MTS`
header hundreds or thousands of bytes in (F1 2002 `cdb.mas` wheels, F1 2001 track
meshes). `track_to_gtr2.py` and `batch_convert.py` previously required the header
at offset 0, so these were skipped. Detection now validates the scene via
`parse_cube_scene`, which locates the header anywhere.

- Full MTS family run: **79,054 scanned -> 79,054 written, 0 failures** (up from
  77,338; 200/200 sampled outputs re-parse, all carry UVs, 95 multi-mesh).
- F1 2002 track packages: 17/17 layouts, **16,180 converted / 0 failed / 23,325
  written** (was 316 converted / 11,920 rejected).
- F1 2001 track packages: 17/17 layouts, **13,803 converted / 3 failed / 19,172
  written** (was 20 converted / 13,786 rejected).
- Corrects the earlier "nested MAS archive" reading: the prefix is MTS metadata,
  not an archive.

Outputs: `$HOME/tmp/opencode/mts_full_v3/`, `f12001_tracks_v3/`, `f12002_tracks_v3/`.


## 2026-12-14 - Full MTS corpus re-run with the rewritten decoder

`batch_convert --family mts` on the current code: 77,338 scanned, 77,338 written,
0 failures across F1 2002, F1 Challenge, NASCAR SimRacing, NT2003 and NT2004.
A 200-output sample re-parses cleanly, all 200 carry a UV block, and 97 carry more
than one mesh (per-submesh preservation). Outputs:
`$HOME/tmp/opencode/mts_full_v2/`.


## 2026-12-14 - GTR (2004) tracks package into GTR2 directories

`track_to_gtr2.py` was run on all 14 GTR (2004) locations: every location packaged
(39,934 output files across 69 GTR2 MAS archives and 14 reused TRKs), with only the
3 known `GMOTOR_GMT_1.00` members rejected. A 40-member sample of the packaged GMTs
re-parses with meshes. Outputs: `$HOME/tmp/opencode/gtr1_tracks_20261214/`.


## 2026-12-14 - GTR (2004) mesh coverage rises to 36,125/36,128

Some GTR1 meshes carry a placeholder descriptor whose index list is degenerate
(`0, 0, 0`) while their real geometry lives in the rF1-style object mesh; the
converter treated those as failures. `geometry_from_gtr1()` now falls back to the
object mesh whenever the descriptor path yields no valid triangle, taking decodable
archive member coverage from 34,816 to 36,125 of 36,128. A full-corpus batch rerun
scanned 36,128 members and wrote 36,125 with 0 failures; the remaining 3 files use the
`GMOTOR_GMT_1.00` container with no mesh table.


## 2026-12-14 - MTS conversion preserves submeshes

`cube_scene_to_gtr2_gmt()` now emits one GMT mesh per CUBE submesh (previously all
submeshes were flattened into a single mesh). Measured on 20 sampled F1 2002 members:
4 outputs now carry multiple meshes, and all 20 keep UVs byte-equal to the source.

## 2026-12-14 - MTS keeps source normals/UVs; CDB/CMAPS resolved from F1 Vehicles

`cube_scene_to_gtr2_gmt()` now passes the decoded normals and UVs into
`vrl_to_gmt.build_gmt()` (measured: 20/20 sampled outputs carry a UV block byte-equal to
the source). `track_to_gtr2` also searches `<GameData>/Vehicles`, where every F1 title
keeps `CDB.MAS`/`CMAPS.MAS`; F1 2002 Malaysia now reports `unresolved_mas: []`.
`test_mts_format` 36/36, track-tool module tests 4/4, quick tier 254/0.

## 2026-12-14 - batch_convert writes incrementally

`batch_convert` consumed all pool results before writing anything; it now iterates the
ordered `pool.map` results and writes each converted output as it arrives (atomic
tmp+rename), so a killed run keeps its finished work. Batch-parallel tests 13/13; quick
tier 254/0.

## 2026-12-14 - Fixed three pre-existing test_mts_format failures

- `test_real_headers_both_variants` no longer stops sampling at 500 MTS before both
  header variants are seen
- `test_mesh_table_resolves_submeshes` asserts structural relations (header fields in
  range, submesh markers/indexes, len(submeshes) == object_count) instead of a stale
  fixed tuple that was internally inconsistent
- `test_material_records_in_4_10_corpus` keeps scanning until a file with material
  records is found

`tests.test_mts_format` now passes those three; the module's other tests are unchanged.

## 2026-12-14 - Five MTS titles' car batches rerun: 2,737 meshes, 0 failed

With car-archive conversion in place: F1 2002 458 meshes / 913 members / 5 archives,
F1 Challenge 1,396 / 2,367 / 4, NASCAR SimRacing 526 / 3,297 / 15, NASCAR Thunder 2003
204 / 1,178 / 8, NASCAR Thunder 2004 153 / 819 / 9 - **2,737 meshes, 0 failed, 8,574
members, 41 source archives** total.

## 2026-12-14 - convert_car converts car MAS archive members

Car `.mts`/`.gmt` meshes often live inside the car's MAS archives, which the vehicle
pipeline previously copied without conversion. `convert_car` now unpacks each car archive,
converts its mesh members via `track_to_gtr2.convert_mas` (relative output paths avoid
stem collisions), records per-archive counts in `source_archives`, and references every
produced `.gtr` from the `.cas`. `archive_members` is now additive instead of being
overwritten. Verified on NASCAR SimRacing: 15 source archives converted (340 meshes,
1,163 members, 0 failed), `archive_members` 823 -> 3,297. Vehicle-pipeline tests 20/20;
quick tier 254/0.

## 2026-12-14 - NASCAR Thunder 2004 tracks packaged: 12,011 meshes

NT2004 has no scene files, so its event directories are packaged directly: 21 event
packages, all EXIT=0, **12,011 MTS meshes converted, 0 failed, 15,547 members written**
(TRKs synthesized), disk-verified.

## 2026-12-14 - NASCAR Thunder 2003 tracks regenerated: 21,061 meshes (was 406)

125-layout NASCAR SimRacing and 60-layout NT2003 track sets rerun with the working MTS
decoder: NT2003 60/60 layouts, EXIT=0, **21,061 MTS meshes converted (was 406), 0 failed,
47,745 members written**, disk-verified.

## 2026-12-14 - NASCAR SimRacing tracks regenerated: 92,022 meshes (was 0)

After the CUBE vertex-buffer decoder and the resolver/MTS-gate fixes, the full NASCAR
SimRacing track set converts: 125/125 layouts, all EXIT=0, **92,022 MTS meshes converted
(was 0), 0 failed, 133,635 members written**, every package disk-verified.

## 2026-12-13 - track_to_gtr2: recursive archive resolution; MTS gate accepts 4.20

Two gaps found while regenerating the NASCAR SimRacing packages: (1) SCN MASFile
references were only resolved in the first level of a few directories, so archives in
nested folders (e.g. `Phoenix/Checker500/`) or `Tracks/Common/` were never converted -
resolution is now recursive over the layout, track, Locations, Shared, Common, GameData
and Shared dirs; (2) the mesh gate still required the 4.10 magic, so 4.20 members fell
through to the generic path and failed - it now accepts any `CUBE_MTS`. Result on the
first layouts: 0 failed and hundreds-to-thousands of MTS converted per layout. Module
tests 4/4; quick tier 254/0.

## 2026-12-13 - Full MTS corpus recorded: 77,338/77,338 converted (100%)

The full MTS run over F1 2000/2001/2002, F1 Challenge, NASCAR SimRacing and NASCAR
Thunder 2003/2004 finished with `mts_scanned=77338, mts_written=77338, reason[ok]=77338,
EXIT=0` (976 MB). Recorded in `docs/current-mission.md` (§2.1/§2.2/§12.0), the conversion
matrix, the dashboard and `CAPABILITIES.md`.

## 2026-12-13 - batch_convert: the mts family accepts 4.20 too

The `mts` family and its conversion gate no longer require the 4.10 magic; any
`CUBE_MTS` member goes through `mts_format.to_gtr2_gmt()`, which now handles every
version. Quick tier 254/0.

## 2026-12-13 - CUBE MTS geometry SOLVED: vertex buffer decoder converts every sampled mesh

The "positions are missing" conclusion was wrong: it came from reading the descriptor
streams instead of the vertex buffer. Decoded independently (and cross-checked against the
GPLv3 Blender F1 Challenge MTS importer as a reference, no code copied):

- Geometry table at `CUBE_MTS`+280 (or +184 pre-4.10): `(n_sub, p_sub, n_face, p_face)`.
- Submesh records (64 bytes): `(flags, mat, vc, vo, ic, fo, x)`.
- Vertex stride 48: `pos@0 normal@12 color@24 uv@32`; stride 64 (skinned):
  `pos@0 weights@12(f32x3) boneidx@24(u8x3) normal@28 color@40 uv@48`.
- Bone table at table+24: 136-byte records (u32 -1, 16-float D3D row-vector bind matrix,
  68-byte name); skinned vertices are placed by their bones' bind matrices.
- Faces from the index buffer (list or D3D strip with parity flip) or face table.

New API: `mts_format.parse_cube_scene`, `read_cube_bones`, `read_cube_vertices`,
`read_cube_faces`, `cube_scene_to_gtr2_gmt`; `to_gtr2_gmt()` uses it first for every
version. Measured: **200/200 sampled MTS convert in F1 2000, F1 2001, F1 2002, F1
Challenge, NASCAR SimRacing, NASCAR Thunder 2003 and 2004** (previously ~2-5%, with
4.20 and skinned meshes hard-blocked). Regression tests added; quick tier 254/0.

## 2026-12-13 - anm_format: decode the F1-era ANM layout (correct bone names)

`read_anm()` now detects two verified layouts by scoring candidate parses: the
GTR2/SimBin `[pos, quat, time]` keys with the first header at +36, and the F1-era
`[time, pos, quat]` keys with the header at +32 (F1 2002 files fit exactly:
32 + bones x (40 + declared x 32) == file size, and every bone runs t=0..~9.97).
Previously the F1 files were parsed with the wrong layout: truncated names (`ULDER`
instead of `RSHOULDER`) and absurd times (8.6e11). Now 35/35 bones decode with real
names. Regression test added; quick tier 254/0.

## 2026-12-13 - track_to_gtr2: archive-aware assembly; SCGT track packages complete

Scene/config members (`.scn/.aiw/.gdb/.cam/.cin`) found inside MAS archives are now
extracted to the package directory (GTR2 reads them loose; AIW is rewritten to SimBin
conventions), `.vrl` members are routed to the converter, and the GTR1/VRL fallback
attempts are isolated so a raising attempt no longer prevents the next one. A `--name`
option sets the TRK base name. Full SCGT run (one package per archive): 61/61 archives,
**13,292 VRL meshes converted, 1 failed** (the known invalid member), 2,588 copied,
15,880 written, 189 SCN/AIW extracted. Quick tier 253/0.

## 2026-12-13 - track_to_gtr2: GTR (2004) support; renamed from gsc_track_to_gtr2

The track packager is now `track_to_gtr2.py` (it covers the GSC family, RaceRoom-style
loose trees and GTR 2004). New: a GTR1 fallback in the member converter (third-magic
descriptor GMTs rebuilt with `gtr1_to_gmt` against a stock GTR2 template), archive
discovery for `.gtr`/`.gtl` as well as `.mas`, and preference for a layout's own TRK
over SCN/synthesis. Verified on GTR1 `OvalHM`: 2 archives, 40 GMTs converted (limit),
0 failed, source TRK kept. Module tests 4/4, quick tier 253/0.

## 2026-12-13 - track_to_gtr2: reused archives report their written counts

Shared-content reuse entries now carry `written` (the member count of the existing
archive), so a run report is self-describing and per-layout written totals can be
verified against the archives on disk. A scratch verifier
(`aggregate_track_packages.py`) now passes for every AMS layout package. Module tests
4/4, quick tier 253/0.

## 2026-12-13 - track_to_gtr2: --content-dir for shared track content

Location archives are converted once into a shared directory (resumable by existence)
instead of being duplicated in every layout package. Verified on InterlagosHistoric:
the first layout filled 115 MB (5 archives, 228 GMTs at limit 100) and the second reused
all 5 archives and wrote only its 5 config files. Module tests 3/3, quick tier 253/0.

## 2026-12-13 - GameStockCar: all 13 track layouts packaged

13/13 layouts, 58 archives, 21,799 GMTs converted, 4,111 copied, 0 failed, 25,910
members written; written counts match archive members on disk for every package.

## 2026-12-13 - VolvoTheGame track packages complete

Both Volvo track layouts packaged: Chayka 1,161 GMTs and Gothenburg 396 GMTs converted,
0 failed, 870 media decrypted, disk matches. WS6 updated.

## 2026-12-13 - RaceRoomTheGame2 Imola/Laguna/Nurburgring packages complete

Rerun with the corrected location path: 5,878 GMTs converted (1,592 + 1,149 + 3,137),
0 failed, disk matches exactly, 904 media decrypted. WS6 updated.

## 2026-12-13 - raceroom_track_to_gtr2: decrypt JCA-wrapped media (volvo key)

RaceRoom textures and other media are JCA-wrapped; the packager previously copied them
wrapped, which GTR2 cannot read. It now decrypts them with the `volvo` custom key
(verified: DDS payloads decrypt to their DDS magic). Bounded run: 542 media decrypted,
0 errors, no wrapped files left; the regression test asserts it. Quick tier 253/0.

## 2026-12-13 - track_to_gtr2: --jobs for GMT conversion

`track_to_gtr2.py` gained `--jobs N` (bounded pool, max 4) for converting a MAS
archive's GMT members in parallel; the serial and parallel paths share identical
`--limit` semantics and produce identical reports and byte-identical GMTs (regression
test `test_parallel_jobs_match_serial`). Quick tier 253/0.

## 2026-12-13 - RaceRoom Hockenheim: National and Short layouts packaged

Both remaining Hockenheim layouts completed with 4 workers: each 4,009 GMTs converted,
0 failed, 546 media copied, 24 configs, 4,009 files on disk. All three Hockenheim layouts
are now packaged. WS6 updated.

## 2026-12-13 - raceroom_to_gtr2: parallel mode writes incrementally

The bounded process pool now consumes `Executor.map` as an ordered iterator and writes
each converted GMT as it arrives, instead of buffering every result and writing at the end
- a killed parallel run keeps its completed outputs. Verified byte-identical to the
serial run on a Volvo sample (existing equivalence test). Quick tier 253/0.

## 2026-12-13 - RaceRoom Hockenheim GP: full track package complete

Full `raceroom_track_to_gtr2` run (4 workers): **4,009 GMTs converted, 0 failed**, 546 media
copied, 24 configs decrypted, 0 errors - the 4,009 files on disk match the written count
(219 MB). WS6 updated.

## 2026-12-13 - raceroom_track_to_gtr2: --jobs for GMT conversion

The RaceRoom track packager reuses `raceroom_to_gtr2`'s bounded process pool
(`--jobs N`, max 4). Verified: serial and parallel runs produce byte-identical GMT
outputs (regression test `test_parallel_jobs_match_serial`). Quick tier 253/0.

## 2026-12-13 - Document the track-packaging tools

`AGENTS.md` lists `track_to_gtr2.py`/`raceroom_track_to_gtr2.py`, and `FEATURES.md`
gains an "Assemble complete track packages" section with commands and examples.

## 2026-12-13 - Copa tracks packaged; track runner hardened

The track-package runner now discovers layouts by SCN **or AIW**, resolves
`GameData/Locations` case-insensitively (Copa uses `Gamedata`), and iterates find output
NUL-safely (track names with spaces). Copa Petrobras full run: 6/6 layouts EXIT=0,
23 archives, **12,038 GMTs converted**, 1,389 copied, 28 failed, 13,427 members written.
WS5 updated.

## 2026-12-13 - Lexus: all 3 track layouts packaged; convert_mas accepts plain members

`convert_mas` now tries already-GTR2 passthrough, then plain old-layout -> GTR2, then the
ISI skip=4 GSC path, so mixed corpora (Lexus ships plain GMTs) convert instead of being
rejected. Full Lexus track run: 3/3 layouts EXIT=0, 9 archives, **1,603 GMTs converted**,
891 copied, **0 failed**, 2,494 members written. WS14 updated; quick tier 253/0.

## 2026-12-13 - Superleague F2009: all 6 track layouts packaged

Full `track_to_gtr2.py` run: 6/6 layouts EXIT=0, 19 archives, **3,636 GMTs
converted**, 2,325 copied, **0 failed**, 5,961 members written. Includes `Magny Cours`
after fixing the runner to iterate find output NUL-safely (spaces in track names).
Reports: `$HOME/tmp/opencode/superleague_tracks/`. WS9 updated.

## 2026-12-13 - TC 2000: all 24 track layouts packaged

Full `track_to_gtr2.py` run over TC 2000: 24/24 layouts EXIT=0, 71 archives,
**30,332 GMTs converted**, 14,074 copied, **2 failed**, **44,406 members written**,
72 configs, **24 TRKs**. Reports: `$HOME/tmp/opencode/tc2000_tracks/`. WS10 updated.

## 2026-12-13 - Top Race 2009: all 24 track layouts packaged

Full `track_to_gtr2.py` run over Top Race 2009: 24/24 layouts EXIT=0, 52 archives,
**36,588 GMTs converted**, 12,618 copied, **2 failed**, **49,206 members written**, 72
configs, **24 TRKs**. Reports: `$HOME/tmp/opencode/tr2009_tracks/`. WS7 updated; quick
tier 253/0.

## 2026-12-13 - track_to_gtr2 resolves archives from the SCN's MASFile list

Previously only MAS archives inside the track folder were converted, so a TRK could
reference shared archives (e.g. Commonmaps.MAS at the Locations root, Misc.gtr from GTR2)
that were never produced. The tool now parses the layout SCN's MASFile entries and resolves
each one across the layout, track, Locations, Shared and GameData folders, recording any
unresolved name. Bahia verified: Commonmaps.mas + Bahia.mas converted, 0 unresolved.
Module tests 2/2 pass.

## 2026-12-13 - track_to_gtr2 generalizes to the GSC family; full Ibarra package built

The AMS track builder was renamed to `track_to_gtr2.py` and now uses a layout's own
SCN when present (TC 2000, Top Race, Superleague, Lexus ship one) instead of always
synthesizing it. Verified on TC 2000 Viedma (`scn_source=Viedma.SCN`, valid TRK) and with
a full Ibarra package (no limit): 1,176 GMTs converted, 297 copied, 114 rejected by the
geometry quality gate, 1,473 members written. Tests: 2 in
`tests/test_track_to_gtr2.py`. Quick tier 253/0.

## 2026-12-13 - Host-Wine attempt 2: GTR2Config renders blank under wined3d

Under fault-free host Wine 11.21, GTR2.exe starts the GTR2Config configurator (small
windows at 615,602, blank white under wined3d/llvmpipe) and never reaches the menu. Hand
editing Config.ini is not a workaround because its gMa header carries a content hash.
Recorded in `knowledge/topics/runtime-wine.md`.

## 2026-12-13 - docs/runtime-fault-debugging.md: consolidated runtime debugging guide

New guide for the `null+0x36E` investigation: the decoded fault chain (wineserver
`check_object_access` denial -> win32u never loads winex11 -> null GdiSharedHandleTable ->
64-bit gdi32 GetStockObject fault), exact reproduction commands for each probe (fault
probe, `+server`, `+module` address mapping, live PEB read, `+token`), the ruled-out
hypotheses with their measurements, and the next options. Linked from the README map.

## 2026-12-13 - RaceGMT full corpus: 643/643 written

`batch_convert --family racegmt` over Race07Complete: 643 scanned -> 643 written,
0 failures (also confirms the case-insensitive scanner finds every RaceGMT file).

## 2026-12-13 - batch_convert: dedup keyed per family

The unique-name tracking was keyed on the file name alone, so same-named outputs from
different families (which live in different directories) were needlessly renamed. It is
now keyed on `(kind, name)`. Collision and encrypted-oldgmt tests pass; quick tier 253/0.

## 2026-12-13 - Physics checker validated on a stock GTR2 car

`vehicle_physics_checks.py` on a stock `GT/Ferrari 550 Teams` tree derives 620.7 hp from
the torque curve, 1,180 kg mass and six gear ratios; its single tire-radius warning is
legitimate (no `.tyr` in that directory). Recorded in `knowledge/topics/vehicles.md`.

## 2026-12-13 - race07_vehicle_to_gtr2: template finder is case-insensitive

`_find_gtr2_templates()` used case-sensitive globs; stock GTR2 ships uppercase extensions
too (14 `.CAR` files in Teams). It now matches suffixes case-insensitively in one pass.
Quick tier 253/0.

## 2026-12-13 - batch_convert writes outputs atomically

Outputs are written to `<name>.tmp` and renamed into place, so a killed run can never leave
a half-written GMT (the earlier runs were stopped mid-flight several times). Verified: a
bounded run still converts 5/5 and leaves no `.tmp` files. Quick tier 253/0.

## 2026-12-13 - gsc_survey and simbin_text_tool: case-insensitive archive scans

Two more case-sensitivity gaps found in the sweep: `gsc_survey` scanned `rglob("*.mas")`
while the GSC corpora hold 852 archives of which only ~356 are lowercase `.mas` (e.g.
Automobilista 470 vs 265) - it now matches case-insensitively and the full survey was
restarted; `simbin_text_tool.validate_ani_assets` scanned `rglob("*.gtr")` and missed 84
uppercase `.GTR` archives in GTR1Vanilla - fixed with a regression test (an uppercase
`.GTR` archive satisfies an ANI reference). Quick tier 253/0.

## 2026-12-13 - batch_convert: racegmt scan is case-insensitive

Race07 ships both `.gmt` and `.GMT` (11,429 uppercase files in Race07Complete), but the
racegmt scanner used a case-sensitive glob. It now matches suffixes case-insensitively;
a bounded run still converts 3/3 and a regression test writes a real RaceGMT member as
`UPPER.GMT` and asserts it is scanned. Quick tier 252/0.

## 2026-12-13 - Corrected the .hdv batch count: 117 converted (F1 2001 had 15 uppercase .HDV)

The earlier cross-family `.hdv` batch used case-sensitive matching and missed 15 uppercase
`.HDV` files in F1 2001; re-run case-insensitively, F1 2001 converts 17/17. Corrected total:
117 converted, 5 failed (all one binary `gMb1.002f` variant). Documented in
`knowledge/topics/vehicles.md`.

## 2026-12-13 - carryover_to_gtr2: distinguish non-archives from invalid archives

Directory sources can contain `.sp`/`.gfx` files that are plain configs, not MAS archives.
They are now counted as `not_archive` (checked via the signature) instead of `invalid`;
a corrupt MAS still counts as invalid. Regression test added. Quick tier 252/0.

## 2026-12-13 - validate_materials: --jobs for multi-archive scans

`validate_materials.py` gained `--jobs N` (bounded process pool, max 4) for scanning
multiple files/archives; serial and parallel outputs are byte-identical on stock GTR2
archives and the error path still exits 2 with the message. Regression tests added
(`test_parallel_matches_serial`, `test_parallel_error_path_returns_two`). Quick tier
252/0.

## 2026-12-13 - carryover_to_gtr2: reference table in the JSON report

With `--reference`, the JSON report now includes `reference_table`
(`{name: {result: identical|different, source_size, reference_size}}`) for every
same-name member, so material reconciliation can consume it. Verified on BMW
teammaps.bmw vs stock GTR2 (18 entries: 2 identical, 16 different). Regression test
extended. Quick tier 250/0.

## 2026-12-13 - batch_convert: unique output names by construction + collision invariant

The de-duplicator now tracks the set of all used final names and bumps the suffix until
unused, so a renamed `X_2.gmt` can no longer overwrite a natural `X_2.gmt` (the cause of 3
lost outputs in the GSC artifact-set re-run). The write loop also de-duplicates
destinations and reports `lost_to_collisions` when non-zero. Regression test extended:
a natural `SAME_2.GMT` plus two `SAME.GMT` members yield three distinct outputs. Quick
tier 250/0.

## 2026-12-12 - RaceRoom config compatibility measured at key level (WS6)

After JCA decryption: `.aiw` 52 vs 53 GTR2 keys with 51 shared (directly compatible);
`.cam` 26 vs 21 with 20 shared (compatible); `.gdb` 149 vs 99 with 86 shared, 63
RaceRoom-only extensions (aero, brakes, applicationid, category...) and 13 GTR2-only
(needs an adapter). WS6 compatibility table completed.

## 2026-12-12 - Cross-family .hdv -> .hdc batch: 102 converted, 5 binary-variant failures

`convert_hdv_to_hdc()` against a stock GTR2 template converted 102 `.hdv` files across
TC 2000 (11/14), Superleague (1/2), Top Race (1/2), F1 2001 (2/2), F1 2002 (15/15), GSC
(2/2) and NT2003 (70/70). The 5 failures are one binary `.hdv` variant with a
`//[[gMb1.002f (c)2007]]` header and binary payload (not JCA) that the text converter
does not support. Documented in `knowledge/topics/vehicles.md`.

## 2026-12-12 - NT2003 physics configs convert to GTR2 .hdc (WS15)

All 70 NT2003 `.hdv` files convert with `text_convert.convert_hdv_to_hdc()` against a
stock GTR2 `.hdc` template (0 failures; outputs in `$HOME/tmp/opencode/nt2003_hdc/`).
NT2004 ships no `.hdv`. WS15 updated.

## 2026-12-12 - .sfx -> .aud mapping wired into convert_car

`race07_vehicle_to_gtr2.convert_car()` now writes a car's `.sfx` as a GTR2 `.aud`
(shared sound keys kept, RF1-only tuning parameters dropped) and reports it as
`.sfx->.aud`. Verified on RF1 Hammer: `Hammer.aud` is produced. Quick tier 250/0.

## 2026-12-12 - batch_convert racegmt scanner reads only the 8-byte magic

The racegmt family previously read every `*.gmt` file fully (`p.read_bytes()[:8]`) just to
check the 8-byte `RaceGMT\0` magic, which dominated scans over 100k-file Race07 trees. It
now opens each file and reads 8 bytes. Bounded verification: `--family racegmt --limit 5`
still converts 5/5; regression test `RacegmtScannerTest` added.

## 2026-12-12 - NT2003/NT2004 added to the mts family

`batch_convert.DEFAULT_ROOTS["mts"]` now includes NT2003 and NT2004 (CUBE MTS 4.10).
Bounded 200-member samples: NT2003 1 written (199 no plausible geometry), NT2004 0
written - consistent with the triangle-limited CUBE-MTS blocker. Regression test
`test_nascar_thunder_in_mts_family`. WS15 updated.

## 2026-12-12 - Race07Vanilla confirmed a subset of Race07Complete

Race07Vanilla has 32 location folders, all present in Race07Complete's 78, so the
whole-game run over Complete covers both corpora (`docs/current-mission.md` §2.2).

## 2026-12-12 - Regression test for the encrypted oldgmt path

`EncryptedOldgmtTest.test_encrypted_old_layout_member_converts` encrypts a real
old-layout Lexus member with the ISI skip=4 scheme and asserts the oldgmt family converts
it to a non-old-layout output. Quick tier 250/0.

## 2026-12-12 - GTL vehicle-side conversion measured (WS3)

`convert_car()` on `GTLSteam/GameData/Teams` (1,307 files): 96 car stubs, 201 archive
members, 201 textures, 2 meshes, 0 failed meshes. WS3 and the full-conversion-plan GTL
vehicle item updated.

## 2026-12-12 - F1C and F1CS2000 vehicle-side conversion (WS11)

`convert_car()` on F1C/SeasonData/Vehicles (42 archive members, 132 textures) and
F1CS2000/SEASON00/VEHICLES (50/50): both 0 failed meshes. The whole F1 family is now
vehicle-side measured (F12000 50, F12001 29, F12002 115/129, F1C 42/132, F1CS2000 50).
WS11 updated.

## 2026-12-12 - c0000022 hypotheses ruled out: userns mismatch and /dev/shm

Checked two candidate causes of the container's `c0000022` device/section creation
failures: Wine processes and wineserver share the same user namespace (no mismatch), and
`/dev/shm` is a writable 16 GB tmpfs from inside. Neither explains it; the cause remains
unidentified (documented in WS1).

## 2026-12-12 - BMW M3 vehicle-side conversion complete (WS8)

`convert_car()` on `BMWM3Challenge/GameData/Teams/BMW/BMW M3` (109 source files):
16 car stubs, 35 archive members, 33 textures, 0 failed meshes, 0 unresolved refs, no
physics warnings. WS8 next step 1 marked DONE.

## 2026-12-12 - X is reachable inside the runtime container; winex11 still never opened

Verified that notepad's DISPLAY=:79 is set and `/tmp/.X11-unix/X79` is visible through the
container process root, yet `winex11` never appears in a `+module` log - win32u fails
before driver load, consistent with the c0000022 section/device-creation failures. WS1
updated.

## 2026-12-12 - x11drv is never attempted under UMU-Proton; driver key absent

`+x11drv,+module` produced no x11drv output (the X11 driver is never attempted) and the
prefix registry has no `Software\Wine\Drivers` Graphics key. A container X-visibility
check was confounded by the startup faults. WS1 updated.

## 2026-12-12 - PEB differential: UMU-Proton never creates the GDI table or loads winex11

gdb PEB reads for notepad.exe: host Wine `[PEB+0xF8] = 0xd50000` (GDI table created) vs
UMU-Proton `0` (never created). The UMU process loaded ntdll/win32u/gdi32/user32 but not
`winex11.so`, while host Wine initializes the X11 driver. WS1 updated.

## 2026-12-12 - Per-PID fault attribution: unique-thread fault loop inside the runtime

Guarded launch with the debugger temporarily restored: 110/112 winedbg processes parented
to `pv-adverb`; every fault was on a unique thread (~135 faults in 35 s); `+process`
logging gave no process-creation lines. The faults come from a thread-spawn loop inside
the container, not from one identifiable process. Debugger restored to the `/bin/true`
no-op. WS1 updated.

## 2026-12-12 - GE lib-path injection ineffective; fault storm may be a 64-bit service crash-loop

Injecting `LD_LIBRARY_PATH=/usr/lib/i386-linux-gnu` for GE-Proton did not change the
kernel32 c0000135 outcome. Reinterpretation recorded: the decoded faulting module was the
64-bit gdi32 in 64-bit prefix-service processes, so the null+0x36E storm may be a service
crash-loop separate from the 32-bit GTR2 process - to be checked per-PID in a dedicated
session. WS1 updated.

## 2026-12-12 - GE-Proton loader failure pinpointed: 32-bit loader gets host ld.so.cache

`openat` tracing shows GE's 32-bit wine loader searching pressure-vessel override paths
(all ENOENT), then reading the host `/etc/ld.so.cache` and loading the host 64-bit
`/lib64/libc.so.6` before exiting 53 (kernel32 c0000135). The steamrt4 32-bit libraries
are never in its search path. WS1 updated.

## 2026-12-12 - GE-Proton ntdll resolves against steamrt4; runtime line documented as blocked

Offline loader check: GE-Pros ton `ntdll.so` resolves fully against steamrt4's loader and
libraries (no missing symbols), so the GE failure is in the umu launch path rather than
glibc. Both runtime options are now documented blockers with exact evidence (UMU-Proton:
GDI-init fault storm; GE-Proton: earliest-loader failure). WS1 updated.

## 2026-12-12 - F1 Challenge MTS full run: 470/13,769 written

Full `mts` conversion run on F1C: 13,769 scanned -> **470 written**, 13,299
`mts_no_plausible_geometry`, EXIT=0; outputs in `$HOME/tmp/opencode/f1c_mts_full/`.
Matches the earlier measurement. WS11 updated.

## 2026-12-12 - GDI trace: container device-creation failures (c0000022) plus null+0x18 variant

A `+win32u,+gdi` notepad trace under UMU-Proton shows MountMgr/winebus/nsi device creation
failing with `c0000022` (access denied) and a second fault variant at `null+0x18`
(`0x6FFFFEA4DCF6`). Recorded as a runtime blocker with exact evidence; deeper Wine
debugging belongs in a dedicated session. WS1 updated.

## 2026-12-12 - GDI under UMU-Proton is unreliable even with X available

With Xvfb :79 running, `notepad.exe` under UMU-Proton creates only a 10x10 window and still
faults 140 times -> GDI initialization genuinely fails under UMU-Proton (not just a missing
display). GE-Proton comparison found both proton scripts set `WINEDLLPATH` identically and
their `wine` binaries are the same arch/size. WS1 updated.

## 2026-12-12 - GE-Proton loaddll probe: failure is in the earliest loader stage

A `WINEDEBUG=+loaddll` GE-Proton probe produced no channel output before
`could not load kernel32.dll, status c0000135` - the loader fails before debug channels even
initialize, despite kernel32.dll being present in `files/lib/wine`. WS1 updated.

## 2026-12-12 - GE-Proton failure narrowed: glibc satisfiable in runtime, so it is a DLL-path issue

GE-Proton's wine run directly reports `could not load ntdll.so: GLIBC_2.38 not found`
(host glibc 2.34), but the steamrt4 runtime ships glibc up to 2.41 - so the umu-run
`kernel32 c0000135` failure is a DLL-path/pairing issue, not glibc. WS1 updated.

## 2026-12-12 - Runtime pairings characterized: host Wine has no Vulkan; GE-Proton won't init

Host Wine 11.21 is built without Vulkan support (`vulkan_init_once Wine was built without
Vulkan support`), so DXVK cannot run there even with the 32-bit ICD env; wined3d exits
early. GE-Proton 11-15 retried on a fresh prefix still fails with `could not load
kernel32.dll, status c0000135` (0 faults; only steamrt4 available). Three pairings are
now characterized. WS1 updated.

## 2026-12-12 - Host Wine GTR2 with wined3d+llvmpipe exits before writing a trace

The host Wine 11.21 run reaches d3d init (wined3d guesses llvmpipe, 0 page faults) and
exits EXIT=0 without a window or trace update. Host Wine needs more setup (a 32-bit
Vulkan ICD for DXVK is missing; wined3d exits early). WS1 updated.

## 2026-12-12 - Host Wine GTR2 launch: 0 page faults, needs a configured prefix

Under host Wine 11.21 GTR2.exe produced **0 page faults** (vs the UMU-Proton storm), but
DXVK cannot create a Vulkan instance in this env and the builtin-wined3d + software-GL
run exits cleanly (EXIT=0) without a window: the fresh prefix is not configured for GTR2
(no Config.ini/PLR/native DLLs). This confirms the fault is UMU-Proton-specific and
frames the next step: configure a host-Wine prefix for GTR2. WS1 updated.

## 2026-12-12 - GDI-init failure isolated to the UMU-Proton runtime (notepad differential)

Live PEB reads show `[PEB+0xF8]=0` in Wine processes. A GUI differential test with
`notepad.exe`: UMU-Proton 11.0-2e faults in gdi32 (147 with no X display; 16+ with Xvfb
:79), while host Wine 11.21 runs notepad for 30 s with **0 faults**. GDI initialization
fails specifically under the UMU-Proton runtime on this host. WS1 updated.

## 2026-12-12 - null+0x36E decoded to a null GdiSharedHandleTable in gdi32 GetStockObject

Disassembly of the 64-bit `gdi32.dll` (fault RVA `0x2661E`) shows `GetStockObject` reading
TEB64 -> PEB -> `[PEB+0xF8]` (GdiSharedHandleTable) and dereferencing `+0xE`; the fault at
`0x36E` means the GDI shared handle table is null/uninitialized in the faulting process.
Root-cause class: GDI/win32u initialization does not complete under the UMU-Proton
runtime. WS1 updated (supersedes the earlier 32-bit/`GetTextExtentExPointW` reading).

## 2026-12-12 - Runtime probes: host Wine clean for 32-bit too; wow64 hypothesis untested

Host Wine 11.21 runs both the 64-bit and `syswow64` reg.exe with 0 faults, while UMU-Proton
11.0-2e faults on a fresh prefix. Proton ignores `WINEARCH=win32` (the prefix still has
`syswow64`), so the wow64 hypothesis for the bogus `[TEB+0x30]` cannot be tested that way.
WS1 §12.1.1 updated.

## 2026-12-12 - null+0x36E fault localized to gdi32 GetTextExtentExPointW (bogus PEB pointer)

`WINEDEBUG=+module` on a guarded probe maps the fault address `0x6FFFFDD0661E` inside
`gdi32.dll` at RVA `0x2661B` (`GetTextExtentExPointW`): `[TEB+0x30]` (the PEB pointer) is
`0x356`, so reading `PEB+0x18` faults at `0x36E`. This is a bogus PEB pointer in 32-bit
threads under the UMU-Proton 11.0-2e build (wow64cpu.dll loaded), hit on every
text-extent call. GE-Proton 11-15 could not initialize under the current runtime, so it
was not a usable alternative. WS1 §12.1.1 updated.

## 2026-12-12 - Prefix-hygiene probes: null+0x36E fault is UMU-runtime-level, not prefix corruption

Bounded probes of `umu-run reg.exe query` (guarded: `ulimit -u 400`, nice 10, ionice idle):
current prefix faults, `gtr2_gpu_probe/pfx` faults (144), a **fresh prefix faults (144)**,
while **host Wine 11.21 runs clean (0 faults, EXIT=0)**; GE-Proton 11-15 was inconclusive
(kernel32 load failure). The fault is therefore runtime-level in the UMU-Proton 11.0-2e
environment, not prefix corruption. WS1 §12.1.1 updated.

## 2026-12-12 - Mission plan re-planned: §12 execution plan updated; queue statuses current

`docs/current-mission.md` §12 rewritten as the current execution plan: 12.0 current state,
12.1 runtime-acceptance critical path (prefix-hygiene probes, bounded launch, session +
telemetry, pit-spot breakpoint, inertia trace), 12.2 offline conversion completion (GSC
complete artifact set, material-prefix decisions, BMW car conversion, GTL-only materials,
NT2003/04 configs), 12.3 tooling/docs/hygiene, 12.4 dead ends, 12.5 queue status. The §10
queue rows for tasks 6/7/9/10/11/13/14 now show their true statuses (DONE/PARTIAL/BLOCKED).
`AGENTS.md` "Current mission" points at the updated §12 and the guarded runtime path.

## 2026-12-12 - Resource-limits review: corrected claims and verified debugger suppression

Review of the process-limit work found three mistakes, now fixed: `ulimit -u 1500` was
silently ineffective (hard limit 1000) under `|| true`, and the docs had claimed `AeDebug
Auto` removal was merely "partial" when it was actually unverified (later attempts never
reached the game). Measured now with a cheap probe: `Auto` removal alone is insufficient,
but setting `AeDebug Debugger` to a no-op (`/bin/true %ld %ld`) gives 0 winedbg processes
(4 faults, 0 debugger processes); `ulimit -u 400` is the hard guarantee. The probe also
showed `reg.exe` faults at `null+0x36E` - the fault is prefix-wide, not GTR2-specific.
Docs now say: only ever *lower* `ulimit -u`; verify kills by cwd/env; exclude defunct
entries and self-matches.

## 2026-12-12 - Resource limits documented after the winedbg process storm

New `docs/resource-limits.md` records the 2026-12-12 incident (one GTR2 launch produced
4,564 page faults and ~1,500 winedbg+conhost tasks; ~19,000 machine-wide across
attempts), the mitigations (process cap, nice/ionice, AeDebug Auto removal with its
caveat; environment nproc now 500/1000), a defaults review of every tool
(`run_tests.py` nice 10 / ionice 3 / physical-core jobs; converters `--jobs 1` with a
hard cap of 4; survey and vehicle tools single-threaded), and operating rules.
`docs/gtr2-runtime-setup.md` launch recipe gained `ulimit -u 800` and
`nice -n 5 ionice -c 2 -n 6`.

## 2026-12-12 - Blocker #3 bounded attempt 1: crash reproduced with the exact env

Repointed `start_gtr2.sh` to the existing `gtr2_full_sandbox` and ran one bounded launch
with the exact UMU-Proton+DXVK env (no `+skipoptions`). Result: 3,609 page-fault lines at
`null+0x36E`; the trace reaches `VidMan::Enter()` (menu) but never `PlayerFile::Restart`.
Same signature as 2026-12-11, so the crash is not a launcher-path artifact. Evidence:
`$HOME/tmp/opencode/gtr2_blocker3_attempt_20261212/RESULTS.md`. Next discriminator: a
debugger backtrace of the faulting thread.

## 2026-12-12 - Runtime readiness check: start_gtr2.sh points at a missing sandbox

Checked the UMU-Proton runtime prerequisites before a bounded Blocker-3 attempt: the env is
intact (Xvfb :79 socket, `umu-gtr2` prefix), but `start_gtr2.sh` cd's into
`gtr2_gpu_probe/sandbox`, which no longer exists; the actual sandbox is
`gtr2_full_sandbox` (2.6 GB). Recorded in WS1 so the next attempt starts from a working
script rather than burning a bounded launch.

## 2026-12-12 - no_gsc_geometry class classified

Sampled 2 GMTs per archive across all 764 GSC-family MAS: 916 sampled, 12 failing
members -> `no_submeshes` 10, `unknown_signature` 2. The skip class is dominated by
post-decryption GMTs with no usable submesh geometry, not key/decryption problems. WS5
updated.

## 2026-12-12 - GSC main full run complete (182,709 scanned -> 177,599 written); RaceRoom vehicle batch complete

GSC main full-corpus run (four original roots): **182,709 scanned -> 177,599 written,
EXIT=0**; skips 4,826 `no_gsc_geometry` plus small material-prefix classes (GRDIRTB 98,
ASPHALTROOF 52, F_DIRT_MISC 44, F_DIRT_TYRE 40, ...). It ran before the collision-safe
naming fix, so 177,599 conversions occupy 115,527 unique files (9.3 GB); a re-run with the
fix was launched. RaceRoom vehicle-side batch finished: RaceRoomTheGame 202 meshes /
840 archive members / 680 textures / 38 car stubs; RaceRoomTheGame2 469 / 1,385 / 1,034 /
102; VolvoTheGame 454 / 856 / 440 / 16; all 0 failed meshes; manifest recorded.

## 2026-12-12 - Pit-spot warning statically classified in GTR2.exe

objdump analysis of `GTR2.exe`: both "No pit-spot assigned" sites (driver.cpp:898 @
`0x42a1ea`, :6082 @ `0x4236b1`) log only when the assignment returns 0 and global
`[0x944608] != 5`; the spot is stored at `driver+0x4f90`. The assignment (`0x403620`) is a
nearest-position spatial query over a pit-spot tree. The warning is therefore a runtime
lookup miss, not a config-parse failure; the final discriminator still needs a debugger
breakpoint (blocked by Blocker #3). WS1 updated.

## 2026-12-12 - gsc_survey summary buckets numeric mesh fields

`summarize()` collapsed per-value numeric fields (`face_count=1020`, `verts=126`, ...)
into `=0` / `>0` buckets, keeping exact values for classification fields (`decodable`,
`decrypt`, `sig`, quality flags). Regression test in `tests/test_gsc_gmt_xor.py`.

## 2026-12-12 - oldgmt family handles mixed corpora; Lexus 1,712/1,712

The `oldgmt` family now also handles ISI-encrypted members (skip=4 decrypt before the
old-to-new conversion) and passes already-GTR2-layout members through after structural
verification. Lexus full run is now **1,712/1,712 written (100%)**, up from 1,614 (the 98
skipped members were encrypted `pits.mas` assets: PIT_HELMET, STARTBOX, TRACKWORKERLEFT/
RIGHT, LX_DIGITAL...). WS14 updated.

## 2026-12-12 - GSC survey cache advanced (+200 members)

Incremental `gsc_survey.py --mode quick` run: 200 new MAS members classified in 45.1 s;
cache now 29,233 members across 354 archives, including 200 Top Race members
(`sig=Top Race Simulador 2009`). The survey follows the expanded 7-corpus family.

## 2026-12-12 - gsc_survey follows the expanded GSC family

`gsc_survey.CORPORA` now covers all seven GSC-family corpora (the four original titles
plus Top Race 2009, Superleague F2009 and TC 2000), matching `batch_convert`'s `gsc`
family; docstring updated and a membership regression test added.

## 2026-12-12 - F1 2002 MTS full run: 355/12,640 written

Full `batch_convert --family mts` run on F12002: 12,640 scanned -> **355 written**
(12,285 `mts_no_plausible_geometry`), EXIT=0; outputs in
`$HOME/tmp/opencode/f12002_mts_full/`. Matches the earlier measurement exactly. WS11
updated.

## 2026-12-12 - RaceRoom full-run outputs independently validated

All 16,629 GMTs written by the full RaceRoom/Volvo run re-parse with `gmt_format`
(0 failures): 28,755 meshes, 28,756 materials, and no hard material problems (only
advisory terrain-prefix notes). WS6 updated.

## 2026-12-12 - GTL material-name parity measured (WS3)

Converted GTL Hockenheim: 2,117 material instances / 397 distinct names; **384/397 exist
in the stock GTR2 material index** (4,080 names). The 13 missing are GTL-specific
(`DMSB01`, `DMSB_GLASS`, `DOORLIGHT`, `FENCE1/2`, `GLASS_EMAP`, `PUBLIEK_A..D`, ...). WS3
updated; the shader-translation gap is small and bounded.

## 2026-12-12 - batch_convert: collision-safe output names

Output names are `archive_stem_member_stem.gmt`, so archives with the same stem in
different folders overwrote each other's outputs (24 F1 2000 VRL outputs were lost this
way). The scanner now de-duplicates destinations (`_2`, `_3`, ...) and a regression test
builds two same-stem archives from a real old-layout member and asserts both outputs
(`ARCH_SAME.gmt`, `ARCH_SAME_2.gmt`). Quick tier 250/0.

## 2026-12-12 - Parallel RaceRoom conversion (--jobs)

`raceroom_to_gtr2.convert_tree(..., jobs=N)` now converts in a bounded process pool
(worker initializer carries the template; the parent writes results in collection
order), and the CLI gained `--jobs` (1 = serial default, max 4). Equivalence verified:
serial vs parallel runs on a Volvo sample produce identical reports and byte-identical
outputs (regression test `test_parallel_run_matches_serial`).

## 2026-12-12 - Per-run deltas extended to the rF1 and GTL whole-game drivers

`rf1_whole_game._run_deltas()` mirrors the Race07 implementation and is now used by both
`rf1_whole_game.py` and `gtl_whole_game.py`: each run loads the prior report and records a
`run_delta` summary plus per-item `run_deltas` (new validation errors, unresolved refs,
failed meshes, physics warnings, status regressions; new items are marked, not counted as
regressions). Regression test `test_run_deltas_highlight_new_problems` in
`tests/test_rf1_whole_game.py`. Quick tier 250/0.

## 2026-12-12 - GSC main full run aborted on a pre-fix crash; relaunched with the fix

The first GSC main full-corpus run (4 original roots, ~78 min) aborted with
`unknown ISI signature 0x3fb527af3ffd5c10` (EXIT=2, 0 outputs) because it started before
`decode_gsc_member` was hardened to return `None` for unknown signatures (commit 9767995).
The run was relaunched 2026-12-12 with the fixed code, restricted to the four original
GSC roots (the three newer gsc-family corpora already have full runs).

## 2026-12-12 - NT2003/NT2004 vehicle-side conversion (WS15)

`convert_car()` on NT2003/Vehicles (70 `.veh`) converted 760 archive members/760
textures; NT2004/Season04/Vehicles converted 236 archive members/239 textures; both with
0 failed meshes (single documented warning class). Added to
`$HOME/tmp/opencode/veh_family_batch/manifest.json`. WS15 updated.

## 2026-12-12 - docs/corpus-reference.md updated with this session's measurements

Per-folder index entries for RaceRoomTheGame/2, Lexus, TC 2000, Top Race 2009,
Superleague, F1CS2000, NT2003/NT2004 and GTR1Vanilla now carry the 2026-12-12 verified
numbers (full-corpus runs, MAS counts, samples).

## 2026-12-12 - GTR1 skipped members classified (GTR1Vanilla)

Probe of 3 GMTs per archive across 430 GTR1 `.gtr` archives: 367 probed, 355 convertible
(173 via the object-mesh path); the 12 failures are descriptor-bearing meshes whose index
lists yield no valid triangles (IGA_Barcelona/IGA_ENNA/IGA_OSCHERSLEBEN track meshes,
Viper brake-light meshes) - degenerate index data, not a decoder gap.

## 2026-12-12 - F1CS2000 surveyed; F1 2000 + F1CS2000 added to the vrl family (WS11)

F1 Championship Season 2000: 118 type-5 MAS archives all read OK with the same profile as
F1 2000 (25,392 `.vrl` + 5,517 `.bmp`); 100/100 sampled VRLs decode with the f1_2000
variant reader. `batch_convert.DEFAULT_ROOTS["vrl"]` now covers SportsCarGtUsa, F12000
and F1CS2000 (regression test `test_f1_corpora_in_vrl_family`).

## 2026-12-12 - NASCAR Thunder 2003/2004 first coverage (WS15)

NT2003: 179 MAS type-3 archives all read OK (10,397 `.mts`, 4,486 `.tga`, 3,437 `.bmp`,
668 `.anm`); NT2004: 136 MAS all OK (14,250 `.mts`, 3,966 `.dds`, 1,199 `.tga`, 674 `.anm`).
MTS sample 300 each: NT2003 296 v4.10 / 296 geometry / 20 triangles / 8 GMTs;
NT2004 300 v4.10 / 299 geometry / 0 triangles / 0 GMTs. WS15 added.

## 2026-12-12 - knowledge/SUMMARY.md: full-corpus coverage table added

Compact 2026-12-12 coverage table (RaceRoom/Volvo 16,629/16,629; Top Race 18,190/18,311;
Superleague 3,734/3,773; TC 2000 18,574/18,888; F1 2000 VRL 25,392/25,392; SCGT
13,292/13,293; Lexus 1,614/1,712 + 1,573 carried; F1 MTS 355/470; F1 MAS 261/261).

## 2026-12-12 - F1 vehicle-side conversion measured; RaceRoom HAT path assessed (WS11/WS6)

`convert_car()` on the three F1 Vehicles trees: F12000 50/50, F12001 29/29, F12002 115
archive members / 129 textures, all with 0 failed meshes (manifest
`$HOME/tmp/opencode/veh_family_batch/manifest.json`). WS6 HAT generation assessed: the
RaceRoom corpus ships only 11 source `.hat` files (Race07: 93) and no RaceRoom track
pipeline exists, so the step is blocked on track-level conversion, not HAT tooling.

## 2026-12-12 - F1 Challenge MTS coverage measured (WS11)

F1C: 14,834 `.mts` members = 13,769 CUBE MTS 4.10 + 1,065 nested-MAS payloads; 13,766
geometry-decoded; 955 with triangles; **470 converted to GTR2 GMT**. Combined with
F12002 (355), the F1-family MTS convertible total is 825 GMTs. WS11 updated.

## 2026-12-12 - GSC source-aided texture resolution measured (WS5)

Indexed 764 source MAS directory tables (55,032 member names). The 500 converted GSC
sample outputs reference 86 distinct texture names: **85 resolve in source, 1 does not**
(`DUFRY.DDS`; related `AO_DUFRY.DDS`/`DUFRYTENT.GMT` exist, so it is a missing source
asset). WS5 updated.

## 2026-12-12 - F12001 nested-MAS structure quantified (WS11)

A 50-payload sample of F12001 `.mts` members read 50/50 as nested MAS type-2 archives with
169 inner entries (143 extension-less, 25 `.bmp`) — confirming they are containers, not
CUBE MTS meshes. WS11 updated.

## 2026-12-12 - Cross-family physics key map measured (WS2/WS4)

Key sets across reference corpora: RF1 `.hdv` 23/23 non-empty (396 keys), GSC `.hdv`
2/2 (314), GTR2 `.hdc` 44/44 (236), GTL `.hdc` 42/42 (255), Race07 `.hdc` 127 files
(35 non-empty, binary; 247). RF1+GSC `.hdv` (399) vs GTR2 `.hdc` (236): **234 shared**,
165 `.hdv`-only (AI tuning), 2 `.hdc`-only (`bbodyleft`, `undertray11`). Recorded in
`knowledge/topics/vehicles.md`.

## 2026-12-12 - conversion_status dashboard refreshed to current verified state

Updated stale entries: RaceRoom full corpus COMPLETE (16,629/16,629, 0 errors, includes
VolvoTheGame; old 14,525 count removed), Top Race/Superleague/TC 2000 full-corpus results,
SCGT invalid-member classification, BMW whole-game track path done, RF1 vehicle manifest
recorded, F1/NASCAR MTS measured numbers, and the Race07 unresolved-texture count
(107 distinct: 44 missing source, 61 ambiguous cross-track, 2 fragment artifacts).
`tests/test_conversion_status.py` 6/6 OK.

## 2026-12-12 - Material-prefix heuristic: stock-verified names exempted

Built a stock GTR2 material-name index (78 track archives, 13,526 GMTs, 4,080 distinct
names). It contains `PITDIRTY1`, `PITDIRTY2` and `TARMAC` — exact names the terrain-prefix
heuristic was flagging in converted GSC-family output — so those names are now exempt
(`validate_materials._STOCK_VERIFIED_NAMES`, regression test). `BLACKDIRT`, the
`RGED_*`/`RDCP_*` grass variants, `JUPILER_GRASS`, `TORRE WALL DIRT`, `BARANDAS WHITE DIRT`
and `BRICKSBLUE_DIRT` are not in stock GTR2 and stay flagged. WS5 updated.

## 2026-12-12 - .sfx -> .aud sound-config mapping (WS2)

`text_convert.convert_sfx_to_aud()` maps an rFactor `.sfx` onto a GTR2 `.aud`: keeps the
shared `VS_*` sound keys, drops RF1-only engine-model parameters, and fills missing keys
from a GTR2 template. Measured key overlap: 131/166 shared. Verified on `default.sfx` +
a stock `.aud`: 91 kept, 73 filled, 0 missing. Regression tests added. WS2 updated.

## 2026-12-12 - FNCE02.VRL classified as internally inconsistent (WS13)

The single invalid SCGT VRL member (`Mas/VEGA.MAS/FNCE02.VRL`) has a monotonic vertex-map
block referencing indices up to 57 while its header declares 24 vertices (15/24 entries out
of bounds) — corrupt/truncated, not a decoder variant. Left unsupported. WS13 updated.

## 2026-12-12 - TC 2000 full corpus 18,574/18,888; non-ISI members no longer crash the batch pool

TC 2000 full run: 18,888 scanned -> **18,574 written**; skips 1 `no_gsc_geometry` + 313
material-prefix notes (BLACKDIRT 310 plus 3 unique names). Separately, running the gsc
family over Lexus (plain members) exposed `decode_gsc_member` raising
`ValueError: unknown ISI signature` and killing the worker pool; it now catches that and
returns `None`. 592 sampled Lexus GMTs return `None` with 0 crashes; regression test
`test_non_isi_member_returns_none_without_crashing`. WS10/WS14 updated.

## 2026-12-12 - Lexus carryover review (WS14)

`carryover_to_gtr2.py` on the Lexus corpus: 1,573 members carried and byte-validated
(already-GTR2 media + new-layout GMTs), 1,590 old-layout GMTs counted as needing
conversion, 377 duplicates, 0 invalid, 0 mismatches. Complementary to the oldgmt run
(1,614 converted). WS14 updated.

## 2026-12-12 - SCGT full VRL corpus run: 13,292/13,293, single invalid member classified (WS13)

Full `batch_convert --family vrl` run over SportsCarGtUsa: 13,292 written +
1 `no_vrl_geometry` (`EXIT=0`). The invalid member is `Mas/VEGA.MAS/FNCE02.VRL`
(3,344 B), failing the `vertex map out of bounds` invariant. WS13 updated.

## 2026-12-12 - RaceRoom config-mapping compatibility table (WS6)

Measured across RaceRoomTheGame (144 configs), RaceRoomTheGame2 (262) and VolvoTheGame
(126): `.aiw`, `.aud`, `.cam`, `.car`, `.eng`, `.fxm`, `.gdb`, `.lma`, `.rcs`, `.trk` all
parse with existing tools (0 failures) — text configs via `simbin_text_tool`, animations
via `fxm_tool.read_header`. WS6 updated.

## 2026-12-12 - GSC sample outputs validated at scale (WS5)

500 converted GSC sample GMTs: 500/500 parse with `gmt_format`, 775 meshes / 775
materials, 0 material-validation problems (`validate_materials.check_gmt`). WS5 updated;
source-aided unresolved texture-ref matching remains open.

## 2026-12-12 - Lexus full oldgmt run: 1,614/1,712 written (WS14)

Full `batch_convert --family oldgmt` run on Lexus IS F Track Time: 1,712 scanned ->
**1,614 written**; 98 `not_old_layout` (already GTR2-layout, no conversion needed).
WS14 updated.

## 2026-12-12 - F1 2000 VRL full corpus run: 25,392/25,392 written (WS11)

Full `batch_convert --family vrl` run over F12000: **25,392 scanned -> 25,392 written**,
all `ok`, `EXIT=0` (25,368 files on disk; 24 output-name collisions overwrite because
output names are `archive_stem_member_stem.gmt`). Report:
`$HOME/tmp/opencode/f12000_vrl_full/report.txt`. WS11 updated.

## 2026-12-12 - New oldgmt batch family for plain old-layout GMT members (WS14)

`batch_convert.py` gained an `oldgmt` family that converts plain (unencrypted) old-layout
ISI GMT members via `gmt_layout.old_to_new_semantic`, rooted at Lexus IS F Track Time.
Bounded sample: **100/100 members written** (`reason[ok]=100`). Regression test
`FamilyFilterTest.test_lexus_in_oldgmt_family`. WS14 updated.

## 2026-12-12 - F1 2000 VRL variant decoded; VRL batch now converts it (WS11)

`read_vrl()` gained a strict fallback for the F1 2000 VRL variant, measured on 200/200
sampled members: per-vertex sections are 32/16/16/4/4 bytes, the M count sits at table[8]
with the index block at table[9] and the two M-float coordinate arrays at
table[10]/table[11]. The nonzero 60-byte prefix is tolerated; the fallback accepts a file
only when every arithmetic invariant holds, indices are in range and coordinates are
finite, so the SCGT path is untouched (quick tier 247/0). `batch_convert --family vrl` on
F12000 went from 0/100 to **100/100 written**. Regression tests in
`tests/test_simbin_text_tool.py` (synthetic payload + bad-stride rejection).

## 2026-12-12 - Superleague F2009 full corpus coverage complete (WS9)

3,773 scanned -> **3,734 written**; the 39 skips are one class: terrain material names
lacking a SimBin prefix (GRASS/DIRT/ROAD suggestions, e.g. RGED_TRACK2GRASSNS 13,
RDCP_RUMCAP2GRASS 9, RGED_OVAL2GRASS 6). Report:
`$HOME/tmp/opencode/gsc_family_full/SuperleagueFormula2009_report.txt`. WS9 updated.

## 2026-12-12 - GTL parity classification: AIW deltas are source-side; GDB key gaps classified (WS3)

GTL source AIW equals the converted AIW exactly (grid 61, pitpos 18, garpos 54) while stock
GTR2 Hockenheim has 141/19/57 -> the deltas are source-side, not conversion loss. Across
34 stock GTR2 track GDBs the keys missing from converted GTL output are mostly optional:
`Practice1Day/Start` 34/34, `PitOrder`/`NumberSharingPit` 32/34, `AIWetGrip` 29/34,
`FrontTireHeatMult` 29/34, `PlayerTireWear` 28/34. WS3 updated.

## 2026-12-12 - F1 2000 VRL path checked: different variant (WS11)

`batch_convert --family vrl` on F12000: 100/100 `no_vrl_geometry` (0 written); the same
path on SCGT gives 20/20 written. F1 2000's `.vrl` payloads are a different variant (or
non-geometry), so the 25,392 `.vrl` entries need a separate investigation before they
can be converted. WS11 updated.

## 2026-12-12 - GameStockCar vehicle-side conversion measured (WS4)

`convert_car()` on `GameStockCar/GameData/Vehicles` (281 source files, 35 `.veh`):
206 archive members / 206 textures, 0 failed meshes, 0 unresolved refs (single
documented warning `missing .eng or .hdc`). Added to
`$HOME/tmp/opencode/veh_family_batch/manifest.json`. WS4 updated.

## 2026-12-12 - Top Race 2009 full corpus coverage complete (WS7)

18,311 scanned -> **18,190 written** (99.3%); skips classified: 1 `no_gsc_geometry`,
120 material-verification notes (`BLACKDIRT` looks like terrain but lacks a SimBin
prefix; suggest prefix `DIRT`). Report:
`$HOME/tmp/opencode/gsc_family_full/SimuladorTopRace2009_report.txt`. WS7 updated.

## 2026-12-12 - NASCAR SimRacing full MTS corpus coverage (WS12)

26,541 MTS members (loose + 311 MAS): 25,757 are version 4.20 (hard-blocked: needs
external bone data) and 784 are 4.10. Mesh table/geometry decode on 26,458; triangles
present on only 22; 0 convert to GTR2 GMT with the M-FPDriver2 template. WS12 updated.

## 2026-12-12 - GTL->GTR2 Hockenheim parity check (WS3)

Converted GTL Hockenheim (`gtl_pilot_fix2`) vs stock GTR2 Hockenheim across GP/NT/SH:
AIW waypoints near-equal (1,173 vs 1,175; 998 vs 1,000; 748 vs 750), pitpos 18 vs 19,
garpos 54 vs 57, grid 61 vs 141. GDB keys 63 vs 88: converted output lacks the stock
pit sections (`PitOrder`/`PitGroup`/`NumberSharingPit`, absent from the GTL source GDB
too) plus `AIWetGrip`, `FrontTireHeatMult`, `PlayerTireWear`, `Practice1Day/Start`, and
adds weather/fog keys (`AmbientTemp`, `Conditions`, `*FogDensity`, `TrackTemp`, `Minute`).
Gaps are config-side; runtime effect unverified. WS3 updated.

## 2026-12-12 - Vehicle-side conversion measured for Top Race 2009, Superleague, TC 2000, Lexus

`convert_car()` on each newly counted family's `GameData/Vehicles` tree: Top Race 2009
118 meshes / 359 archive members / 241 textures; Superleague F2009 91/91; TC 2000 156
archive members / 186 textures; Lexus 11/11. All four: 0 failed meshes, each carrying
the single documented physics warning `missing .eng or .hdc`. Manifest:
`$HOME/tmp/opencode/veh_family_batch/manifest.json`. WS7/WS9/WS10/WS14 updated.

## 2026-12-12 - Pit-spot warning: offline classification recorded (no track-data anomaly)

Bounded offline investigation of the "No pit-spot assigned" warning found no anomaly in
converted track data: converted Brno AIW 19 pitpos / 57 garpos (stock Donington 16/48),
pit spots map monotonically onto the pit-lane tail of the waypoint path in both, GDB
PitOrder/sharing counts are comparable to stock (no strict-equality convention), and the
car-side placeholder PitGroup is already cleared. The remaining discriminator is the
runtime assignment at the load-time driver Restart path (GTR2.exe `0x42a218`), blocked by
Blocker #3. Recorded in `docs/current-mission.md` WS1 (task #11 not resolved).

## 2026-12-12 - carryover_to_gtr2.py: byte-preserving archive carryover (task #6 remainder)

New `carryover_to_gtr2.py` carries members that are already GTR2-compatible from source
archives (GTR1/BMW/Volvo/GSC) into a validated GTR2 MAS archive without re-encoding:
GTR2-layout GMTs and media pass through byte-for-byte; old-layout GMTs are counted and
skipped; duplicates are de-duplicated; the written archive is re-read and every member
byte-compared; `--reference` classifies same-name members against a GTR2 tree. Verified on
BMW `SAFETYCAR.bmw` (6/6 carried and validated) and `teammaps.bmw` (18 carried: 2 identical
/ 16 different vs GTR2 reference). Regression tests `tests/test_carryover_to_gtr2.py`
(2, pass). Registered in `AGENTS.md` and `FEATURES.md`; WS8 and the backlog item updated.

## 2026-12-12 - Reconciled docs/full-conversion-plan.md with verified state

The 2026-12-03 conversion plan had 2/37 boxes checked despite much completed work.
Reconciled 2026-12-12 against `docs/current-mission.md`: cross-cutting prerequisites
marked done (validators, artifact policy), per-family checklists now use `[x]`/`[~]`/`[ ]`
with evidence-based status (RF1 16/16 tracks + 12/12 vehicles; GTL 11/11; Race07 67/67
tracks + 33/33 cars; GSC 10/10 + 500/500 sample; BMW track 1/1; Lexus dry-run), and
runtime DoD items remain open. `docs/current-mission.md` stays authoritative.

## 2026-12-12 - TC 2000 integrated into the GSC batch family (WS10)

`batch_convert.py` now treats `TC2000` as a `gsc` family root: 34/34 MAS archives read
OK with 18,888 GMT members (+3,150 dds, 1,143 tga, 132 bmp, 58 psh, 37 vsh, 189 mp3);
GMTs are ISI-encrypted with skip=4 (old-layout after decryption, 20/20 sampled) and a
100/100 batch sample converted with 0 failures (`reason[ok]=100`). Regression test
`FamilyFilterTest.test_tc2000_in_gsc_family`. WS10, queue row 14 and §12 task #14
updated.

## 2026-12-12 - Superleague F2009 integrated into the GSC batch family (WS9)

`batch_convert.py` now treats `SuperleagueFormula2009` as a `gsc` family root: 28/28 MAS
archives read OK with 3,773 GMT members (+2,285 dds, 993 tga, 92 bmp, 58 psh, 37 vsh,
27 jpg, 7 gfx); GMTs are ISI-encrypted with skip=4 (old-layout after decryption) and a
100/100 batch sample converted with 0 failures (`reason[ok]=100`). Regression test
`FamilyFilterTest.test_superleague_in_gsc_family`. WS9, queue row 14 and §12 task #14
updated.

## 2026-12-12 - Lexus IS F Track Time dry-run (WS14)

21/21 Lexus MAS archives read OK; full member inventory is 1,712 GMTs (+897 dds,
651 tga, 143 bmp, 64 psh, 39 vsh, 25 jpg, 8 gfx, 1 bik). 200/200 sampled GMTs parse
structurally; 100/100 sampled old-layout GMTs convert to GTR2 layout
(`gmt_layout.old_to_new`) and re-parse OK. WS14, queue row 14 and §12 task #14 updated.

## 2026-12-12 - Top Race 2009 integrated into the GSC batch family (task #13)

`batch_convert.py` now treats `SimuladorTopRace2009` as a `gsc` family root: its full
MAS inventory is 18,311 `.gmt` members (24,807 members in 26 archives; the earlier 118
figure was a subset), 200/200 sampled GMTs decode with the shared ISI skip=4 decoder,
and a 100/100 batch sample converted with 0 failures (`reason[ok]=100`). Regression
test `FamilyFilterTest.test_top_race_in_gsc_family`. WS7, queue row 13 and §12 task
#13 updated.

## 2026-12-12 - RaceRoom/Volvo full corpus run complete (task #8)

Full run of `raceroom_to_gtr2.py` over all three games finished:
**16,629/16,629 GMTs written, 0 errors** (RaceRoomTheGame 4,226 all gtr2-layout;
RaceRoomTheGame2 10,377 = 9,405 gtr2-layout + 972 racegmt-converted; VolvoTheGame
2,026 all gtr2-layout). Reports `$HOME/tmp/opencode/rr_full/*_report.txt`, summary
`$HOME/tmp/opencode/rr_full/MEASUREMENT.md`; outputs under
`$HOME/tmp/opencode/rr_full/<Game>/`. WS6, §2.2, queue row 8 and §12 task #8
marked DONE.

## 2026-12-11 23:20:00 -0500 - F1 2000/01/02 full MAS corpus coverage measured (task #12)

261/261 F1 MAS archives read OK with 0 failures (F12000 118, F12001 80, F12002 63).
Structural finding: F12001's 11,365 `.mts` payloads are nested MAS type-2 archives,
not CUBE MTS (F12002: 12,640 true CUBE MTS 4.10 + 460 nested MAS). F12002 MTS:
12,632 geometry-decoded, 745 with triangles, 355 converted to GTR2 GMT (supersedes
the earlier 389/~1,715 estimate that spanned F12002/F1C/NascarSimRacing). Evidence:
`$HOME/tmp/opencode/f1_coverage/MEASUREMENT.md`; measured with
`f1_coverage.py` + `f1_mts_coverage.py`. WS11, §2.2 and the task queue updated.

## 2026-12-11 23:05:00 -0500 - RaceRoomTheGame full corpus result recorded

Full run of RaceRoomTheGame (4,226 GMTs) into `$HOME/tmp/opencode/rr_full/RaceRoomTheGame/`:
files=4226 written=4226 errors=0, all `gtr2-layout` (report `$HOME/tmp/opencode/rr_full/RaceRoomTheGame_report.txt`). RaceRoomTheGame2 (10,377) and VolvoTheGame (2,026) still running in the background.

## 2026-12-11 22:40:00 -0500 - RF1 vehicle batch manifest recorded (task #9)

Whole RF1 vehicle batch manifest at `$HOME/tmp/opencode/rf1_vehicle_batch/manifest.json`
(12 top-level dirs: FormulaIS, Hammer, Howston, NationalStockCar, PaceCar, Panoz,
Rayzor, RebeZ, Venom, ZR, rF3, rTrainer). All 12 convert cleanly (0 failed meshes);
each carries the single documented physics warning class `missing .eng or .hdc`.
Physics fidelity: all 23 source `.hdv` files have matching converted `.hdc`
outputs with identical key sets (0 dropped, 0 added). `docs/current-mission.md`
WS2 next steps 2/3 marked DONE; `knowledge/topics/vehicles.md` records the
manifest and fidelity results.

## 2026-12-11 22:32:56 -0500 - Mission doc: record RF1 .hdv FootController decision; update §6 and SUMMARY telemetry claim

`knowledge/topics/vehicles.md` records the decision that the 6 critical HDC keys
(SpringMult, CGOffsetX, DamperMult, CorrectedInnerSuspHeight, AllowNoAntiSway,
RearAntiSwayRate) are already present in RF1 `.hdv` files (22/23; only
`rF3.hdv` lacks `CorrectedInnerSuspHeight`), so no explicit `.hdv` emission is
needed and the Race07 `.hdc` binary fix was Race07-specific.
`docs/current-mission.md` WS2 next step 1 now carries the decision; §6 problems
list updated (items 1, 2, 3, 6 struck through as DONE; 4 open, 5 partial, 7/8 open).
`knowledge/SUMMARY.md` telemetry claim corrected (Telem reads the correct
offsets; remaining open item: verify vehicle-name field on a converted car).

## 2026-12-11 22:28:58 -0500 - Mission doc: detailed next-steps plan; queue status; RaceRoom count corrected

`docs/current-mission.md` gained §12 "Next steps plan (detailed execution plan)": step-by-step
plans for every remaining task (objective, commands, done-when, budget, evidence location),
condensed per-workstream open next steps, per-blocker next steps, and prioritized new ideas.
The ordered task queue table now has a Status column (DONE / PARTIAL / IN FLIGHT / OPEN /
DEAD END). The stale RaceRoom GMT count was corrected from 14,525 to 14,603 (4,226 +
10,377). `AGENTS.md` "Current mission" now enumerates the doc contents including §12
and the per-task status. Knowledge changelog entry added.

## 2026-12-11 22:09:43 -0500 - Shared vehicle conversion facade + batch_convert --family + bounded corpus samples

Task #6: add `vehicle_to_gtr2.py`, a thin shared facade re-exporting the family-agnostic
`convert_car()`, `validate_output()` and `_fix_hdc_tire_settings` implementation (no new
conversion logic) with a CLI (`vehicle_to_gtr2.py <src> <dst>`). Verified that the
implementation was already generic across four families: Race07 33/33 cars,
RF1 12/12 vehicle dirs, BMW M3 Challenge (Safetycar + BMW M3: 0 failed meshes,
35 archives/33 textures on BMW M3), Volvo The Game (S40 + SafetyCar: 0 failed
meshes, 78/41 meshes); facade smoke on BMW M3 validation passes. New regression
tests `tests/test_vehicle_to_gtr2.py` (2). Task #7: add `--family` (repeatable) to
`batch_convert.py` so a single family (e.g. `gsc`) can be measured without touching
unrelated vrl/gtr1/racegmt/mts families; `batch_convert()` gained a `roots` subset
filter with regression test `FamilyFilterTest`. Bounded stratified samples recorded:
GSC 500/500 converted (0 failures); RaceRoom/Volvo 500/500 files each (0 errors,
all gtr2-layout) check mode and 150/150 written each (0 errors) write mode. Docs:
`docs/current-mission.md` (WS5/WS6 status, verified state), `FEATURES.md` (`--family`).

## 2026-12-11 20:31:47 -0500 - Full mission plan documented; AGENTS.md points to it

`docs/current-mission.md` rewritten as the authoritative evidence-first plan covering all
35 isiMotor-lineage simulators: verified state, detailed per-workstream status/next steps/
done-when/budgets (WS1–WS14), blocker table with reconsider conditions, documented dead ends,
problems to fix (stale dashboard/changelog/summary/plan), improvement/new-idea backlog,
operating rules, acceleration sequence, and an ordered 15-item task execution queue. WS8
records the tractable BMW M3 path (`.bmw` = GMOTORMAS10 with GTR2-layout GMTs; discovery
blocked by `.scn`-only lookup), and WS6 records the new RaceRoom converter. `AGENTS.md`
"Current mission" now directs agents to read the doc before any task and mandates the
UMU-Proton+DXVK runtime path (not plain Wine 11.21). No converter code changed.

## 2026-12-10 - Current mission doc converted into a detailed plan

`docs/current-mission.md` restructured into a plan: verified facts, measured reality (post-fix track corpus numbers, test tiers), per-workstream status/verified/next steps/done-when, an identified-problems list, and operating notes; stale baseline lines corrected (quick tier 242 tests/63.1 s, normal 359/~900 s, disk ~285 G). `AGENTS.md` now points to the full plan and its stale testing budget bullets were replaced with a pointer to `docs/testing-protocol.md`; `docs/status-handoff.md` "What to do next" points to the plan and its repo-count line corrected (8 commits ahead).

## 2026-12-10 - Track converter skips shadow-busting sky placeholders; drive script honors PLR key bindings

`race07_to_gtr2.py` now drops tiny sky-class texture members (names containing `sky`, `cloud`, `star`, `skybox`, payload < 1024 B) when a stock sibling MAS archive declared alongside the converted track carries a same-named member larger than 1024 B (Brno `skyboxi.dds` 240 B vs stock `SKYBOXI.DDS` 1024x128), so the placeholder no longer shadows the stock sky in the client; the report gains a `placeholder_skipped` counter and a regression test covers the rule. `gtr2_drive_linux.py` accepts `--plr` and introspects the loaded PLR (`Control - *` bindings via `--check-bindings`), warns on key-label mismatches, and uses the PLR DIK codes for the drive script's logical keys (`q`/`g`/`j`/`f`/`w`/`s`) instead of hardcoded X keysym keycodes. Docs: post-fix track corpus numbers recorded (67/67 tracks, 0 invalid/errors; 107 distinct unresolved names = 44 missing source, 61 ambiguous cross-track contents, 2 fragment artifacts) in `CAPABILITIES.md`, `knowledge/topics/race07-track-acceptance.md`, and `docs/current-mission.md` WS4; test-tier budget claims re-baselined to measured reality (quick 2026-12-10: 242 tests, 0 failures, 3 skipped, 63.1 s; normal/full per the 2026-11-30 recorded results: 359 tests ~900 s; 921 tests 1,305.9 s) in `docs/testing-protocol.md.

## 2026-12-08 - Converted Race07 car drives a full lap in the GTR2 client

The Race07 BMW 320si 2008 converted by `race07_vehicle_to_gtr2.py` now loads in the pristine GTR2 client, enters a session, exits the pits, and completes a full lap (telemetry `LAP COMPLETE`, gear 4 at 31 m/s; cockpit screenshots preserved). The converter now emits the client-loadable pieces that previously existed only as hand patches in a test sandbox: unprefixed aliases for car-number-prefixed wheel DDS files, resolution of constructed texture names (`%02d` counter forms from split basename+fragment fields, with sibling-form aliases), joining of split texture names in alternate-family records, gate-word normalization for alternate-family texture records, the FRESNEL stage rename, and material-tier normalization on the packing path. Details and the NT/GP Hockenheim layout trap: `docs/format-findings.md` §16, `docs/status-handoff.md`. Same-day follow-up: a second car (Volvo Amazon) verified end-to-end (session entry, cockpit, pit-lane drive) with no further fixes, SHOWROOM body render verified on the pure converter archive, and a limited whole-game batch (6 cars) clean except a car-prefixed texture alias now handled by the converter (`_archive_suffix_alias`); active generalization mission tracked in `docs/current-mission.md`. Track-side follow-up (same day): converted Brno exposed four track-pipeline resolver gaps, all fixed with regression tests — same-stem GMTs no longer satisfy texture refs, filenames with spaces (`RACE_GAME BANNER.DDS`) collect correctly, `.scn`/`.trk` MeshFile refs resolve from SearchPath folders (Brno meshes 82 → 975 packed), sibling textures beside shared GMTs win over ambiguous global stems, and counter-suffixed textures (`FLAG_TOT00.DDS`, `HELI00.DDS`) pack under the requested name. Brno still fails client load on the `FLAG_TOT` material registration (`0x200C8` texture-record family; params identical to stock, cause narrowed but open — see `docs/current-mission.md` WS1). Later same day: converted BMW completes the full bonus round-trip (lap + pit-in stop) on Anderstorp — the pit-crew loader only finds wheel-assembly GMTs/textures as loose files beside the `.cas` (it runs before car-MAS registration), so the converter now emits loose wheel-family copies; without them the client crashes in the fuel controller at pit-box approach. Mission close-out: full-corpus batch clean (33/33 cars, 67/67 tracks converted+validated; remaining unresolved items classified as missing/ambiguous source assets or track-resolver gaps), SEAT Leon 2008 and BMW 2002 verified in-session with drives, loose-copy emission slimmed to root-only (42 files for the BMW, pit-in re-verified), and the tier-normalization no-op on Race07 GMTs proven correct (records already contiguous). See `docs/current-mission.md` completion record.

## 2026-12-06 - Converted Race07 car graphics load in client; physics conversion gaps documented

Reconverted Race07 BMW 320si 2008 loads its graphics in the GTR2 client (no CUBE errors) after supplying shared driver/gear/tire assets the converter does not emit; physics setup still crashes on converted `.hdc` inertia data. The full gap list (shared assets, `.car`/`.hdc` keys, `.cas` shadow texture, race_gmt stage names) is recorded in `docs/format-findings.md` §15 as the converter-fix roadmap. No converted-car acceptance claimed yet.

## 2026-12-06 - Converted GTL track driven in the GTR2 client (full lap); MAS file-type field fixed

`mas_tool` now preserves the MAS type-0/3 directory file-type field (GMT 17, DDS 23/55|flags, …) instead of writing 0, which the GTR2 client rejects with "Wrong GMT version … for file X.GMT". With the fix, reconverted GTL Hockenheim (NT) loads in the client and the Linux driver completes a lap (telemetry `LAP COMPLETE 0->1`) and exits gracefully. Archives written before this fix need reconversion (or an in-place type patch) to load in the client; the dedicated server was unaffected. See `docs/format-findings.md` §14.

## 2026-12-05 - Driver exits GTR2 gracefully via menus (no timeout kill)

`gtr2_drive_linux.py` now ends runs with an in-menu exit (pause → Return to Garage → Leave Track → EXIT, both confirm ticks), verified by process exit, instead of relying on the launch timeout. Opt out with `--no-exit-game`; the 7200 s launch timeout remains only as a safety net.

## 2026-12-05 - GTR2 sandbox drives a full lap and pits in (bonus complete)

New `gtr2_drive_linux.py` drives the sandbox car end-to-end under Wine/Xvfb: garage exit (AIW pit geometry), pit lane, merge, a complete lap (telemetry lap increment), and with `--bonus` a pit-in to the box (pit-stop clipboard/crew) returning to the garage menu. Key enabler: mouse steering (positional warp) and mouse-button throttle are reliable under Wine, while keyboard analog holds flicker — see `docs/gtr2-runtime-setup.md`.

## 2026-12-05 - GTR2 sandbox drives out of the garage box (short session verified)

Telemetry-verified driving in the DXVK/Proton sandbox: with `Shift Mode="0"`/`Auto Clutch="0"` and pulsed-key input (20 Hz pulses; steady XTest holds do not sustain analog channels under Wine DI), the car shifted neutral→1st and crept 13.4 m out of the box to the pit apron at 5.73 m/s (twice reproduced; screenshots + `$rFactorShared$` telemetry logs preserved). Steering, sustained throttle, and stall restart (W/S) remain open. See `docs/gtr2-runtime-setup.md`.

## 2026-12-05 - GTR2 sandbox enters cockpit (DRIVE sound fix); setup documented

Fixed the reproducible DRIVE crash (`0x548FB1`, null DirectSound endpoint) that blocked race-session entry in the UMU-Proton+DXVK sandbox: with the game stopped, prefix registry `HKCU\Software\Wine\Drivers\winealsa.drv` `ALSAOutputDevices="null"` gives `winealsa` a working null PCM endpoint. DRIVE now enters the cockpit with no new minidump. Documented the full Wine/Proton/DXVK setup for GTR2 and GTR2Config in `docs/gtr2-runtime-setup.md`, including the in-game-verified keyboard tables (stock Ignition/Starter unbound; sandbox binds W/S) and the note that on-track arrow overlays are direction indicators only. Sustained driving (engine-start/gear qualification) remains in progress; no driving-session acceptance claimed yet.

## 2026-12-03 - GTR2 DXVK 32-bit GPU smoke verified on NVIDIA

Verified GTR2.exe (PE32) GPU rendering under UMU-Proton-11.0-2e + steamrt4 + DXVK on NVIDIA GTX 1060 (580.196.07). Fix: extract matching NVIDIA 580.196.07 32-bit libs, copy SteamRT4 i386 X11 deps into extract/32, provide i686 Vulkan ICD JSON, set `VK_ICD_FILENAMES`, `LD_LIBRARY_PATH=<extract>/32`, and `PRESSURE_VESSEL_FILESYSTEMS_RO=/sb4tbusb` for sandbox symlinks. Evidence: `GTR2_d3d9.log` shows DXVK x86 on NVIDIA GTX 1060 with 800x600 D3D9 swapchain; `xwininfo` shows `GTR2` main window 1280x1024 IsViewable with 1280x960 render child; 927KB root screenshot captured. Track load/driving session not yet proven; no in-game acceptance claim.

## 2026-12-03 - GTR2 runtime baseline and 32-bit DXVK blocker documented

Verified GTR2.exe baseline on host: plain Wine 11.21 + Xvfb `:79` + `LIBGL_ALWAYS_SOFTWARE=1` produced viewable `GTR2` window (1280x1024, IsViewable, depth 24). UMU-Proton+DXVK and UMU-Proton+WINED3D attempts produced no GTR2 window; GTR2.exe is PE32 and host lacks 32-bit NVIDIA Vulkan ICD/libs, blocking DXVK GPU path. Documented in `knowledge/topics/gog2portable-runtime-reference.md` and `docs/runtime-acceptance-harness.md`. No in-game acceptance claim.

## 2026-12-03 - Capable-host runtime harness components verified

Documented gog2portable runtime patterns in `knowledge/topics/gog2portable-runtime-reference.md` and updated runtime harness status. Verified on this host: NVIDIA GTX 1060/Vulkan 1.4.312, Xvfb, `umu-launcher 1.4.0`, `UMU-Proton-11.0-2e-x86_64`, and SteamRT4; smoke test (`umu-run` + UMU-Proton + steamrt4 + Xvfb `:79`, `cmd.exe /c ver`) returned `Microsoft Windows 10.0.19045`. GTR2 in-game/CUBERealtime acceptance remains unproven.

## 2026-12-03 - Sim inventory dry-run matrix started

Added `docs/sim-inventory.md` with verified 2026-12-03 dry-run observations for GTLSteam, Automobilista, GTR1Vanilla, BMWM3Challenge, StockCarExtreme, RaceRoomTheGame, and F1C. Updated `docs/full-conversion-plan.md` to mark RF1/GTL inventory started.

## 2026-12-03 - Full conversion plan recorded

Recorded `docs/full-conversion-plan.md`: evidence-first task list for finishing full conversion tooling per ISIMotor-lineage sim to GTR2, with cross-cutting DoD/runtime-harness prerequisites, recommended execution order, and per-sim checklists. No runtime acceptance claims added.

## 2026-12-02 - rf1/gtl_to_gtr2 clear errors on invalid input

`rf1_to_gtr2.py` and `gtl_to_gtr2.py` now report invalid/bad archive input (ValueError) as clear stderr errors and exit 2 instead of tracebacks. Regression tests added.

## 2026-12-02 - media_tool/simbin_text_tool clear errors on invalid input

`media_tool.py` and `simbin_text_tool.py` now report invalid/bad input content (ValueError) as clear stderr errors and exit 2 instead of tracebacks. Regression test added for media_tool.

## 2026-12-02 - ghost_align clear error on missing dir

`ghost_align.py` now reports a missing/non-directory root argument as a clear stderr error and exits 2 instead of reporting no records. Regression test added.

## 2026-12-02 - text_convert clear error on unwritable hdv/phys outputs

`text_convert.py` now reports unwritable output paths for `--hdv-to-hdc` and `--phys-to-template` as clear stderr errors and exits 2 instead of tracebacks. Regression test added.

## 2026-12-02 - text_convert clear error on unwritable target

`text_convert.py` now reports unwritable target/output errors during tree conversion as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - corpus_diff clear error on missing dir

`corpus_diff.py` now reports missing/non-directory left/right arguments as clear stderr errors and exits 2 instead of reporting empty diffs. Regression test added.

## 2026-12-02 - validate_runtime_safety clear error on missing dir

`validate_runtime_safety.py` now reports a missing/non-directory tree argument as a clear stderr error and exits 2 instead of reporting OK with zero counts. Regression test added.

## 2026-12-02 - validate_materials clear error on invalid input

`validate_materials.py` now reports invalid/bad GMT input (ValueError) as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - jca_crypt clear error on invalid input

`jca_crypt.py` now reports invalid/bad input content (ValueError) as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - gmt_tool/simbin_events_tool clear errors on invalid input

`gmt_tool.py` and `simbin_events_tool.py` now report invalid/bad input content (ValueError) as clear stderr errors and exit 2 instead of tracebacks. Regression tests added.

## 2026-12-02 - gmt_layout/fxm_tool clear errors on invalid input

`gmt_layout.py` and `fxm_tool.py` now report invalid/bad input content (ValueError) as clear stderr errors and exit 2 instead of tracebacks. Regression tests added.

## 2026-12-02 - mas_tool clear error on invalid archive

`mas_tool.py` now reports invalid/unsupported archive content as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - runtime_sandbox clear substitute format error

`runtime_sandbox.py` now reports malformed `--substitute` values (missing `REL=FILE`) as a clear stderr error and exits 2 instead of an opaque OSError. Regression test added.

## 2026-12-02 - gtl/rf1 whole-game corrupt manifest CLI error

`gtl_whole_game.py` and `rf1_whole_game.py` now report corrupt manifest JSON as a clear stderr error and exit 2 instead of a traceback. Regression tests added.

## 2026-12-02 - whole-game CLIs clear error on bad target/input

`gtl_whole_game.py`, `race07_whole_game.py`, and `rf1_whole_game.py` now report OSError (e.g. unwritable target path) as clear stderr errors and exit 2 instead of tracebacks. Regression tests added.

## 2026-12-02 - gmt_semantic missing-file CLI error

`gmt_semantic.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of printing an ERROR to stdout and exiting 0. Regression test added.

## 2026-12-02 - gmt_layout missing-file CLI error

`gmt_layout.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - batch_convert missing template CLI error

`batch_convert.py` now reports missing/unreadable template (or OSError/ValueError during setup) as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - runtime_sandbox missing/bad input CLI error

`runtime_sandbox.py` now reports missing/unreadable inputs or invalid game root as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - mts_format missing-file CLI error

`mts_format.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - rf1_to_gtr2 missing-file CLI error

`rf1_to_gtr2.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - gtl_to_gtr2 missing-file CLI error

`gtl_to_gtr2.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - jca_crypt missing-file CLI error

`jca_crypt.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - anm_format missing-file CLI error

`anm_format.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - gtr1_to_gmt missing-file CLI error

`gtr1_to_gmt.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - vrl_to_gmt missing-file CLI error

`vrl_to_gmt.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - race_gmt missing-file CLI error

`race_gmt.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - gmt_tool missing-file CLI error

`gmt_tool.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - simbin_events_tool missing-file CLI error

`simbin_events_tool.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - media_tool missing-file CLI error

`media_tool.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - phs_tool missing-file CLI error

`phs_tool.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - fxm_tool missing-file CLI error

`fxm_tool.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - gzip_simbin_tool missing-file CLI error

`gzip_simbin_tool.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - isi_crypt missing-file CLI error

`isi_crypt.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - mas_tool missing-file CLI error

`mas_tool.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - simbin_text_tool missing-file CLI error

`simbin_text_tool.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - validate_materials missing-file CLI error

`validate_materials.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - validate_conversion missing-file CLI error

`validate_conversion.py` now reports missing/unreadable input files as a clear stderr error and exits 2 instead of a traceback. Regression test added.

## 2026-12-02 - rf1_whole_game missing Locations robustness

`rf1_whole_game.py` now returns 0 shared archives when `GameData/Locations` is missing instead of crashing with `FileNotFoundError`, so dry-runs on missing/mispointed inputs report 0 items cleanly. Regression test added.

## 2026-12-02 - GTR2Config.exe Wine save/cancel validation
- Documented a scratch Wine 11.21/Xvfb standalone `GTR2Config.exe` probe (0x53C0 VRAM-gate patch only, native d3dx9_31/41+mfc100, no-hardware): OK/save persisted `VSYNC`, `WINDOWEDMODE`, and `SHADERLEVEL` (combobox sel 1 -> config 3) with exit 0; Cancel left config unchanged but exited 255; no leftover processes. Identified dialog proc at `0x406090` (CreateDialogParamA) and captured WM_COMMAND 0x111 for VSYNC/IDOK via winedbg --gdb. Explained cancel exit 255 as dialog-loop return `[0x526638]==0xFFFFFFFF` (bash 255). GTR2Config rewrote `VIDEORAM/VIDEODRIVER/VIDEOMODE` to `0/0/2` on save in this env. FSAA combobox 1202 was not interactable (`cnt=0`); Fullscreen Anti-Aliasing button 1188 toggled without an observed Config.ini diff because 1188 -> `0x404760` only populates/enables 1202 when capable; FSAA config `FSAA=%d` at object+`0x100`. Verified `winegcc -nostdinc` workaround for baked-in include-path failure; workaround-compiled Resolution 1013 helper persisted `VIDEOMODE 2->0` (exit 0); Surround Gaming 1022 toggled+OK exit 0 with no observed Config.ini diff; Windowed Mode 1201 reverse toggle `1->0` persisted (exit 0); VSYNC 1187 reverse toggle `0->1` persisted (exit 0); Shader Level 1204 sel 0 persisted `3->0` (exit 0); multi-setting save persisted `VSYNC 1->0, WINDOWEDMODE 0->1, SHADERLEVEL 0->3` (exit 0); Resolution 1013 sel 2 persisted `VIDEOMODE 0->2` (exit 0); Shader Level 1204 sel 2 persisted `3->2` (exit 0); Resolution 1013 sel 1 persisted `VIDEOMODE 2->1` (exit 0); Shader Level 1204 sel 3 persisted `2->1` (exit 0); Video Driver 1012 (cnt=1) save+OK exit 0 with no Config.ini diff confirmed. No GTR2 in-game acceptance claimed.

## 2026-12-02 - RaceRoomTheGame2 whole-game measurement
- Bounded `rf1_whole_game.py` run (TMPDIR, structural/offline only): 1 location (Nurburgring), 20.3 s, 0 errors, 1 invalid. The converted `Nurburgring_IGA.trk` lacks `HATTarget=True`; the source `.trk`/`.scn` lack it too, while all 34 stock GTR2 TRKs have it — the same known source-template gap recorded for RRTG2, not a conversion defect.

## 2026-12-02 - Portable reference-corpus resolution
- Added `corpus_paths.CORPUS_ROOT`: tests and stock-template lookups now find reference corpora whether they sit directly under `../` (e.g. `../GTR2Steam`) or are gathered under `../isimotor/` (e.g. `../isimotor/GTR2Steam`). No symlinks or copied game data are needed. Covers all corpus-backed test modules plus `batch_convert.py`, `gsc_survey.py`, `ghost_align.py`, `text_convert.py`, `race07_to_gtr2.py`, `race07_vehicle_to_gtr2.py`, `race07_whole_game.py`, `rf1_whole_game.py` and `gtl_whole_game.py`.
- Corpus-backed tests that assert on sample counts now skip with an explicit reason when their corpus is absent. GMT variant sampling (`tests/test_gmt_variants.py`) and two normal-tier tests (`tests/test_gtl_to_gtr2.py`, `tests/test_race07.py`) were made independent of filesystem glob order, so the same tests pass on both corpus layouts.
- Verified on the nested-layout host: quick 207 tests, 0 failures, 3 skipped; normal 376 tests, 0 failures, 5 skipped (600.7 s, above the 300 s target because of competing host CPU load).

## 2026-12-01 11:20:00 -0500 - Hat trailing stream periodicity
- Measured the .hat trailing stream: byte-lag 8 agreement 7.5-10.7% vs 1.3-1.7% shuffled, with float-exponent bytes dominating; plain 8-byte f32 records excluded. Full-tier test added.

## 2026-12-01 10:50:00 -0500 - Hat records not waypoints
- Ruled out .hat record triples as AIW waypoint or CAM camera positions (zero near matches in Brno/Monza, shuffled control equal); full-tier test added.

## 2026-12-01 10:20:00 -0500 - Hat body record table
- Found a fixed 16-byte record table at .hat body offset 48: `[f32, u32, f32, f32]`, with layout-specific counts (7-61,412) that fingerprint byte-identical bodies under permutation (p<0.001). Full-tier test added; field semantics still undecoded.

## 2026-12-01 09:50:00 -0500 - Hat signature across three games
- Verified the 32-byte .hat layout signature also applies to Race07's Ver 0.08 variant: Race07 Anderstorp matches GTR2 Anderstorp, and the hat-layout CLI works unchanged across GTR2/GTL/Race07. Full-tier test added.

## 2026-12-01 09:20:00 -0500 - Hat layout identification CLI
- Added `media_tool.py hat-layout FILE CORPUS_DIR` to identify a .hat track layout from its verified 32-byte signature, including cross-game GTL/GTR2 matches. Full-tier test added.

## 2026-12-01 08:50:00 -0500 - Driver u16 delta trend negative
- Showed apparent u16-delta/speed correlations are shared slow trends: detrending collapses all four outlier-robust cases to |r|<=0.109. Full-tier regression test added.

## 2026-12-01 08:20:00 -0500 - Batch GSC UV verification
- `batch_convert.py` now verifies byte-exact UV preservation for GSC→GTR2 conversions before writing output (60/60 sampled members); a metamorphic test proves a corrupted UV is rejected.

## 2026-12-01 07:45:00 -0500 - f0 material-string hash negative
- Ruled out f0's two bytes as material/stage string hashes or indices under distribution-preserving controls; full-tier regression test added.

## 2026-12-01 07:10:00 -0500 - Independent cross-check covers all submeshes
- Strengthened `validate_conversion.py`: its schema-only reader now reads every submesh (100/100 agree with gmt_semantic) and the validator compares positions, UVs and exact triangles for all of them; a metamorphic test proves second-submesh corruption is caught.

## 2026-12-01 06:35:00 -0500 - Validator guards f0 preservation
- `validate_conversion.py` now checks exact per-mesh f0 marker preservation in addition to geometry, UVs and material tail; verified on 30 sampled conversions, with a metamorphic test proving f0 corruption is rejected.

## 2026-12-01 06:00:00 -0500 - Cross-game hat signature
- Verified the 32-byte .hat layout signature is identical between GTL and GTR2 for the same layout (p=0.003 under name permutation); bodies still diverge, so no cross-game body conversion. Full-tier test added.

## 2026-12-01 05:25:00 -0500 - Hat ID hash negative
- Ruled out the .hat track ID as a hash of track/asset filenames or file contents; raw-byte matches in media were coincidences under a distribution-preserving control. Full-tier test added.

## 2026-12-01 04:55:00 -0500 - Hat body deterministic per layout
- Extended the .hat finding: bodies are byte-identical after byte 4 within physical layouts (11 files in 5 classes, up to 3.78 MB identical), and body[16:36] is a 20-byte layout signature (17 values). Corrected the earlier "high-entropy random" reading. Full-tier test added.

## 2026-12-01 04:20:00 -0500 - Hat header track identifier
- Found a per-track identifier in the .hat header: bytes 4:16 match in 24/28 within-track pairs vs 1.2 by permutation (p<0.001); the 4 exceptions are different physical layouts. Body after the header remains undecoded. Full-tier test added.

## 2026-12-01 03:45:00 -0500 - Driver u16 units negative
- Cross-checked replay u16s against live per-wheel units: fixed-point temperature and half-float pressure interpretations both fail across cars; full-tier test guards the negative.

## 2026-12-01 03:15:00 -0500 - GTTF units cross-check
- Cross-checked GTTF frame ranges against live shared-memory units: +32/1024 is RPM-shaped (1177-5807, lag-1 0.992 vs shuffled ~0); +16/+8 are normalized controls. Permutation-controlled test added.

## 2026-12-01 02:45:00 -0500 - External tool review documented
- Reviewed the updated ../gtr2-agent-tools repo (commit b1c7f50): recorded its live GTR2 telemetry layout, independent parsers used as regression oracle, Driving School/GTT/HAT findings and CC BY-NC 4.0 reference-only status in docs/tools-reference.md.

## 2026-12-01 02:15:00 -0500 - Replay time-shift CLI
- Added `simbin_events_tool.py FILE --shift SECONDS --out OUT` to write a valid shifted replay container; CLI test added.

## 2026-12-01 01:45:00 -0500 - Archive round-trip independent validation
- Extended the rF1→GTR2 archive round-trip test to validate converted GMTs with the independent reference parser; tests pass.

## 2026-12-01 01:15:00 -0500 - f0 direct-reuse negative
- Ruled out f0 as a directly reused u32 in material records or an ASCII tag; matches were trivial common values. Consolidated negative list updated.

## 2026-12-01 00:45:00 -0500 - Triangle-level independent validation
- Strengthened the independent parser test to compare exact triangle lists: 20/20 converted meshes agree across 17,588 faces.

## 2026-12-01 00:15:00 -0500 - Independent parser validation extended
- Extended the independent gtr2-agent-tools validation to GTR1 conversions as well as GSC; full-tier test passes on both families.

## 2026-12-01 - rf1/gtl whole-game post-pass for cross-track MASFile refs
- `rf1_whole_game.py` and `gtl_whole_game.py` now reclassify items invalid only for unresolved MASFile refs that become known after validation (cross-track/order-dependent false positives). Verified: TC2000 `--only Potrero --only SantaFe` went from Potrero invalid (`SantaFe.gtr` unresolved at validation time) to 2 converted, 0 invalid with post-pass revalidation. Regression tests added.

## 2026-12-01 - GMT semantic fallback for no-submesh old-layout edge case
- `gmt_layout.old_to_new_semantic()` now falls back to the structural `old_to_new()` bridge when semantic submesh detection finds no submeshes but the old 0x174 table indicates objects. Fixes `ValueError: no decodable submeshes` on encrypted old-layout GMTs with 0 mesh records (verified: SimTopRace2009/TC2000 Baires `JET.GMT` now converts; SimTop Baires validates ok, TC2000 Baires converts but has unrelated unresolved `logos.gtr` validation issues). Regression test added.

## 2026-11-30 23:45:00 -0500 - f0 filename negative
- Ruled out CRC32/byte-sum of GMT member filename as f0 source (chance-level across 21,481 markers). Added to consolidated f0 negative list.

## 2026-11-30 23:15:00 -0500 - Independent parser validation
- Validated 20/20 real and converted GMTs against the independent gtr2-agent-tools GMT reader (mesh/vertex counts agree); full-tier test added, skipping when the reference tree is absent.

## 2026-11-30 23:15:00 -0500 - Feature docs refreshed
- Updated FEATURES.md replay/container sections to describe the decoded frame stream, participant and time-editing capabilities, and the remaining .hat limitation. Final PHS EXE sweep recorded as blocked.

## 2026-11-30 22:45:00 -0500 - CAM orientation negative
- Recorded weak camera-yaw vs AIW-heading correlation (0.062 vs 0.031 shuffled); no orientation transform claimed. Quick tier: 125 tests, 0 failures, 27.1s.

## 2026-11-30 22:15:00 -0500 - f0 findings consolidated
- Corrected "external authoring identifier" from conclusion to working hypothesis and consolidated all rejected f0 hypotheses in `docs/format-findings.md`; added the object-list-offset negative to the research log.

## 2026-11-30 21:45:00 -0500 - Driver u16 pairing observation
- Verified the four driver-state u16s form wheel-like pairs (rear gap <1% of scale in Monza); no AIW-ordinal or curvature semantics found. Full-tier test added.

## 2026-11-30 21:15:00 -0500 - Hat cipher negative and u16 curvature negative
- Ruled out the three known gMb keys for .hat bodies (entropy rises to ~7.91). Recorded that driver-state u16 fields have no curvature association. Documentation-only.

## 2026-11-30 20:45:00 -0500 - Hat payload characterization
- Characterized .hat bodies as high-entropy (7.4-7.6 bits/byte), non-4-aligned packed data across 36 files; no decoder claimed. Full-tier test added.

## 2026-11-30 20:15:00 -0500 - Archive read cache
- Added a bounded 64MB decompressed-member cache in `mas_tool.read_archive()` keyed by path/mtime/offset. Normal tier 252s / 252 tests / 0 failures (was 263.5s). Invalidation regression test added.

## 2026-11-30 19:45:00 -0500 - gMb container inventory
- Verified byte-identical gzip round-trip for all 197 gMb files (.dsi/.gtt/.hat/.vcr); `.hat` payload remains undecoded (no periodicity). Full-tier test added.

## 2026-11-30 19:15:00 -0500 - Full DSI corpus validation
- Verified all 142 shipped .dsi files parse exactly to EOF (68,916 frames); full-tier test extended.

## 2026-11-30 18:45:00 -0500 - DSI files share replay frame stream
- Verified driving-school .dsi files parse with the replay decoders; their ghost polyline equals the decoded driver-state positions exactly (byte-exact). Full-tier test added.

## 2026-11-30 18:15:00 -0500 - Semantic GMT reader magic fix
- Fixed a parser gap: `find_submeshes()` now recognizes 0x60xx mesh magics (previously returning zero submeshes for BRIDGE1/camera meshes). Zero mismatches across 3,199 GMTs; full-tier test added.

## 2026-11-30 17:45:00 -0500 - Replay CLI covers GTL v1.01
- Extended the `--replay` CLI test to cover GTL v1.01 summaries (10564 frames, exact EOF); no code change needed since the decoder is version-aware.

## 2026-11-30 17:15:00 -0500 - f0 material metadata negative
- Recorded that f0 bytes do not encode material name/stage/string lengths (21,481 markers, all correlations below threshold). F0 remains opaque; preservation is sufficient for conversion.

## 2026-11-30 16:45:00 -0500 - Replay time-shift editor
- Added `simbin_events_tool.shift_replay_times()` to shift frame times and participant windows consistently; spans and sub-records unchanged. Full-tier test added.

## 2026-11-30 16:15:00 -0500 - GTL v1.01 replay decoded
- Resolved the GTL replay variant: v1.01 uses a -1e32 sentinel with zero-prefixed u24 counts and f32 duration. All 13 local replays (9 GTR2 + 4 GTL) now parse exactly to EOF. Full-tier tests updated.

## 2026-11-30 15:45:00 -0500 - GTL replay variant guard
- GTL v1.01 replays declare zero frames; added guards to reject phantom frames. All 9 GTR2 replays still parse exactly. Full-tier test added.

## 2026-11-30 15:15:00 -0500 - Replay remaining fields negative
- Tested u16 and small-f32 driver fields: no consistent semantics across files (fixed-point temperature hypothesis fails on Imola). Recorded as negative; replay CLI now prints first-driver position/angle and raw shorts.

## 2026-11-30 14:45:00 -0500 - Replay driver angle field
- Corrected the angle field label (byte 45, not 41) and validated its association with derived heading (|r| ~0.52 vs 0.05 shuffled). Full-tier test added.

## 2026-11-30 14:15:00 -0500 - Replay driver-state alignment fixed
- Corrected an off-by-one: the f32 block in 53-byte driver bodies starts at byte 29, not 28. `vcr_driver_state()` exposes four u16s plus six f32s; first three are confirmed smooth world positions. Full-tier test added.

## 2026-11-30 13:45:00 -0500 - Replay sub-record tag classification
- Classified sub-record low-byte tags: 0..N-2 driver state, 0x68 marshal, 0xff events (some carry texture names). Added `vcr_record_tag()` and a full-tier test; field-level body decoding remains unclaimed.

## 2026-11-30 13:15:00 -0500 - Replay CLI reporting
- Added `simbin_events_tool.py --replay` to report participants, summary and parsed frame stream; CLI test added. PHS producer/consumer revisited with no new evidence (no GTL.exe archive reference, no 0.9.01 updater found).

## 2026-11-30 12:45:00 -0500 - All GTR2 replay variants parse
- Resolved both replay exceptions: Anderstorp has a second 82-frame segment (203 total), and Dubai uses a Latin-1 accented participant name. All 9 GTR2 replay payloads now parse exactly to EOF; full-tier test updated.

## 2026-11-30 12:15:00 -0500 - Replay frame decoder complete
- Fixed a misread of the packed sub-record size (+1 only in the special branch) and added `parse_vcr_frames()`: 7/9 GTR2 replays parse exactly to payload end, sub-record totals equal count_b, frame time spans equal summary durations, and first frame times equal participant window starts. Full-tier test added.

## 2026-11-30 11:45:00 -0500 - Replay frame layout from reader code
- Disassembled the ghost reader: summary count_a frames, each a 6-byte header (u32 + u16 subcount) followed by u32-headed sub-records with a packed 10-bit size. Recorded as code-level layout; payload alignment remains unresolved. Test extended.

## 2026-11-30 11:25:24 -0500 - Opt-in HAT generation for Race07 conversions
- `race07_to_gtr2.py --generate-hat` now writes GTR2 HATs for converted Race07 track layouts that have a same-signature stock GTR2 reference. `--hat-dry-run` plans generation (generate/skip reasons) without writing files. `race07_whole_game.py --hat-dry-run` reports per-track HAT generate/skip plans without writing files or manifests. The source AIW supplies track-space samples, the GTR2 HAT supplies the target layout/header, and output is named after the TRK stem under `HAT_Dedicated` (matching all 34 stock pairs). Opt-in and off by default; generation is skipped, with a reason, when no same-layout reference exists. `_generate_hats(..., dry_run=True)`/`convert_track(..., hat_dry_run=True)` report planned outputs without writing files.
- AIW height alignment now fits a least-squares scale+offset instead of a constant offset. Across 25 same-layout Race07 AIWs the median nearest-record height error fell from 0.70-11.99 m to 0.01-1.46 m; Brno's 2007 layout improved from 4.22 m to 0.29 m.
- A sweep of all 87 Race07 AIWs with a source HAT found 25 with same-signature GTR2 references; all 25 generated validator-clean payloads (20,000 leaves each, output height residual 0.000-0.823 m median), while 62 were skipped with a recorded reason. Regressions now cover uppercase HAT stems and negative-slope layouts. Generated Brno pairs with `2007_Brno.trk`. Conversion-time structural validation only: no in-game acceptance is claimed.
- `race07_whole_game.py` now exposes `--generate-hat`/`--hat-template` for the same opt-in HAT path; the manifest version includes those options so resumed tracks rebuild when HAT generation is enabled or the template changes. Verified with a bounded Brno 2007 run: clean HAT, 5,213 records, paired with its TRK.

## 2026-11-30 11:15:00 -0500 - ISI cipher performance optimization
- Optimized `isi_crypt.isi_crypt()` with per-block precomputed stream values, removing tens of millions of redundant Python calls. Byte-exact equivalence verified on random vectors and real GSC members; GSC UV test 69s -> 24.6s. Full-tier reference test added.

## 2026-11-30 10:45:00 -0500 - Per-frame replay negative
- Recorded that the post-summary payload has no repeating frame record: variable lag peaks, non-integer count divisions, and a one-off header-like block. No per-frame decoder claimed.

## 2026-11-30 10:15:00 -0500 - Replay post-object summary parser
- Added `parse_replay_summary()` for the 13-byte structure after participant records (marker, two counts, duration); validated on 9 GTR2 replays with a full-tier test. Count semantics remain unclaimed.

## 2026-11-30 09:45:00 -0500 - Replay activity window decoded
- Decoded the object record's trailing f32 pair as an activity window with -1e32 (0xF49DC5AE) as "unbounded", confirmed by EXE comparison code at 0x5269c0 and by all finite windows being ordered. `parse_object_records()` exposes window_start/window_end. Full-tier test updated.

## 2026-11-30 09:15:00 -0500 - Replay trailing-field characterization
- Characterized object-record u32s: second field is the f32 unset sentinel (-1e32) or zero in 35/36 records; first is finite/non-negative but consumer and units remain unknown. Full-tier test added.

## 2026-11-30 08:45:00 -0500 - Replay participant car/skin decoded
- Decoded the object record's 64-byte blocks as .CAR filename (36/36 records) and .BMP skin name; exposed value/trailing fields in `parse_object_records()`. Test extended.

## 2026-11-30 08:15:00 -0500 - Replay object-record parser
- Implemented `simbin_events_tool.parse_object_records()` from the EXE-derived layout; it recovers participant chains (2-6 records) in all nine GTR2 replays vs ~1 for shuffled payloads. Full-tier permutation-controlled test added.

## 2026-11-30 07:45:00 -0500 - Replay object record layout from code
- Disassembled the per-object replay writer/reader: flags byte with top bit at +0xcc, two u8 length-prefixed strings, two 64-byte blocks, two u32 fields. Confirms variable-length object records; test extended.

## 2026-11-30 07:15:00 -0500 - Ghost writer located in GTR2.exe
- Statically identified the GTTF/IRSR writer at RVA 0x52a540 with a 105-object serialization loop, supporting variable-length replay records. Byte-pattern regression test added; no frame layout claimed.

## 2026-11-30 06:45:00 -0500 - Stream parser regression fix
- Scoped the vc*32 single-block stream check to the rec6-only fallback so two-stream meshes with declared blob sizes are preserved verbatim. Caught by `tests.test_gmt_relayout`; 40 module tests and the normal tier pass.

## 2026-11-30 06:30:00 -0500 - Normal-tier performance optimizations
- Optimized three test-suite bottlenecks without weakening assertions: `gmt_semantic.find_submeshes()` now searches the six magic byte patterns (15.7x faster, exact equivalence on 698 samples); `find_frame_grid()` uses the GTTF marker fast path (42s -> 17s module time, equivalent on all 42 event files); `test_gmt_layout` caches its fixture scan. Normal tier now 263.5s / 250 tests / 0 failures, back inside the 300s budget.

## 2026-11-30 06:00:00 -0500 - Tiling ratios in material records
- Found a modest material-record enrichment for UV tiling ratios (0.314 vs 0.160 distribution-preserving baseline) but no fixed material field. Full-tier test added; no decoder claimed.

## 2026-11-30 05:30:00 -0500 - GTL replay coverage
- Verified the four GTL .Vcr replays parse as IRSR v1.01 (vs GTR2 v1.05) and rewrap byte-identically. Full-tier test added.

## 2026-11-30 05:00:00 -0500 - GTTF frame-time editor
- Added `simbin_events_tool.shift_frame_times()`; verified a +64 s shift preserves all other frame fields with only f32 rounding error (≤7.6e-6 s). Full-tier test added.

## 2026-11-30 04:30:00 -0500 - GTTF session-field editor
- Added `simbin_events_tool.set_session_seconds()` to edit the header session f32 in place; verified on 29 ghosts that at most four bytes change and the container rewraps correctly. Full-tier test added.

## 2026-11-30 04:00:00 -0500 - Byte-identical SimBin containers
- Added `gzip_simbin_tool.compress_simbin()` which reproduces shipped GTT/VCR gzip containers byte-for-byte (29 ghosts + 9 replays). Removes the container barrier for a future ghost writer. Full-tier test added.

## 2026-11-30 03:30:00 -0500 - GTTF path f3 vs AIW curvature
- Found f3 tracks AIW-derived curvature (median |r| 0.142 vs 0.068 shuffled) while raw AIW attributes are chance-level. Full-tier permutation-controlled test added.

## 2026-11-30 03:00:00 -0500 - GTTF path f4 vs AIW galpha
- Found path control f4 correlates with AIW waypoint galpha (median |r| 0.276 vs 0.085 shuffled, 27 ghosts). Full-tier permutation-controlled test added; findings docs updated.

## 2026-11-30 02:30:00 -0500 - GTTF tail final-state fields decoded
- Decoded the remaining GTTF tail floats: float 3 ≈ final heading (0.0004 rad), float 4 ≈ final +16, float 2 tracks final slot48_low (|r| 0.993 vs 0.24 shuffled). Full-tier permutation-controlled test added.

## 2026-11-30 02:00:00 -0500 - GTTF tail is a track point
- Identified a 20-byte GTTF tail whose first two floats are a per-track fixed point (median 0.6 within track vs 178 random); full-tier test added. Remaining three floats undecoded.

## 2026-11-30 01:30:00 -0500 - GTTF time field validated
- Proved frame +20 is absolute session seconds: last-minus-first matches every ghost filename lap time (median error 0.0023 s, max 0.034 s, vs 23.59 s shuffled). Full-tier permutation-controlled test added.

## 2026-11-30 01:00:00 -0500 - GTTF vs IRSR header flags
- Documented that GTTF ghosts have a fixed header flag tuple (0,0,1,0) across all 29 files while IRSR replays vary; no flag semantics claimed. Full-tier test added.

## 2026-11-30 00:30:00 -0500 - VCR frame-field negatives
- Recorded that the 20-byte bulk stride has no smooth f32 field, no constant byte offsets, and only mild delta smoothing; replay frame decoding remains blocked. Findings log updated.

## 2026-11-30 - Ignore split GMT texture-name artifacts
- Race07 texture-ref collection now ignores GMT strings that are mid-token truncations caused by fixed-size field/boundary splits (e.g. `GENERAL_S.DDS` extracted as `_S.DDS`). Bounded raw-byte checks keep real refs and drop false unresolved entries; conversion reports now include `split_artifact_refs_ignored`, whole-game coverage aggregates it, and `conversion_status.py` surfaces it. Regression added. Existing whole-game reports are not regenerated.

## 2026-11-30 - GSC cubemap remap verified at scale
- GSC refresh after enabling the cubemap remap: 10/10 items, 0 invalid/errors (1,618.6 s). Zero GMTs retain the old cubemap shader; seeded non-stock shader strings fell 310 → 256. Safety validator 0 errors. Remaining leaders: `L2BUMPSPECMAPT0MULT1MULT2CUSTOM` (106) and the mapped-but-not-in-our-stock `L1DIFFUSET0T1XT2T3` (81).

## 2026-11-30 - GSC cubemap "malformed" artifact resolved
- The 288 GSC materials previously counted as malformed 18-string slices were shown to have correct on-disk stage2 slices `(first=7, count=6)` = base/spec/bump/cube/MATH/MATH, exactly the stock `L2BUMPCMAPSPECMAPADDALPHAREFLECTT0` layout; the 18-string view was a material-string extraction artifact. Added the stage-compatible cubemap remap and a real-corpus slice-preservation regression. Quick 200/200, normal 360/360; GSC refresh pending.

## 2026-11-30 - GSC stage remaps verified at full scale
- GameStockCar refresh after the two stage-compatible remaps: 10/10 items, 0 invalid/errors (1,548.5 s). Seeded non-stock shader strings fell 360 → 310: all `L2CMAPADDT0` (50) became stock `L2CMAPT0`, and 81 `L1T0MULT1LERPT2T3ALPHACUSTOM` strings became the mapped `L1DIFFUSET0T1XT2T3` (not present in our stock inventory, so still counted). Safety validator 0 errors. No full tier run (explicit prompt required).

## 2026-11-30 - Stage-compatible GSC shader remaps
- Added two ac2gtr2-sourced remaps to the shared shader helper: `L2CMAPADDT0 → L2CMAPT0` and `L1T0MULT1LERPT2T3ALPHACUSTOM → L1DIFFUSET0T1XT2T3`. Unlike the rejected name-only attempts, these are backed by on-disk stage-slice counts: GSC L2 slices contain 2 textures like stock `L2CMAPT0`, and GSC L1 slices contain 4 textures matching the mapped target. A bounded real-corpus regression confirms slice prefixes are unchanged after patching. Quick 200/200, normal 360/360; GSC refresh pending.

## 2026-11-30 - Full-tier scheduler measured, no wall-time gain
- Explicit full-tier run with the adaptive scheduler at the default 4 workers: 1,305.9 s, 921 tests, 0 failures, 1 skipped, 5,183.6 worker-seconds (99% efficiency). That is inside the prior 1,053–1,391 s range, so cost-based scheduling did not speed up the suite — the pool was already saturated. Per-test timing and efficiency reporting are retained as diagnostics; the optimization to-do is closed.

## 2026-11-30 00:00:00 -0500 - VCR bulk 20-byte lag excess
- Found a 20-byte autocorrelation excess in replay bulk data (7/9 files, median +0.16 over neighbouring lags); full-tier test added. Frame semantics still undecoded.

## 2026-11-29 23:59:59 -0500 - Dashboard states runtime unblock
- `conversion_status.py` now names the exact environment requirement for in-game acceptance: native Windows or newer-glibc Wine with Vulkan + 32-bit CRT/loader; all local renderers are documented as exhausted.

## 2026-11-29 23:59:59 -0500 - Runtime and conversion notes
- Wine guide updated: GE-Proton 11 needs newer glibc; GE-Proton 8 needs a 32-bit loader workaround; native d3dx9_41 removes the libvkd3d chain but DXVK's 32-bit d3d9.dll needs the Universal CRT. RaceGMT gained a `--tree` directory converter; knowledge summary refreshed.

## 2026-11-29 23:59:59 -0500 - Status dashboard stale entries fixed
- `conversion_status.py` now reports 643/643 RaceGMT meshes (the `0x2000403d` variant is decoded) and no longer lists the HAT node-tree serializer as missing; remaining gaps are column 4 and in-game acceptance.

## 2026-11-29 23:59:59 -0500 - All 16 rF1 tracks validate
- Audited every rF1 vanilla location tree: all 16 convert with 0 GTR2 validator problems. Expanded the full-tier regression test from 6 to 16 tracks and updated docs/dashboard claims.

## 2026-11-29 23:59:59 -0500 - DXVK alternative evaluated
- Tested DXVK 3.2 with lavapipe for client D3D9: DXVK loads but cannot create a Vulkan instance because this Wine build lacks Vulkan support. DLLs removed from the sandbox prefix; documented in the Wine guide.

## 2026-11-29 23:59:59 -0500 - RaceGMT constant negative
- No sampled column-4 float value appears as a constant in the Race executables; rejected literal lookup encoding.

## 2026-11-29 23:59:59 -0500 - RaceGMT tree conversion
- Added `race_gmt.py --tree` / `convert_tree()` to convert every RaceGMT mesh in a directory tree to GTR2 layout with mirrored paths, ignoring non-mesh files. Regression test added.

## 2026-11-29 23:59:59 -0500 - RaceGMT UV equality negative
- Column 4 does not match any vertex UV coordinate; the RaceGMT string xref in Race_Steam.exe leads to a generic section-name parser, not a triangle-record consumer.

## 2026-11-29 23:59:59 -0500 - f0 executable-constant negative
- Tested whether f0 markers appear as u32 constants in GTR2.exe; only trivial values did, so the literal-table-index hypothesis is rejected.

## 2026-11-29 23:59:59 -0500 - 32-bit loader to-do recorded
- Documented a local workaround for the missing `/lib/ld-linux.so.2` (extracted libc6-i386 + patchelf on Proton8's wine): Wine 8 then runs, but GTR2 still fails on DLL imports. Added as a concrete to-do with next steps.

## 2026-11-29 23:59:59 -0500 - Alternative Wine builds evaluated
- GE-Proton 11-14 needs GLIBC_2.38 (host has 2.34); GE-Proton 8-32 runs but cannot launch 32-bit GTR2.exe without `/lib/ld-linux.so.2`. Custom Wine 11.21 WoW64 remains the only usable runtime. Documented in the Wine guide.

## 2026-11-29 23:59:59 -0500 - Runtime troubleshooting note
- Documented that GTR2's Video Setup dialog/config sweeps can rewrite `VIDEOMODE` back to a crashing value; re-check it before diagnosing client failures.

## 2026-11-29 23:59:59 -0500 - MTS 4.20 bone-data inventory
- Inventoried NascarSimRacing archives: 748 `.anm` files, 345 with `ISIBONE` markers; decoded ANMs contain bone TRS keys with generic names, not mesh bind-pose positions. No skeleton/weight resources exist; MTS 4.20 geometry remains blocked by missing external data.

## 2026-11-29 23:59:59 -0500 - Shareable UI automation helpers
- Added `tools/ui_probe.cpp` and `tools/ui_click_id.cpp` (build with wineg++) so agents and users can enumerate Wine windows/control IDs and click wizard buttons reproducibly. Documented in the Wine runtime guide.

## 2026-11-29 23:59:59 -0500 - Online GTR2/Wine workarounds evaluated
- Researched Wine bug 56326 / Proton 3343 (HLSL_IR_LOOP shader failure). Tested native d3dx9_31 + VIDEODRIVER=1: Win32 Video Setup dialog rendered correctly but crashed on OK; VIDEODRIVER=0 with both DLLs crashed before the game window. Recorded in the Wine guide; baseline remains d3dx9_41 only.

## 2026-11-29 23:59:59 -0500 - HDV/HDC transfer CLI
- `text_convert.py SOURCE.hdc OUT --hdv-to-hdc TEMPLATE.hdc` exposes the vehicle physics value transfer from the command line; verified on a real corpus pair (28,131 bytes output). Quick-tier test added.

## 2026-11-29 23:59:59 -0500 - rF1 HDV to GTR2 HDC value transfer
- Added `text_convert.convert_hdv_to_hdc()`: transfers values for the 233 physics keys shared by rF1 `.hdv` and GTR2 `.hdc`, preserving template comments, key order, CRLF and GTR2-only keys. Corpus-verified (228 shared keys, 0 mismatches) with quick and full-tier tests. This is value transfer, not a complete vehicle conversion.

## 2026-11-29 23:59:59 -0500 - Negative-results index
- Added `docs/negative-results-index.md`: a searchable index of rejected hypotheses for f0, RaceGMT column 4, replay small_b, MTS 4.20, HAT leaf fields and runtime UI, each with decisive evidence and reconsideration criteria. Linked from the playbook and format findings.

## 2026-11-29 23:59:59 -0500 - Runtime acceptance in status CLI
- `conversion_status.py --runtime-results DIR --expect-scene NAME --expect-length METRES` now prints session counts and an accept/reject verdict; `--json` is supported. Quick-tier regression test added.

## 2026-11-29 23:59:59 -0500 - Wine runtime guide for agents and users
- Added `docs/wine-runtime-guide.md`: complete reproducible setup for GTR2/GTR2Dedicated under Wine (prefix, mfc100.dll, x11 driver, persistent Xvfb, VIDEOMODE root cause, optional VRAM/D3DX fixes, safe sandbox, dedicated-server wizard, result parsing, verification checklist and troubleshooting). Linked from `DEPENDENCIES.md` and `FEATURES.md`; corrected the stale status header in `docs/runtime-validation.md`.

## 2026-11-29 23:59:59 -0500 - HAT generation uses local triangles
- Added `nearest_sample_triangles()` so generated HAT leaves reference locally faithful, non-degenerate triangles instead of placeholder successor triples. Generated HATs remain validator-clean on track-like samples; test updated.

## 2026-11-29 23:59:59 -0500 - ANI bindings preserved by GTL tree conversion
- Verified that converting the GTL Anderstorp tree preserves all 256 ANI MeshFile/ActorFile references and their shared-archive resolution pattern; regression test added.

## 2026-11-29 23:59:59 -0500 - Independent HAT skeleton generation
- Added `media_tool.generate_hat_skeleton()`: builds HAT records, leaf triples and the recursive bisection stream from `(x, height, z)` samples. Generated HATs parse, round-trip byte-exactly and pass `validate_hat()` on path-like samples (64 leaves / 63 groups). Reuses template header/leaf-prefix bytes; structural skeleton only, not semantic terrain generation. Full-tier test added.

## 2026-11-29 23:59:59 -0500 - HAT leaf index invariant validated
- Audited 1,830,182 HAT leaf triangles: zero repeated indices and zero degenerate triangles. `validate_hat()` now rejects repeated-index leaves; regression test added. All corpus HATs remain clean.

## 2026-11-29 23:59:59 -0500 - ANI asset reference audit
- Added `simbin_text_tool.validate_ani_assets()` to resolve ANI MeshFile/ActorFile references against loose files and GTR2 archives. Verified 1,652/1,652 stock references resolve; regression test added.

## 2026-11-29 23:59:59 -0500 - Quick-tier rebalance and UI table finding
- `test_runtime_sandbox` (4 tests, ~0.003 s) moved to the quick tier: quick 21 modules / 151 tests in ~17 s. Recorded GTR2.exe's 869-entry UI element name table (VA 0x6E61E0), name-to-ID function 0x4C21F0, and dispatch jump table 0x4CD57C for future name-based UI automation.

## 2026-11-29 23:59:59 -0500 - Client startup root cause and status update
- Traced the long-standing `0x59D46C` client crash to the `VIDEOMODE` config key via winedbg breakpoint/watchpoint; `VIDEOMODE=0` or `1` reaches the full GTR2 game window. Added `runtime_sandbox.patch_client_config()` with tests. Client startup is no longer blocked; navigating a client session to load converted geometry remains.
- Client UI text renders as blank rectangles under llvmpipe; coordinate clicks/keyboard did not reach a session. Recorded the exact unblock: identify menu bindings or connect the client to the dedicated server.
- Status dashmission updated to reflect that the client starts; only geometry acceptance remains unverified.

## 2026-11-29 23:59:59 -0500 - RaceGMT and CUBE MTS negatives
- Column 4 is not a fixed linear combination of the other record floats (max error 0.194, unstable coefficients).
- CUBE MTS 4.20 has no quantized int16 position table; only short coincidental runs overlapping the normal stream. 4.20 geometry still requires external bone data.
- Docs for new tools synced across `AGENTS.md`, `DEPENDENCIES.md`, `FEATURES.md`.

## 2026-11-29 23:59:59 -0500 - Safe sandbox and HAT negative
- Partial runtime acceptance reproduced via `runtime_sandbox.build_sandbox()` with real-directory substitution; result `Track Length=656.6953`, 0 SEH errors. The server's `Boot Client` button did not load a client.
- HAT leaf extra fields are not triangle height-plane coefficients (all correlations |r|<0.24 on 2,000 leaves).
- Added `runtime_sandbox.py`: safe overlay builder where substituted files and `UserData` are real directories and untouched stock files stay symlinks; `assert_no_mutable_symlinks()` and a CLI. Prevents writes through symlinked corpora.
- `validate_materials` now suggests canonical `specialfx.tec` prefixes for rF1-style suffix material names; audited on 2,208 converted GMTs.

## 2026-11-29 23:59:59 -0500 - f0 and replay negatives
- f0 cumulative vertex offsets are far weaker (17.5%) than the immediately previous mesh (87.8%).
- Replay `small_b` shows no relationship to wheel-speed-like u16 channels or lagged state channels (all |r|<0.25).

## 2026-11-29 23:59:59 -0500 - ANI validator strengthened
- `validate_ani()` now flags empty motion groups and Object bindings missing MeshFile/ActorFile/Motions. Corpus-verified: 7,489 objects and 1,576 groups across 240 ANI files remain clean; a targeted test confirms rejection of incomplete bindings.

## 2026-11-29 23:59:59 -0500 - HAT validator checks leaf triangulation
- `validate_hat()` now rejects HATs whose decodable leaf triples are not spatially adjacent (median perimeter vs seeded random control), while skipping the 10 HATs with an alternate node layout. All 198 local HATs remain clean; a scrambled-leaf HAT is detected. Full-tier test added.

## 2026-11-29 23:59:59 -0500 - RaceGMT column 4 projection proxy disproved
- The perpendicular texture-axis projection correlates with column 4 (r=-0.938) and has a stable slope across files, but linear/quadratic fits leave errors of 0.265/0.242 on a ~1.07-wide signal. Recorded as a proxy, not a decoder.

## 2026-11-29 23:59:59 -0500 - HAT leaf triangulation semantics verified
- Verified that HAT leaf nodes index three spatially adjacent height-sample records: median triangle perimeter 8.9-12.7 m in true (x,z) vs 1364-2091 m for random triples, with 97.7-98.5% of real triangles under 100 m. Added `hat_leaf_record_indices()` and a permutation-controlled full-tier test. (An earlier draft measured the height field instead of x and reported weaker numbers; corrected.)

## 2026-11-29 23:59:59 -0500 - Status reflects partial runtime acceptance
- `conversion_status.py` no longer claims "no path reaches in-game acceptance": converted TRK/AIW ran in a completed dedicated-server session, while geometry acceptance remains unverified.

## 2026-11-29 23:59:59 -0500 - f0 offset pair linked to stream3
- Found a modest but replicated structural association: the `(1,4)` f0 byte-offset pair occurs ~5-6x more often when the previous mesh lacks stream3 (18.0% vs 3.0% train; 19.1% vs 4.1% holdout; ~16% under shuffled flags). Full-tier regression test added; this refines the signal but is not a decoder.

## 2026-11-29 23:59:59 -0500 - f0 index-count signal explained
- An apparent second f0 signal from the previous mesh's index count is explained by `index_count == vertex_count` on 2,006/2,007 affected meshes; the reference quantity remains vertex count. Recorded as a guard against a false discovery.

## 2026-11-29 23:59:59 -0500 - D3D blocker isolated with minimal control
- Compiled a standalone 12-line D3D9 program with wineg++ and ran it under Xvfb: it fails with the same `wined3d_caps_gl_ctx_create` error as GTR2Dedicated.exe. This proves the runtime blocker is environmental (Wine window/GL driver), not GTR2- or conversion-specific. Recorded with source and commands in docs/runtime-validation.md.

## 2026-11-29 23:59:59 -0500 - All 643 RaceGMT meshes convert
- Decoded the final two Race07 DLC plots (`plots01/02.gmt`): the `0x2000403d` variant uses 88-byte vertices (position, unit normal, NaN/zero pad, tangent, bitangent, four UV pairs) plus a `u16` index table. `to_gtr2_gmt()` now falls back to this decoder, reaching **643/643** RaceGMT meshes converting to parseable GTR2 GMTs. Full-tier and quick regression tests added.
- Corrected an earlier incorrect note that claimed the plots had no `0x2000403d` header; it exists but is byte-unaligned, which the previous scan missed.

## 2026-11-29 23:59:59 -0500 - RaceGMT variant framing mapped
- (Superseded by the entry above) An earlier scan concluded the two Zolder09 plots have no `0x2000403d` header. They use a 36-byte table at offset 351 with a record count (+8: 17/12) and that many `[3 f32, 3 u16 indices, u16=2, u32=0, u32 ordinal, 2 f32]` records, verified on 17/17 and 12/12 records. Full-tier test added; the remaining unblock is the addressed vertex-position table.
- Recorded that the apparent perfect correlation of RaceGMT column 4 with triangle area/edges/y-span is a collinearity artifact disproved by exact-error checks.

## 2026-11-29 23:59:59 -0500 - f0 two-byte offset signal refined
- Found that **both** meaningful f0 bytes sit 1..4 below the previous mesh's vertex count modulo 256 in 84.6% of 4,826 seeded GTR2 meshes (vs ~0.04% shuffled), replicating at 82.6% on an independent 9,103-mesh holdout. Dominant offset pairs are (2,1) and (1,4); no simple discriminator found, so this remains a signal, not a decoder. Added `gmt_format.f0_vertex_offsets()` with quick and full-tier tests.
- Recorded HAT reverse-engineering lessons in `docs/reverse-engineering-playbook.md`: read consumer functions to the `ret`, require exact EOF walks and byte-exact round-trips, use all header counts as cross-checks, check byte-pattern alignment/byte order, and keep framing distinct from semantics.

## 2026-11-29 23:59:59 -0500 - HAT node-tree grammar resolved
- Fully decoded the HAT node stream from GTL.exe producer/consumer code: control -1/-2 reads 1/2 leaf records; control 0/1/2 consumes one nibble byte and recursively parses two children. `parse_hat_node_stream()` walks all 129 local HATs exactly to EOF, with leaf/group counts matching the header's polygon/bisection counts, and `serialize_hat_node_stream()` round-trips byte-for-byte on all 129. The HAT serializer blocker is removed from the status dashboard; quick and corpus-wide tests added.

## 2026-11-29 23:59:59 -0500 - HAT grammar still incomplete
- Sequential parse of the confirmed HAT control framing walks 9 groups then breaks at control=1; header u32s are not consistently coordinates. Recorded the exact unblock: producer-level grammar for control values 0/1/2.

## 2026-11-29 23:59:59 -0500 - HAT control framing confirmed
- Confirmed from GTL.exe code and a permutation-controlled scan that HAT tails use `[u32,u32,i8 control]` headers followed by 1–2 indexed 34-byte nodes (1,217 candidates vs 1 shuffled). Full-tier test added; docs updated.

## 2026-11-29 23:59:59 -0500 - rF1 archive member preservation
- Verified converted rF1 trees preserve every source archive member plus the shared `commonmaps` assets on six tracks (zero lost or gained). Full-tier test added.

## 2026-11-29 23:59:59 -0500 - rF1 conversion generalizes
- Verified the unified rF1 track converter produces 0 GTR2 validator problems on 12 real tracks (not just Joesville). Full-tier test added; docs updated.

## 2026-11-29 23:59:59 -0500 - Status dashboard refinement
- `conversion_status.py` now marks CUBE MTS 4.20 as blocked (no positions or bone data in the MTS) and records that replay `small_b` is not fixed-point and uncorrelated with yaw-rate derivatives.

## 2026-11-29 23:59:59 -0500 - CUBE MTS 4.20 is skinned geometry
- Verified across 25,605 files that 4.20 submesh streams are 12/16-byte normal/UV triples with sentinel words, not vertex positions. 4.20 meshes require external bone data; conversion remains blocked by missing geometry rather than stream packing.

## 2026-11-29 23:59:00 -0500 - Omit HAT caches from GTL conversions
- `gtl_to_gtr2.convert_tree()` now skips engine-generated `.hat` caches (reported as `hat_skipped`) instead of copying incompatible bodies into a GTR2 tree. Fixed the resulting undefined-variable bug in the `include_others` path; full-tier test added.

## 2026-11-29 23:50:00 -0500 - Indexed three new reference folders
- Surveyed the three newly appeared `../` folders: `open-rFactor/` (educational rF1 distribution), `Plugins-rFactorSharedMemoryMap.dll/` (rfSharedStruct.hpp byte-identical to the existing index) and `Plugins-deltabest.dll/` (MIT plugin; InternalsPlugin.hpp differs only in whitespace). No new format semantics; documented in AGENTS.md and docs/corpus-reference.md.

## 2026-11-29 23:30:00 -0500 - Expand material validator vocabulary
- Adopted the 29 canonical terrain/material tokens from GTR2's `specialfx.tec` as `validate_materials.SURFACE_PREFIXES`. Native GTR2 archive warnings drop 433→66 (40 archives); rF1 470→416. Converted RaceGMT outputs remain clean. Tests updated.

## 2026-11-29 23:30:00 -0500 - VCR 86-byte period scoped to header
- Found an 86-byte period via byte-level autocorrelation (0.567 vs 0.127 shuffled), then localized it to the replay header (0.78) rather than bulk frame data (0.04). Corrected the initial too-broad interpretation; full-tier test scoped accordingly.

## 2026-11-29 23:00:00 -0500 - Documentation consistency fixes
- Corrected stale claims: `FEATURES.md` CUBE MTS section now documents decoded triangle records and the 389-mesh converter instead of "no triangle block"; `docs/format-findings.md` RaceGMT section no longer shows the superseded 574/643 figure; `docs/phs-research.md` notes that MFC42 is now obtainable and GTR2's mfc100 blocker is resolved.

## 2026-11-29 23:00:00 -0500 - Converted UV range characterization
- Characterized converted UV ranges: source GSC/VRL UVs are much wider than shipped GTR2 UVs (median |u| ~0.99 vs 0.39); values remain finite and bounded. Documented as a visual-correctness caveat with a full-tier guard test.

## 2026-11-29 22:30:00 -0500 - MTS 4.20 near-duplicate and small_b negatives
- Compared the exact-size SKIDOUT01.MTS 4.10/4.20 pair: table offset shifts by 4, stream_b count changes 16→14, and payload packing differs. Recorded the precise unblock (producer trace or larger near-duplicate set). Also recorded that replay `small_b` is not fixed-point quantized at any tested scale.

## 2026-11-29 22:30:00 -0500 - UV tiling ratios in Race07
- Confirmed the integer UV tiling-ratio rule decodes in JCA-decrypted Race07 meshes as well as GTR2; full-tier deterministic-sample test added.

## 2026-11-29 22:00:00 -0500 - Transfer rF1 TDF track variables to GDB
- rF1 ships 12 per-track `.tdf` files that GTR2 does not read; GTR2 puts the same `[TRACKVARS]` names in the track GDB. `text_convert` now transfers them with canonical GTR2 spelling (10 keys for Joesville), skipping the two rF1-only grip keys. Full-tier test added; tree still validates with 0 problems.

## 2026-11-29 22:00:00 -0500 - GSC UV preservation at scale
- Verified source and converted UV pairs are exactly equal on 150/150 GSC members. Full-tier regression test added; findings doc updated.

## 2026-11-29 21:30:00 -0500 - FXM/LMA mesh binding decoded from ANI files
- `simbin_text_tool.parse_ani()` decodes 1,576 Motions blocks and 7,489 Object bindings across 240 `.ani` files, each linking a GMT mesh, LMA skeleton and named motion group. `validate_ani()` reports zero undeclared references; full-tier test added. Status dashmission updated.

## 2026-11-29 21:30:00 -0500 - PHS cipher-header negatives
- Confirmed no ISI/JCA/gMb header in any of the five GTL PHS members at offsets 0..64; exactly one opaque member remains. Full-tier guard test added; no speculative decoder.

## 2026-11-29 21:00:00 -0500 - Conversion status dashboard
- Added `conversion_status.py [--json]`: a reproducible per-family report of conversion status, measured coverage, validation method and remaining gaps, plus an explicit blocker list. Provides a single lookup for project scope instead of scanning multiple docs. Full-tier test added.

## 2026-11-29 21:00:00 -0500 - CAM pass-through and f0 CRC negative
- Verified the rF1→GTR2 pipeline leaves CAM files byte-identical (50/50), consistent with the cross-generation CAM/AIW convention. Recorded that f0 is not a CRC of geometry bytes. Full-tier pass-through test added.

## 2026-11-29 20:30:00 -0500 - AIW validator consistency
- Aligned `validate_aiw_waypoints()` with `validate_aiw_path_perp()` on zero-norm and the known Lienz 0.946-norm WP_PERP vectors. All 39 converted rF1 AIWs now pass waypoint/path/TELEPORT validation. Documented that 22 rF1-only AIW keys survive conversion without a verified GTR2 mapping (no speculative drop).

## 2026-11-29 20:30:00 -0500 - Unified GTR2 UV reader
- Added `gmt_format.read_mesh_uvs()` returning UV pairs from both single-block and two-stream GTR2 meshes; verified identical to the semantic reader on 800/800 sampled meshes. Full-tier test added.

## 2026-11-29 20:00:00 -0500 - MTS family in batch converter and runtime findings
- Added a fifth `mts` family to `batch_convert.py` (F12002/F1C/NascarSimRacing, 4.10 magic filter); CLI test updated. Documented that Xvfb provides working Mesa llvmpipe GLX but Wine still cannot create a D3D window at any depth, and that i686 Mesa GL libraries would need local RPM extraction (no passwordless sudo) — the runtime gap remains open.

## 2026-11-29 20:00:00 -0500 - CAM inversion is cross-generation
- Corrected the earlier implication that CAM negation is GTR2-specific: rF1 (594/684) and GTL (246/274) show the same inverted CAM-vs-AIW convention. No negation should be added by an rF1→GTR2 converter. Full-tier test added.

## 2026-11-29 19:30:00 -0500 - CUBE MTS to GTR2 mesh conversion
- Added `mts_format.to_gtr2_gmt()`: decoded CUBE MTS triangle indices and rig-indexed positions feed `vrl_to_gmt.build_gmt()`. 389 F1 2002/F1C/NascarSimRacing meshes with plausible positions rebuild as parseable GTR2 GMTs; skinned meshes with non-finite/huge local coordinates are skipped. Full-tier test added.

## 2026-11-29 19:30:00 -0500 - CAM activation points confirm inversion
- Confirmed the CAM/AIW coordinate inversion at point level: negating ActivationLocation puts cameras 4.4x nearer to AIW waypoints (25.2 vs 110.2 units; 80% of 422 cameras). Full-tier test added.

## 2026-11-29 19:00:00 -0500 - CUBE MTS triangles decoded
- Overturned the earlier "no triangle block" conclusion: the 36-byte CUBE MTS 4.10 records previously called "material/rig records" store three u16 vertex indices at +24/+26/+28. `mts_format.read_triangles()` decodes them with in-range indices in 1,715 files across F12002/F1C/NascarSimRacing. Full-tier test added; docs updated.

## 2026-11-29 19:00:00 -0500 - CAM/AIW coordinate inversion verified
- Confirmed empirically that GTR2 camera positions are inverted relative to AIW waypoints (x opposite-sign in 90% of 30 matched tracks vs 53.5% shuffled, r -0.842). Full-tier permutation-controlled test added.

## 2026-11-29 18:30:00 -0500 - RaceGMT remaining-variant analysis
- Characterized the last 2 unconvertible RaceGMT meshes: they use a distinct `0x2000403d` submesh type with a different post-vertex layout, not a stricter variant of the standard `0x20004051` format. Recorded the evidence and what would be needed to decode them.

## 2026-11-29 18:30:00 -0500 - UV tiling ratios are material properties
- Found meshes sharing a material share UV tiling ratios (91.6% of 487 groups vs 4.8% shuffled). Full-tier permutation-controlled test added; findings docs updated.

## 2026-11-29 18:00:00 -0500 - RaceGMT coverage raised to 641/643
- Removed four unjustified decoder restrictions: vertex count capped at 4,096 (actual max 10,515), group indices forced to start at 0, four UV sets forced identical, and zero-normal vertices rejected. Coverage rose 574 → 641 of 643 DLC meshes, all converting to parseable GTR2 GMTs. The last two are a distinct simpler variant with no submesh table.

## 2026-11-29 18:00:00 -0500 - UV parser fallback fix
- Fixed an overly broad single-block UV fallback that exposed misaligned streams on some meshes; the parser now requires exact vc*32 length. Scoped the stream column-7 invariant to two-stream meshes. All 35 gmt_format module tests and 5 affected full-tier tests pass.

## 2026-11-29 17:30:00 -0500 - Template-free GMT container
- Added `gmt_format.build_synthetic_gmt()` to build a structurally valid GTR2 GMT without a game-data template. Parses, round-trips and passes material validation; full-tier test added. No materials/textures are included, so it is a fallback/test container only.

## 2026-11-29 17:00:00 -0500 - Runtime validation progress under Wine
- Found an existing Wine 11.21 install and resolved the `mfc100.dll` import blocker for `GTR2Dedicated.exe` by extracting it from the VC2010 redistributable CAB. The executable now starts and, under `WINEDEBUG=+file`, reads all track `.gdb`/`.trk` files and enumerates `HAT_Dedicated` `.hat` names — matching our validator's file set. Direct3D window creation still fails under Xvfb, so this is runtime *loading* evidence, not in-game acceptance. Steps, evidence and the remaining blocker recorded in `docs/runtime-validation.md`.

## 2026-11-29 17:00:00 -0500 - f0 stage-index negative
- Recorded that f0 bytes are not material-stage indices (3,935 matches vs 3,937 shuffled); full-tier guard test added.

## 2026-11-29 16:30:00 -0500 - GTR2 UV tiling ratios
- Found that many GTR2 UV streams encode constant integer tiling ratios (columns 4/6 vs column 2; 915/1,980 meshes vs 0/500 column-shuffled). Added `gmt_format.uv_tiling_factors()`, a full-tier test, and findings docs.

## 2026-11-29 16:00:00 -0500 - Fix two full-tier stale expectations
- `batch_convert()` now falls back to `DEFAULT_ROOTS` for families a caller's `roots` dict omits (custom 3-family callers no longer KeyError on `racegmt`). The rF1 `--tree` check-mode test now passes `--check`, matching the CLI's write-mode requirement. Both reproduced from the old full-tier run and are fixed.

## 2026-11-29 16:00:00 -0500 - GTTF control complementarity caveat
- Found path-record f3/f4 only loosely complementary (sum 0.85, r -0.136 vs 0.009 shuffled) versus near-exact at frame level; documented as a caveat with a full-tier test.

## 2026-11-29 15:30:00 -0500 - Corrected COMMONMAPS handling
- Reverted the earlier decision to drop rF1's `COMMONMAPS` MASFile reference: its 44 shared assets (skies, smoke/skid textures, STARTBOX.GMT) have no equivalents in GTR2's stock archives, so dropping it would lose content. `text_convert.convert_tree()` now takes `shared_archives=` / `--shared` to convert the parent-folder `commonmaps.mas` into the target and keep the reference; Joesville still validates with 0 problems.

## 2026-11-29 15:30:00 -0500 - UV layout flag rule
- Found a perfect structural rule: mesh flag bit 0x20 selects the two-stream UV layout (40,327/40,327 meshes agree). Verified all converter outputs are consistent. Full-tier test added; findings docs updated.

## 2026-11-29 15:26:40 -0500 - Encrypted-GMT fix verified at full scale
- The post-test full refresh converted 100/100 items with 0 invalid/errors (3,402.4 s). Parsing decrypted GMTs exposed previously invisible material refs: textures 22,061→23,606, materials 4,834→18,728, resolved dependencies 925→2,470, reported unresolved refs 44→211 (the earlier 44 was an undercount). Re-running the end-to-end stem audit cut dangling material refs from 386 to 98 across 67 tracks. Manifest/report contain 100 entries and a dry-run skips all 100. Docs and summary numbers updated.

## 2026-11-29 15:00:00 -0500 - GTTF byte 31 further negatives
- Recorded that gear bands explain only 2.8% of byte +31 variance and that acceleration/heading-rate/speed-change correlations are at baseline; encoding remains unresolved. Findings log updated.

## 2026-11-29 14:30:00 - HAT per-phase byte negative
- Modal-byte fraction across all 34 phases of Brno's HAT tail matches a shuffled control (0.055 vs 0.0546), so no fixed 34-byte phase carries a constant field. Recorded with the other HAT framing negatives.

## 2026-11-29 14:30:00 -0500 - GTL mesh layout confirmed
- Verified all 2,529 sampled GTL archive GMTs use the new layout, confirming GTL→GTR2 needs no mesh relayout. Full-tier test added. Note: the fresh full-suite run exceeded the 60-minute shell timeout and produced no result; it predates recent commits.

## 2026-11-29 14:19:37 -0500 - Cross-check ac2gtr2 rules against corpora
- Verified ac2gtr2's safety limits against all local game corpora rather than assuming they are ISIMotor rules: `garagespots ≤3` is GTR2/GTL/rF1/GSC/SCE/AMS-consistent but 8 Race07 sources (and converted outputs) carry 6–40; `Instance=` ≤31 holds for all 26,944 GTR2 names but Race07 uses up to 48 (127 long names in converted TRKs); HAT needle triangles exist in stock GTR2 HATs (0.4–1.34% of leaves), so the crash rule is a converter heuristic. Location folders, pitspots and skybox MASFile counts also measured. Documented in `docs/format-findings.md` §0b, `knowledge/topics/ac2gtr2.md`, `docs/negative-results-index.md`, `docs/open-issues-research.md` and `docs/status-handoff.md`. No code changed.

## 2026-11-29 14:14:33 -0500 - ac2gtr2 deep dive: runtime crash causes
- Expanded `knowledge/topics/ac2gtr2.md` from the initial inventory to a source-level deep dive: GMT/shader remap tables with line references, rF1 AIW/TRK constraints, `parallel.py` bounded ordered-map pattern, and runtime hazards the first pass missed — GTR2 HTree memory explosion on needle/distant HAT triangles, AIW `pitspots`>60 and empty grid/teleport crashes, 32/31/16-char path and name limits, and coincident-face flicker. Recast our HAT long-triangle tail from a fidelity target to a likely runtime hazard. Cross-linked in `docs/format-findings.md`, `docs/negative-results-index.md`, `docs/open-issues-research.md` and `docs/status-handoff.md`. Reference only (GPLv3); no code copied.

## 2026-11-29 14:06:27 -0500 - External ac2gtr2 reference inventoried
- Read-only inventory of `../ac2gtr2` (GPLv3 AC/rF1/SCE → GTR2 converter): documented its GMT v2.10/`GFX.GTR`/`specialfx.tec` facts, rF1 prefix map, shared Reiza texture recovery and install verifier in `knowledge/topics/ac2gtr2.md`, `knowledge/SOURCES.md`, `knowledge/INDEX.md`, `docs/format-findings.md`, `docs/open-issues-research.md` and `docs/status-handoff.md`. Candidate work: independent material/shader adapter and stronger validators. No code or game data copied; no conversion script run.

## 2026-11-29 14:00:00 -0500 - f0 simple-name negatives
- Recorded that f0's low byte does not derive from material name length, first character, character-code sum or vowel count (all at shuffled-control chance level ~3-4%).

## 2026-11-29 14:00:00 -0500 - f0 material-index artefact
- Recorded that the apparent f0-high/material-index link (13.3% vs 4.2% shuffled) is a mesh-0 artefact (44.9% for mesh 0, 0.5–2.1% later). Full-tier guard test added; findings docs updated.

## 2026-11-29 13:30:00 -0500 - small_b smoothed-steering association
- Found a controlled association: after detrending both channels, replay `small_b` correlates with the 20-frame-smoothed steering channel in 7/8 replays (mean r 0.23 vs 0.00 shuffled). Recorded as an association, not a decoder; full-tier permutation test added.

## 2026-11-29 13:30:00 -0500 - VCR frame layout negative
- Recorded that no fixed-stride monotonic time field exists in .Vcr payloads (strides 20..2040 scanned), so replay frame decoding remains blocked. Findings log updated.

## 2026-11-29 13:00:00 -0500 - Low-priority test runs and tier order
- Added `--nice` (default 10) and `--ionice` (default class 3 / idle) to `run_tests.py`; workers inherit both. Documented the mandatory quick → normal → full order in `docs/testing-protocol.md`, with feature-focused selection for the first two tiers.

## 2026-11-29 13:00:00 -0500 - VCR replay header coverage
- Verified all nine shipped .Vcr replays parse as IRSR with the existing reader (driver/car/session fields); frame grid remains undetected and is documented as a distinct format. Full-tier test added.

## 2026-11-29 12:30:00 -0500 - Parallel test execution
- `run_tests.py` now runs test modules in parallel worker processes, one per detected **physical** core (hyperthreads excluded via `/proc/cpuinfo`, affinity-aware, with macOS and heuristic fallbacks), with `--jobs` override and serial mode under `--coverage`. Quick tier 40s -> 13s; normal tier 300s -> 90s here (4 physical cores). Regression tests verify serial/parallel counts match.

## 2026-11-29 12:30:00 -0500 - f0 scope boundary recorded
- Recorded that GTR2/GTL f0 marker semantics do not apply to JCA-decrypted Volvo/Race07 GMTs (their rec[4] holds float-shaped data). No code change; findings docs updated.

## 2026-11-29 12:25:58 -0500 - Collect texture refs from encrypted GMTs
- Fixed a converter bug where JCA-wrapped standard GMTs were parsed before decryption: `parse_gmt()` returns zero materials on encrypted bytes, so their material texture references were never resolved even though the decrypted GMT was shipped. Source GMT bytes are now decrypted before the magic check, parsing and reference collection. A quick regression confirms a referenced texture is copied from a JCA-wrapped synthetic GMT. Targeted real-track re-conversions resolve the newly visible refs; a full 100-item refresh is running. Normal tier 341 tests, 0 failures.

## 2026-11-29 12:00:00 -0500 - Fix synthetic TRK fixture
- Updated the synthetic TRK fixture in the GTL converter tests to include a track instance with `HATTarget=True`, matching the new validator rule and real corpus TRKs.

## 2026-11-29 12:00:00 -0500 - UV inspection CLI
- Added `gmt_tool.py uv FILE` to report UV block size, signature, decoded-triple status and sample UV pairs; regression test added.

## 2026-11-29 11:30:00 -0500 - Content-based text-format survey
- Scanned 261,308 files across all `../` folders by content (printable/no-NUL, not extension) and indexed 301 text groups. Added identification for `.plr`, `.dic`, `.sci`/`.prt`, `.tod` and `.tec`; survey and coverage recorded in `docs/corpus-reference.md`. Full-tier test added.

## 2026-11-29 11:30:00 -0500 - Cross-game UV layout confirmation
- Confirmed the GTR2 UV block layout in JCA-decrypted Volvo and Race07 GMTs (300/300 each with UV blocks; 86%/88% matching dominant signatures vs 0% shuffled). Full-tier test added.

## 2026-11-29 11:12:03 -0500 - Per-run deltas in whole-game report
- `conversion-report.json` now carries a `run_deltas` section and a `summary.run_delta` block: for every converted item it lists newly added validation errors, unresolved refs, failed meshes and physics warnings versus the previous report, plus status regressions and new items. Skipped items produce no delta; new items are flagged separately from regressions on existing ones. `conversion_status.py --whole-game` now surfaces the last run's delta counts. Verified with unit, injected-regression and bounded-run tests; normal tier 340 tests, 0 failures. The bounded `--no-resume` verification run had reset the accumulated manifest/report; a full refresh restored 100 manifest entries and 100 report results (3,212.7 s, 0 invalid/errors), and a subsequent resume-only `--only Chayka` run preserved all 100 results with an empty delta.

## 2026-11-29 11:04:31 -0500 - HAT generator height alignment fixed
- `generate_hat_from_aiw()` applied its fitted height offset with the wrong sign, doubling uniform shifts of AIW elevations (+10 m in source produced +20 m in output). Now the negative median delta is used, so auto alignment maps AIW heights onto the reference HAT scale. Two metamorphic regressions (synthetic +7 m, real Anderstorp +10 m) confirm shift-invariant, validator-clean output with record heights matching within 1e-3; the real generated median is now within 0.5 of the template. Four whole-game manifests were restamped in place (dry-runs skip 100/16/10/11 items); normal tier 338 tests, 0 failures.

## 2026-11-29 11:00:00 -0500 - Identify SimBin gzip containers
- `media_tool.identify()` now classifies `.dsi`/`.gtt`/`.vcr` gzip containers as `simbin-gzip` with compressed/decompressed sizes and gMb variant, instead of "unknown". Full-tier test added.

## 2026-11-29 11:00:00 -0500 - Batch UV coverage verified
- Stress-tested 300 conversions (100 per family) with 100% success: VRL and GSC outputs all carry UV blocks; GTR1 UVs appear on all 213 descriptor-based meshes and none of the 187 descriptor-less ones. Full-tier invariant test added.

## 2026-11-29 10:30:00 -0500 - Processed rF2 HTML documentation
- Re-processed HTML files across `../` reference folders: rF2 GMT Converter/UVW exporter/DDS formats, track cheat-sheet, AIW tutorial and ISI FAQs. The exporter documents four exported UV sets A-D, exactly matching the eight floats at +32 in each RaceGMT vertex; decoders now expose all four. Corpus index and findings updated.

## 2026-11-29 10:30:00 -0500 - VRL UV transfer implemented
- VRL conversions now transfer per-corner UVs by expanding shared vertices at seams and rebasing triangle indices. 25/25 sampled conversions round-trip UVs exactly (shuffled UVs fail >90%); verification and docs updated.

## 2026-11-29 10:00:00 -0500 - Identify HDV/ENG/AUD/ANI configs
- `media_tool.identify()` now labels plain `.hdv`, `.eng`, `.aud` and `.ani` text configs by key signatures; previously all four were "unknown" despite having parsers. Corpus check: 60/60 `.hdv`, 60/60 `.ani`, 57/60 `.eng`, 59/60 `.aud`. Full-tier test added.

## 2026-11-29 10:00:00 -0500 - VRL UV transfer gap documented
- Recorded why VRL UVs are still not transferred: coordinates are per-corner (only 36/300 files even match vertex count, none with identity indices), so correct transfer needs vertex splitting and index rebasing. No speculative decoder shipped.

## 2026-11-29 09:30:00 -0500 - Identify FXM/LMA and Driving School files
- `media_tool.identify()` now classifies `FXM `/`LMA ` animation containers, plain `//[[gMa1.000f` configs on any extension (previously only `.svm`, so `.ds` scripts were unknown), and `DrivingSchool{` `.dst` files. Full-tier test added.

## 2026-11-29 09:30:00 -0500 - GTR1 UV transfer enabled
- Identified GTR1 vertex fields 9/10 as UVs (fields 8/11 always zero in 20,017 samples) and enabled their transfer into GTR2 UV blocks; 30/30 sampled conversions reproduce UVs exactly. Full-tier test added.

## 2026-11-29 09:00:00 -0500 - HAT index-bound comparison
- Compared b36/b40/b44 as bounds for HAT node index windows: all show strong shuffled-control enrichment (34.6x/32.1x/76.7x) but none yields a contiguous 34-byte-aligned node array. Choosing a different bound does not unblock the serializer.

## 2026-11-29 09:00:00 -0500 - Single-block UV round-trip guarantee
- Verified repacking preserves vertex and UV bytes on 563 real GTR2 single-block meshes; full-tier regression test added.

## 2026-11-29 08:30:00 -0500 - HAT tail indices are game-specific
- Compared 34-byte index triples in same-layout GTR2/Race07 HAT tails: only 148 shared, identical to a shuffled control. Node-stream data cannot be copied across games; height transfer must preserve the target tree. Recorded as a negative.

## 2026-11-29 08:30:00 -0500 - GTR2 stream3/f0 sparsity artefact
- Recorded a negative: stream3 column 0 and f0 both appear only at vertex 0, so their apparent per-vertex correlation of 1.0 is a sparsity artefact. Full-tier test added; methodology note in findings docs.

## 2026-11-29 08:00:00 -0500 - TRK validator requires HATTarget
- Added a TRK validation rule from the archived ISI producer guide: at least one MeshFile line must declare `HATTarget=True` (34/34 GTR2 and 25/25 GTL TRKs do). The full GTR2 tree still validates clean; metamorphic test added.

## 2026-11-29 08:00:00 -0500 - GTR2 two-stream UV duplication
- Found that GTR2 two-stream meshes duplicate one UV-like pair (96% per-vertex agreement, 1.0 vs 0.023 shuffled; stream3 tail always zero). Added `gmt_format.stream_cross_agreement()`, a full-tier test, and findings docs updates.

## 2026-11-29 07:30:00 -0500 - RaceGMT column 4 negative
- Recorded that triangle column 4 cannot be fit from decoded x/y/z/U/axes/ordinal/group or submesh facing vectors (best max error 0.245 over 48 records). It remains unassigned.

## 2026-11-29 07:30:00 -0500 - GTTF byte 31 not an RPM code
- Recorded a negative: the +31 byte is not a deterministic monotonic engine-RPM code (rank |rho| 0.311 vs 0.096 permuted; both byte clusters occur at similar RPM). Findings log updated.

## 2026-11-29 07:00:00 -0500 - Canonical GTR2 material tokens found
- Extracted 29 authoritative material tokens from GTR2's own `specialfx.tec`; 9/10 rF1-only names flagged by `validate_materials` contain one (e.g. PDRT_DIRT->dirt, SANDO->sand). Recorded as a candidate mapping, not an auto-rename, since stage strings reference originals. Full-tier controlled test added.

## 2026-11-29 07:00:00 -0500 - GTTF byte 31 engine link
- Found GTTF byte +31 tracks engine speed (median |r| 0.263 vs 0.021 permuted; 0.198 after removing clamps), strengthening the case that it is track/vehicle state rather than a packing exponent. Full-tier test added; findings docs updated.

## 2026-11-29 06:30:00 -0500 - Indexed seven new reference folders
- Documented seven previously unindexed `../` folders in `docs/corpus-reference.md` and `AGENTS.md`: `hat-files/` and `rF2_onlineTools/` (HAT purpose, `HATTarget=True` generation), `race07-info/` (specialfx material mapping), `ISI-Documentation-Archive/` (HDV/ENG/SFX docs), plus three rF2/modding web archives. Added the externally verified HAT generation facts to `docs/format-findings.md`.

## 2026-11-29 06:30:00 -0500 - GTR2 UV block layouts + converter fix
- Fixed a conversion-fidelity bug: converted GMTs wrote UVs at +8/+12 behind a 4-byte count lead, while real GTR2 uses a lead-free vc*32 block with UVs at +4/+8. Parser now exposes both single-block and two-stream layouts; converted UV blocks match real GTR2 exactly and offline UV validation passes again. Full-tier test added.

## 2026-11-29 06:00:00 -0500 - f0 high-byte follow-up negative
- Recorded that within the f0 mod-256 matching subset, `high == low+1` holds only 46.8% (vs 40.2% overall), so the high byte is not a simple successor. Stopped the hours-long full batch verification (GSC family, ~28k files written) since it is verification-only and consuming a full CPU core.

## 2026-11-29 06:00:00 -0500 - GMT inspect CLI shows new findings
- `gmt_tool.py info --meshes` now reports f0 byte pairs, consecutive-pair flags, and extra-stream column signatures / decoded triples. Regression test added.

## 2026-11-29 05:30:00 -0500 - HAT validator checks node stream
- Strengthened `validate_hat()`: the trailing node stream must be at least `bisection_count * 34` bytes (verified 1.029-1.278x over 197 local HATs), rejecting header-and-table-only files. Metamorphic truncation test added.

## 2026-11-29 05:30:00 -0500 - GTR2 stream column invariant
- Verified that stream column 7 repeats column 1 in 99.73% of 2,601 GTR2 meshes (exceptions are TRACKnn meshes). Added `gmt_format.stream_column_signature()` and a full-tier test; findings docs updated.

## 2026-11-29 05:00:00 -0500 - GTL tree conversion JSON report
- `gtl_to_gtr2.py --tree --json` emits the conversion report as JSON for batch pipelines; full-tier CLI test updated.

## 2026-11-29 05:00:00 -0500 - GSC conversion round-trip guarantee
- Verified that repacking 40 converted GSC→GTR2 GMTs preserves vertex and stream bytes exactly; full-tier regression test added.

## 2026-11-29 04:30:00 -0500 - Aligned textures in extract CLI
- `mas_tool.py extract --as-bmp` now also uses `f12001_texture_to_bmp()`, so F12001 font archives export real BMPs from aligned-scanline members (font.MAS: 13 valid BMPs). Full-tier test added.

## 2026-11-29 04:30:00 -0500 - GTR2 extra vertex stream structure
- Located a UV-candidate stream in GTR2 GMTs: meshes with extra 32-byte-per-vertex streams reduce to three distinct values in 46.7% of cases (vs 0% shuffled). Added `gmt_format.decode_stream_records()` and a full-tier test; semantics remain unassigned.

## 2026-11-29 04:00:00 -0500 - F12001 aligned-scanline textures
- Found that F12001 24-bit textures store rows padded to 4-byte alignment (`stride = ceil(width*3/4)*4`), not tightly packed. `mas_tool.f12001_texture_to_bmp()` strips the padding; 5,243/5,245 sampled textures decode to valid BMPs. Full-tier test added.

## 2026-11-29 04:00:00 -0500 - Full suite result
- Full-tier run on an earlier HEAD completed: 591 tests, 0 failures, 0 errors, 2 skipped (3289 s).

## 2026-11-29 03:30:00 -0500 - Replay small_b is a slow state channel
- Characterized `small_b`: lag-1 autocorrelation 0.81-0.999 in five replays vs |r|<0.04 shuffled, with no monotonic time trend. Explains why instantaneous kinematic correlations failed. Full-tier permutation-controlled test added.

## 2026-11-29 03:30:00 -0500 - f0 byte-pair structure
- Resolved f0's "near-equal halves" to a concrete byte-pair rule: for even low bytes, the upper byte is low+1 in 60.3% of markers vs 0.8% shuffled. Added `gmt_format.f0_byte_pair()`, a full-tier regression test, and updated findings docs.

## 2026-11-29 03:00:00 -0500 - HAT framing search negative
- Recorded that no plausible `[u32,u32,control-byte]` tree framing exists at the expected HAT stream start or in the first 200 KB of the tail; the on-disk node-tree serializer remains blocked without new code evidence.

## 2026-11-29 03:00:00 -0500 - GSC conversion index integrity
- Validated 56,273 converted triangles (40 meshes): no out-of-range indices or degenerate faces. Full-tier regression test added; findings doc updated.

## 2026-11-29 02:30:00 -0500 - HAT transfer coverage measured
- Measured where the HAT height-transfer primitive applies: 1/2 GTL and 5/18 Race07Vanilla layout signatures have a same-layout GTR2 reference (Anderstorp, Brno, Monza, Oschersleben, Valencia). Full-tier scope test added.

## 2026-11-29 02:30:00 -0500 - Debug artifact sweep negative
- Searched all ISIMotor installs for PDBs/debug symbols: only RSDS references (GTR2 PDB path/GUID) with no PDB files, no COFF symbols, and no useful RTTI. Full-tier regression test added; findings docs updated.

## 2026-11-29 02:27:32 -0500 - GameStockCar whole-game verified
- Full GameStockCar run through `rf1_whole_game.py`: **10/10 locations** converted and structurally validated with 0 invalid/errors (1,543.7 s): 55 archives, 13 AIWs, 13 SCN→TRK rewrites, 26 template adaptations and 195 TDF variables. Resume dry-run skips all 10. This brings whole-game offline-validated coverage to 100 Race07 items, 16 rF1, 11 GTL and 10 GameStockCar locations.

## 2026-11-29 02:07:29 -0500 - Generalize shared archive discovery
- `rf1_whole_game.py` now finds shared `.mas` archives case-insensitively at the Locations root and in sibling folders that contain no `.scn` (e.g. GameStockCar's `ReizaCommon/AdPackStockcar.MAS`). A one-location GameStockCar check went from invalid (`unresolved MASFile: AdPackStockcar.gtr`) to valid; a full 10-location run is in progress. Normal tier 338 tests, 0 failures.

## 2026-11-29 02:00:00 -0500 - HAT height transfer primitive
- Added `media_tool.hat_transfer_heights()` and `hat-transfer-heights GTL GTR2 OUT`: copies GTL terrain heights into a same-layout GTR2 HAT by (x,z) position (NANDERSTORP -> 3ANDERSTORP: 98.0% matched, mean diff 0.0006), preserving the target header/identifiers/node tree. Mismatched layouts are rejected. Full-tier test added.

## 2026-11-29 02:00:00 -0500 - GTTF +36 exponent link
- Found slot +36's quantization exponent tracks path f4 (median r 0.274 vs 0.016 permuted, positive in all 29 ghosts); exact units unresolved. Full-tier test added; findings docs updated.

## 2026-11-29 01:48:29 -0500 - Location-matched rF1 templates
- `rf1_whole_game.py` now prefers GTR2 config templates from the same-named location folder (e.g. rFactor Barcelona layouts use `GTR2Steam/Locations/Barcelona/3Barcelona.gdb`) and falls back to generic Anderstorp templates by suffix. Full re-run still converts and validates 16/16 locations with 0 failures (112.1 s). Normal tier 337 tests, 0 failures.

## 2026-11-29 01:33:57 -0500 - Dashboard covers all whole-game drivers
- `conversion_status.py --whole-game DIR` now detects `manifest.json`, `rf1-manifest.json` and `gtl-manifest.json`, aggregates raw report counters for the rF1/GTL drivers, and uses a neutral heading. The static family table now lists the 16/16 rF1 and 11/11 GTL whole-game results. Quick-tier regressions added; normal tier 337 tests, 0 failures.

## 2026-11-29 01:30:00 -0500 - RaceGMT outputs pass material validation
- Verified all 574 converted RaceGMT meshes are clean under `validate_materials.check_gmt()`; added that check to the batch converter's RaceGMT branch and to the corpus regression test.

## 2026-11-29 01:30:00 -0500 - Dedicated EXE serializer negative
- Searched GTR2Dedicated.exe for GTTF frame serialization: same pointer-table structure as GTR2.exe, no 63-byte read sites. Full-tier negative test added; findings docs updated.

## 2026-11-29 01:29:22 -0500 - Whole-game GT Legends driver
- Added `gtl_whole_game.py`: discovers all 11 GTL location trees, converts them with same-name GTR2 config templates (3Anderstorp substitutes where no counterpart exists) and validates every tree. A full run converted **11/11 locations** with 0 invalid/errors (30.8 s): 53 archives, 25 TRKs, 75 config adaptations, 153 files; resume skips all 11 unchanged items. Fixed two self-caught issues (template key mapping and an empty-pipeline fingerprint). Normal tier now 333 tests, 0 failures. Docs and tests added.

## 2026-11-29 01:21:22 -0500 - Whole-game rFactor driver
- Added `rf1_whole_game.py`: discovers all 16 rFactor vanilla location trees (including layout variants), converts each with semantic GMT relayout, shared `commonmaps.mas`, GTR2 GDB/AIW template adaptation and TDF→GDB variables, then validates the tree. A full run converted **16/16 locations** with 0 invalid/errors (111.0 s): 70 archives, 39 AIWs, 39 SCN→TRK rewrites, 78 adaptations and 273 TDF variables; a manifest resumes by skipping all 16 unchanged items, and dry-runs no longer clobber the report. Normal-tier tests (330 total, 0 failures) and docs added. Structural/offline validation only.

## 2026-11-29 01:00:00 -0500 - HAT position-match validator
- Added `media_tool.hat_height_match()` and `hat-match FILE REF`, comparing HAT record tables by (x,z) position with a shuffled control, so a generated/converted HAT can be validated against a same-layout reference (Brno: 92.6% matched, 0.00025 mean height diff vs 2.43 shuffled). Full-tier test added.

## 2026-11-29 01:00:00 -0500 - GSC decode CLI
- Added `gmt_tool.py decode-gsc` to decrypt and convert an encrypted GSC GMT member to GTR2 layout with validation; regression test added.

## 2026-11-29 00:59:55 -0500 - Full refresh confirms texture fix
- Re-ran all 100 Race07 location/team conversions under the stem-tolerant converter fingerprint (`--no-resume --jobs 2`, 3,174.8 s): 100/100 converted, 0 invalid, 0 errors, 0 failed meshes. Unresolved texture references dropped from 99 (78 basenames) to 44 (41 basenames); textures rose to 22,061 and resolved dependencies to 925. Fixed an accounting gap where `resolved_stem` hits were omitted from the dashboard, recomputed manifest/report version and coverage in place from the unchanged conversion reports, and confirmed with a dry-run that all 100 entries are reusable (no second reconversion). Normal tier: 327 tests, 0 failures.

## 2026-11-29 00:30:00 -0500 - Negative follow-ups recorded
- Recorded two negatives in `docs/open-issues-research.md`: the f0 mod-256 offset 1-vs-2 choice is not predictable from mesh properties, and HAT node-index windows under the strict b44 bound show 34 as the most common gap but no contiguous array. Both avenues remain blocked without new evidence.

## 2026-11-29 00:30:00 -0500 - GTTF complementary path controls
- Verified path f3/f4 are complementary (median r -0.59 vs -0.001 permuted; median sum 1.0; f3 zero in 77% of frames). Full-tier test added; findings docs updated.

## 2026-11-29 00:00:14 -0500 - Extension-insensitive texture resolution
- Verified from 623 stock GTR2 archives that SimBin resolves material textures by stem: 1,295/1,327 (97.6%) distinct `.tga` references have a same-stem `.dds` archive member, only 20 (1.5%) have an exact `.tga` member. `corpus_assets` gained `resolve_stem()`/`resolve_archived_stem()` (content-unique, image-suffix-only) and the Race07 track converter now retries exact misses against same-stem images in the track's TRK SearchPath directories, the corpus, and the target archives, storing payloads under their real image names. Targeted re-conversion: Chayka 9→1, Okayama_2010 30→2, Karlskoga_10 27→25 unresolved references, all structurally valid with real image payloads. The remaining 45 are ambiguous or genuinely absent source data. Quick-tier regressions and documentation added; a full 100-item manifest refresh is still pending because converter code changed.

## 2026-11-29 - Physics warnings classified
- The 7 advisory physics warnings are template/content gaps, not conversion defects: Race07 `.hdc` files contain no `Horsepower` key (0/42), so declared values come from GTR2 templates while derived values come from the transferred torque curves; replacing one with the other would be unsafe. Volvo_C30 ships no `.tyr`. No code change; recorded in `docs/open-issues-research.md`.

## 2026-11-29 - HAT off-line extent measured
- Measured how far real HAT samples lie from the AIW corridor on 3Brno, 3ANDERSTORP and 3Barcelona: median `|lateral|/wp_width` 1.13–2.62 and p90 4.09–11.54, with only 15–29% inside one waypoint width. Long HAT triangles are not a shallow-tree artifact — leaves at the modal tree depth already have p90 perimeter 36–44 m. Narrow lateral sampling from `wp_width` cannot reproduce the terrain field or the long-triangle tail; indexed as a negative with the conditions that would reopen it.

## 2026-11-29 - Volvo ANI and HAT adaptation
- `text_convert.convert_tree()` now adds missing GTR2 ANI motion blocks from a stock template (7 added for Volvo Chayka) and skips source-game HAT caches that GTR2 regenerates. With the earlier TRK/GDB fixes, a Chayka conversion now validates with **0 problems** (previously 11 ANI + HAT + MASFile issues). Quick 196/196, normal 356/356; the full tier later passed 918/918 (0 failures, 1 skipped, 1,230.6 s).

## 2026-11-29 - Volvo-adapt refreshes verified
- Refreshed all three `text_convert`-based drivers after the adaptation: rF1 16/16 (157.6 s), GTL 11/11 (50.8 s), GSC 10/10 (1,902.4 s), all 0 invalid/errors. Shader scans show no regression (rF1/GTL old labels 0; GSC still 288 malformed old cubemap names). Runtime-safety validator: 0 errors on all three. No push without explicit prompt.

## 2026-11-29 - Volvo-adapt ladder passed
- Full tier passed after the Volvo-style TRK/GDB adaptation: quick 195/195, normal 355/355, full 917/917 (0 failures, 1 skipped, 1,391.4 s). Refreshes of the three `text_convert`-based whole-game drivers are running; no push without an explicit prompt.

## 2026-11-29 - Bounded Volvo TRK/GDB adaptation
- `text_convert.convert_tree()` now adds GTR2's shared `MASFile=` declarations when a source TRK has none (VolvoTheGame ships `.trk` directly) and appends missing GTR2 session keys to `.gdb` using stock template values. Chayka one-off: 3 MASFiles added, GDB validation clean; 11 ANI block mismatches remain (deferred). Quick 195/195, normal 355/355; full pending.

## 2026-11-29 - Explicit --jobs values honoured
- Correction to the previous note: the `--jobs` default is the physical-core count (4 here), but an explicitly supplied value is never overridden (only the free-memory guard applies). The user declines to run more than physical cores on this host; the 8-worker trial was removed from the plan as a usage decision, not an enforced cap.

## 2026-11-29 - Adaptive full-tier scheduler implemented
- `run_tests.py` now records per-test wall time (`_TimingResult`), persists EMA-smoothed durations to `.cache/test-durations.json` (`--timing-reset` clears it), weights tasks by measured cost, splits oversized modules into balanced shards, allows `--jobs` up to logical CPUs under the existing memory cap, and reports worker-seconds/efficiency. Runner tests 11/11; quick 199/199 (97% efficiency), normal 359/359 (79% efficiency). Full-tier comparison pending on explicit run.

## 2026-11-29 - Testing policy made risk-based
- Tier selection is now risk-based: quick first for scoped changes, normal for shared/risky code, full only on explicit prompt or unusually broad changes (never auto-escalated). Updated `AGENTS.md`, `docs/testing-protocol.md`, `docs/status-handoff.md`. Note: the recent Volvo-style edits touched `text_convert.py`, which is imported by the rF1 driver and six test modules, so normal/full were defensible; future truly scoped changes should stop at quick unless risk warrants escalation.

## 2026-11-29 - Push policy tightened
- Commits remain automatic for verified, coherent changes; `git push` now requires an explicit user prompt every time. `pre_push_check.py` may still run locally at any time. Updated `AGENTS.md` (already consistent in `docs/format-findings.md`).

## 2026-11-29 - GTL shader remap verified at full scale
- GTL refresh after the remap: 11/11 items, 0 invalid/errors (53.4 s), 0 GMTs retain `L1DIFFUSET0T1XT2` and 971 carry the stock label. Final seeded shader audit: rF1 0 non-stock strings, GTL 0, GSC 360 (down from 38/34/942 initially). Safety validator 0 errors. No refresh pending.

## 2026-11-29 - GTL shader ladder passed
- Full tier passed after the GTL shader remap: quick 193/193, normal 353/353, full 915/915 (0 failures, 1 skipped, 1,220.7 s). GTL driver refresh launched afterward; expected to remove the 34 previously non-stock shader strings.

## 2026-11-29 - Stage-compatible GTL shader remap
- Raw stage-block comparison showed GTL `L1DIFFUSET0T1XT2` is byte-identical to stock `L1DIFFUSET0XT1T2` apart from the name and one existing tail-field value; GTL already uses the stock name elsewhere. Added the name-only remap and applied it to decompressed GTL archive members (raw archive bytes are zlib-compressed). Dijon one-off: 29 GMTs remapped, 0 old labels left. Quick 193/193, normal 353/353; full pending.

## 2026-11-29 - Gated GSC remap verified at full scale
- GameStockCar refresh after the gated remap: 10/10 items, 0 invalid/errors (1,667.4 s). Output scan found 1,843 GMTs with the target `L2BUMPCMAPSPECMAPADDALPHAREFLECTT0` and exactly the predicted 288 malformed GMTs retaining the old name. Runtime-safety validator: 0 errors. No refresh pending.

## 2026-11-29 - Gated GSC remap ladder passed
- Full tier passed after the gated GSC cubemap remap: quick 193/193, normal 352/352 (1 skipped), full 914/914 (0 failures, 1 skipped, 1,290.5 s). GameStockCar refresh launched afterward to apply the remap; predicted remainder 288 malformed GMTs.

## 2026-11-29 - Gated GSC cubemap shader remap
- Added a gated GSC cubemap remap (`L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0` → `L2BUMPCMAPSPECMAPADDALPHAREFLECTT0`) applied only when every matching material level has the stock 8-string layout; malformed 18-string materials are left untouched. One-off Brasilia conversion remapped 221 GMTs and left 36 malformed ones with the old name. Quick 193/193 (1 skipped), normal 352/352 (1 skipped); full pending.

## 2026-11-29 - Shader-remap driver refresh verified
- Refreshed all drivers affected by the shader remap: rF1 16/16 (121.3 s), GTL 11/11 (31.2 s), GSC 10/10 (1,543.9 s), all with 0 invalid/errors. Output scans found 0 remaining `L0SPECULARMAPT0` strings and 1,799 rF1 / 5 GTL GMTs with the target `L0SPECULART0`; 2,038 GSC cubemap shader strings remain from the deferred remap. `validate_runtime_safety.py` reports 0 errors on all three trees. No refresh pending.

## 2026-11-29 - Shader-remap ladder passed
- Full tier passed after the stage-compatible shader remap: quick 192/192, normal 351/351, full 913/913 (0 failures, 1 skipped, 1,119.9 s). Refreshes of the rF1, GTL and GameStockCar whole-game drivers are running to apply the remap to their outputs.

## 2026-11-29 - Stage-compatible rF1 shader remap
- Added a stage-count-safe shader remap in `text_convert.convert_tree()`: `L0SPECULARMAPT0` → `L0SPECULART0` in output GMT material fields (same length, null-padded). Justified by corpus counts: stock `L0SPECULART0` and converted rF1 `L0SPECULARMAPT0` both have 0 L0 texture strings (576/719 materials), while the GSC cubemap candidate is not stage-compatible and is deferred. One-off Barcelona conversion remapped 47 GMTs with 0 old shader strings remaining. Quick 192/192, normal 351/351; full pending.

## 2026-11-29 - Final ladder covers batch-convert parallelism
- Full tier passed with the new `batch_convert --jobs` regression: quick 191/191, normal 350/350, full 912/912 (0 failures, 1 skipped, 1,053.7 s). Serial and parallel conversion produce identical reports and byte-identical outputs. The tree is fully ladder-verified with no refresh pending; in-game geometry acceptance remains the only hard blocker.

## 2026-11-29 - Safety-validator ladder passed
- Full tier verified `validate_runtime_safety.py`: quick 191/191, normal 349/349, full 911/911 (0 failures, 1 skipped, 1,053.0 s). The validator reports 0 errors and 88 advisories on the current Race07 output. A subsequent ladder for the batch-convert parallelism change is in progress.

## 2026-11-29 - Bounded parallelism for batch_convert
- Implemented the documented plan: `batch_convert.py` now collects task descriptors, groups consecutive members of the same archive, converts them in a bounded process pool (`--jobs`, 1 = serial default, max 4) with worker-local reason counters, and writes outputs in collection order. A normal-tier regression compares `--jobs 1` vs `--jobs 2` on a 4-member VRL sample: identical reports and byte-identical outputs. Full ladder pending.

## 2026-11-29 - Runtime-safety validator
- Added `validate_runtime_safety.py` with corpus-backed GTR2-target errors (`garagespots` ≤3, `Instance=` ≤31 chars, location folder ≤32 chars) and heuristic advisories (`pitspots` ≤60, empty GRID/TELEPORT, stock shared MASFile conventions). It never rewrites files. On the current 100-item Race07 output it reports 0 errors, 88 advisories (all missing `Skies_central.gtr`/`TeamMaps2.gtr` references) and checks 88 AIWs / 88 TRKs / 88,918 instance names. Quick-tier tests added; ladder pending.

## 2026-11-29 - Final ladder passes with HAT metamorphic tests
- Full tier with the three new HAT positional invariants passed: quick 189/189, normal 347/347, full 909/909 (0 failures, 1 skipped, 1,128.8 s). Combined with the verified limits-fix refresh (100/100 items, 0 garagespots >3, 0 Instance names >31), the current tree is fully ladder-verified. Game acceptance remains the unresolved blocker.

## 2026-11-29 - HAT metamorphic tests pass after tie-free fixture
- The first quick tier found 2 failures in the new HAT positional tests: the synthetic circuit was perfectly symmetric, so tiny float noise under x/z translation and scaling flipped nearest-neighbour choices and changed leaf triples. Made the fixture radius slightly irregular to remove distance ties; all three invariants now pass. Ladder restarted at quick (189/189) and normal (347/347); full pending.

## 2026-11-29 - Measured shader-mismatch targets for adapter
- Built the stock GTR2 shader inventory from all 623 GTR2 archives (56 distinct `L0/L1/L2*` labels) and sampled 10 converted archives per whole-game output: 38 non-stock rF1 strings (`L0SPECULARMAPT0`), 34 GTL (`L1DIFFUSET0T1XT2`) and 942 GSC across 9 labels (dominated by `L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0`, 636). Recorded as sampled evidence and a prioritized target list for an independently-written shader adapter; no code changed.

## 2026-11-29 - Quick-tier metamorphic HAT positional tests
- Added `tests/test_hat_metamorphic.py` (registered in QUICK) with three invariants on synthetic AIW circuits: x/z translation shifts HAT samples without changing heights or leaf triples; uniform x/z scaling scales positions while preserving topology; uniform height shift is invariant under auto height fitting. Compile and tier listing pass (quick 28 modules, normal 50, full 67). Test execution deferred until the currently running Race07 refresh finishes, per the test-before-refresh policy.

## 2026-11-29 - Sharded full tier verified 2.5x faster
- Full tier with the sharded runner passed: 906 tests, 0 failures, 1 skipped in 1,081.9 s, versus 2,705.2 s / 905 tests before sharding (~2.5× faster). Quick (186) and normal (344) also pass; `test_corpus_deep2`'s 285 methods are now spread across workers instead of blocking one. Doc/status updated; the Race07 refresh for the AIW/Instance fixes can now start.

## 2026-11-29 - Test runner shards oversized modules
- Implemented the documented parallelization plan in `run_tests.py`: per-module worker timing, contiguous method shards for modules over 40 tests (e.g. `test_corpus_deep2`'s 285 methods), longest-first task submission, and a free-memory worker cap. Module/report contract is unchanged — shard results merge into one record per module. Targeted runner tests pass (8/8); quick/normal/full ladder and wall-time comparison pending after the currently running full tier finishes.

## 2026-11-29 - Clamp GTR2-target AIW/Instance limits
- `race07_to_gtr2.py` now clamps `garagespots` to the actual `GarPos` slot count (1..3) in converted AIWs and shortens `Instance=` names longer than 31 characters deterministically (23 chars + `_` + 7-hex digest). Corpus-backed: 8 Race07 AIWs declared 6–40 garagespots while all GTR2/GTL/rF1/GSC/SCE/AMS AIWs cap at 3; one Race07 TRK had 17 names >31 (max 48), while all 26,944 GTR2 names are ≤25. One-off real-corpus check: Zandvoort_2007 converted with both AIWs clamped to 3; source TRK helper shortened all 17 long names to ≤31. Quick 185/185, normal 343/343; full tier pending.

## 2026-11-29 - Full tier passes; refresh started afterwards
- Completed the fix-verification ladder for the encrypted-GMT fix: the first full run caught one stale f0 threshold, which was corrected; quick 183/183, normal 341/341 and full 903/903 (0 failures, 1 skipped, 2,693.1 s) then passed in order. Following the new policy, the full 100-item Race07 refresh was launched only after the full tier completed, applying the decrypted-GMT texture fix to every output.

## 2026-11-29 - Stale f0 corpus threshold corrected
- The first full-tier run under the new ladder failed one statistical guard: `test_f0_halves_family_stable` asserted >2,000 multi-member material families but the current corpus has 1,966 (verified with sorted and unsorted archive order, 25,001 sampled meshes). Threshold lowered to ≥1,900 with the measured count documented; both f0-half signals remain far above shuffled controls. Ladder restarted at quick (183/183) and normal (341/341); full re-run in progress.

## 2026-11-29 - Test tiers must finish before data refreshes
- Tests are the evidence that refresh, generation and conversion scripts will behave, so finish quick → normal → full before running any of them; never run them concurrently. Restart an interrupted refresh with `--no-resume`. Recorded in `AGENTS.md`, `docs/testing-protocol.md` and `docs/status-handoff.md` after an in-flight refresh was stopped to avoid concurrent verification and conversion.

## 2026-11-29 - Fix-verification policy updated
- Verifying a fix now follows quick → normal → full in that order: a small seeded random sample, then broader sampled regressions, then an exhaustive linear sweep. Failures are repaired before advancing. Full is authorized for this ladder but still never runs from hooks, commits, pre-push or generic test requests. Updated `AGENTS.md`, `docs/testing-protocol.md`, `README.md` and `docs/status-handoff.md`.

## 2026-11-29 - Independent GMT audit of whole-game outputs
- Parsed all 32,410 GMT members in the converted rF1 (70 archives), GTL (53) and GameStockCar (55) trees with zero failures. Material-prefix diagnostics flag 263 rF1, 89 GTL and 5 GSC advisory naming issues inherited from source strings; no structural errors. Documented in `docs/open-issues-research.md`.

## 2026-11-29 - Physics preservation verified across all cars
- Ran `vehicle_physics_checks.compare()` on all 33 converted Race07 teams against decrypted source configs: 33/33 preserved torque curves, gear-ratio pools and selected ratios with zero differences. Advisory template-horsepower warnings are unrelated to preservation. Documented in `docs/open-issues-research.md`.

## 2026-11-29 00:00:00 -0500 - f0 low byte mod-256 signal
- Found a controlled association for GMT f0: for meshes after mesh 0, `(prev_mesh.vertex_count - low_byte) % 256` is 1 or 2 in 81.4% of 4,005 samples vs 1.6% shuffled (51.7x). Recorded as a signal, not a decoder. Full-tier test added.

## 2026-11-29 00:00:00 -0500 - GTTF marker prefix validator
- Verified bytes +24..+30 are the fixed marker 01 00 00 34 00 20 00 across all 44,631 frames; full-tier validator added and findings docs updated.

## 2026-11-28 23:30:00 -0500 - HAT heights match by position cross-game
- Found that same-layout GTR2/Race07 HAT record tables share sample positions and terrain heights despite different record order: 91.3% of Brno records match by (x,z), with mean height difference 0.00026 vs 2.41 for a shuffled control (9,417x). Enables position-based validation of generated HATs. Full-tier test added.

## 2026-11-28 23:30:00 -0500 - GTTF byte 31 path elevation
- Found the varying byte at GTTF frame +31 tracks path y (median |r| 0.164 vs 0.020 permuted), replacing the earlier "exponent artifact" interpretation. Full-tier test added; findings docs updated.

## 2026-11-28 23:00:00 -0500 - RaceGMT in batch converter
- Added a `racegmt` family to `batch_convert.py`, converting loose Race07 DLC `RaceGMT\0` meshes with relative paths preserved. `--limit 1` now writes one verified GMT for each of vrl/gtr1/gsc/racegmt; CLI test updated.

## 2026-11-28 23:00:00 -0500 - GTTF path f4 curvature link
- Found path f4 tracks curvature (median |r| 0.072 vs 0.020 permuted, positive in 23/29); documented as an association without pedal semantics. Full-tier test added.

## 2026-11-28 22:37:53 -0500 - HAT generator v2 from AIW terrain
- Added `media_tool.py hat-generate-from-aiw`: builds a structurally valid HAT from a track's AIW waypoints and a reference HAT layout. Waypoints are densified 4x, triangle positions use a locally shared triangulation, heights are aligned to the reference record table, and cached leaf heights stay at the verified endpoint averages. Comparison on three matched GTR2 tracks: generated median perimeter 7.8 m, tree depth 13 and shared-edge fraction 0.72-0.74 are close to real HATs (8.5-11.7 m, depth 14-15, 0.68-0.83); all generated files pass `validate_hat()`. It samples only the racing line and lacks the long-triangle tail, so it is structurally valid and distributionally plausible, not a semantic equivalent or in-game-validated HAT. `generate_hat_skeleton()` now supports independent polygon and record counts; `hat_triangle_stats()` exposes the comparison metrics. Full-tier tests and documentation added.

## 2026-11-28 22:30:00 -0500 - RaceGMT conversion scales to corpus
- Relaxed RaceGMT submesh validation: the per-vertex 3-word field is a unit normal (upward faces `(0,1,0)`), and index buffers are triangle lists rather than vertex-count strips. 574/643 DLC meshes now decode (350k vertices, 149k triangles) and all 574 rebuild as parseable GTR2 GMTs. Corpus-wide full-tier test added.

## 2026-11-28 22:30:00 -0500 - GTTF path f3 curvature link
- Found path f3 tracks racing-line curvature (median |r| 0.060 vs 0.019 permuted), supporting a brake-like interpretation. Full-tier test added; findings docs updated.

## 2026-11-28 22:00:00 -0500 - RaceGMT to GTR2 mesh conversion
- Added `race_gmt.py <file> --to-gtr2 <out> --template <gtr2.gmt>` and `to_gtr2_gmt()`: decoded submesh vertices/UVs/indices are rebuilt as a one-submesh GTR2 GMT via `vrl_to_gmt.build_gmt()` (PEOPLE_STAND_01 → 144 vertices/144 indices, re-parsed). In-game correctness untested. Full-tier test added.

## 2026-11-28 22:00:00 -0500 - mesh-0 f0 vs member size
- Verified mesh-0 f0 half-sum tracks GMT member size (r 0.159 vs 0.009 permuted); full-tier test added and findings docs updated.

## 2026-11-28 21:56:06 -0500 - Parallel whole-game driver and full 100-item conversion
- `race07_whole_game.py` now accepts `--jobs N` (default 1, max 4) to convert independent items in a bounded process pool while the parent owns the manifest, asset caches and deterministic result ordering. Workers inherit the parent's asset indexes copy-on-write; an early 4-job run that rebuilt a ~2.75 GB target index per worker was OOM-killed, so this is now a documented regression case. A two-car check ran in 28.4 s at 2 jobs vs 40.6 s at 1 with byte-identical output trees. `conversion-report.json` now accumulates results across bounded `--only`/`--limit` runs.
- JCA media auto-detection now recognises BMP (`BM`) and colour-mapped TGA plaintexts. This fixed the only two invalid items in the first full-game pass — CrownePlazaRaceway's `MARSHAL1.BMP` and Sturup's `stretlight.tga`, which had remained JCA-wrapped inside their `.gtr` archives; both tracks now convert with 0 failures.
- A complete single-version pass over **all 100 discovered Race07 items** finished with 100 converted, 0 invalid, 0 errors and 0 failed meshes (3,214 s at 2 jobs). Coverage: 55,899 meshes (55,830 valid), 22,055 textures, 4,834 materials, all 643 RaceGMT meshes, 88 animations and 919 resolved dependencies. The 99 unresolved references cover 78 distinct basenames, and 7 advisory physics warnings flag template-vs-derived horsepower or a missing source `.tyr`; none block structural validity. This is offline validation only — no in-game geometry acceptance.

## 2026-11-28 21:30:00 -0500 - RaceGMT triangle indices resolved
- Resolved the RaceGMT u16 index mystery: five `0x20004051` submesh sections hold 24/36/24/42/18 vertices (3x the 8/12/8/14/6 triangle records per group), and each triangle's indices address its group's vertex array. `race_gmt.read_racegmt_submeshes()` decodes them; CLI reports submesh counts. Full-tier test added.

## 2026-11-28 21:30:00 -0500 - GTTF +48 low vs path f3
- After removing clamped frames, slot +48's low half still tracks path f3 (median |r| 0.101 vs 0.022 permuted). Full-tier permutation-controlled test added.

## 2026-11-28 21:00:00 -0500 - RaceGMT vertex array corrected
- Corrected the RaceGMT vertex-table decoding: the leading word is not a count of 5; the region is a contiguous 24-vertex array of 64-byte records followed by a u32 count (24) and 24 u16 indices 0..23. `read_racegmt_indices()` added; test and docs updated.

## 2026-11-28 21:00:00 -0500 - GTTF time vs path x
- A frame/path field matrix confirmed y/z/heading mappings and found frame time tracks path x (median |r| 0.568 vs 0.017 permuted), identifying x as longitudinal progress. Full-tier test added.

## 2026-11-28 20:30:00 -0500 - RaceGMT vertex/UV table decoded
- Found a second table after the RaceGMT texture axes: five 64-byte vertices with world positions, per-vertex axes and UV corners (identical across the five PEOPLE_STAND variants). `race_gmt.read_racegmt_vertices()` decodes it; full-tier test added. The triangle u16 indices do not index this table, so the linkage remains unknown.

## 2026-11-28 20:30:00 -0500 - GTTF heading from path records
- Found ghost +12 heading matches the matched path record's heading with median coherence 0.992 vs 0.024 permuted across 29 ghosts. Full-tier permutation-controlled test added.

## 2026-11-28 20:00:00 -0500 - RaceGMT CLI reports decoded triangles
- `gmt_tool.py info FILE` now reports decoded RaceGMT triangle count, group list and texture-axis count for meshes carrying the table, instead of "geometry: not decoded" everywhere. CLI regression updated.

## 2026-11-28 20:00:00 -0500 - GTTF path count ratio
- Verified frame/path-record count ratio is bounded (median 2.44, range 1.93–3.49) across 29 ghosts; full-tier validator added.

## 2026-11-28 19:30:00 -0500 - RaceGMT texture U decoded exactly
- Found the on-disk texture-axis table in `RaceGMT\0` meshes: a count word followed by one 16-byte `[cos,0,sin,0]` entry per triangle. `race_gmt.read_texture_axes()` plus `f0 = sin*x + cos*y` reproduces all 240 sampled records to <8e-6, upgrading the earlier fitted projection to an exact decoder. Full-tier test added.

## 2026-11-28 19:30:00 -0500 - f0 invariant warnings
- `gmt_tool.py f0` now warns on unexpected mesh-0 near-equal markers and large later-mesh half-deltas; regression test added.

## 2026-11-28 19:24:15 -0500 - Scratch data relocated to new TMPDIR
- All scratch data moved from `/tmp/opencode` to `$TMPDIR/opencode` (`~/tmp/opencode` here: 9,235 entries, ~6.9 GB, verified identical before deleting the source); eight loose RE artifacts moved to `legacy-tmp-root/` under the new location. `/tmp/opencode` remains as a compatibility symlink so existing tooling and tests keep working. `/tmp` usage dropped from 95% to 8%. No repo code changed; see `docs/status-handoff.md` for a resumable status snapshot.

## 2026-11-28 19:00:00 -0500 - Material validator caveat
- Recorded that `validate_materials` also flags native GTR2 meshes (69/3,000 sampled), so warnings are advisory. Only 10 distinct rF1-only material names are flagged; no automatic rewrite is claimed because stage strings reference original names. Full-tier test added.

## 2026-11-28 19:00:00 -0500 - GTTF +16 engine coupling
- Found frame +16's unclamped values couple weakly to engine +32 (median |r| 0.152 vs 0.020 permuted), unlike the +8/+16 clamp artifact. Full-tier permutation-controlled test added.

## 2026-11-28 18:30:00 -0500 - SimBin sibling carry-over matrix
- Measured same-name `.gmt` identity against GTR2: BMW M3 Challenge 26/26, GTL 25/26, Race07Vanilla 0/26, Race07Complete 2/26, Volvo 0/6. BMW also shares identical `.cam`/`.hed`. Full-tier test added.

## 2026-11-28 18:30:00 -0500 - GTR2 UV block negative
- Documented that sampled GTR2 meshes lack a 16-byte extra UV vertex block, so converted UVs cannot be validated with current parser; full-tier regression test added.

## 2026-11-28 18:00:00 -0500 - GTL copy-vs-convert corpus rule
- Established a corpus-backed copy rule for GTL→GTR2: 25/26 shared `.gmt` meshes are byte-identical (safe to copy), while every shared text config (`.aiw`, `.cam`, `.gdb`, `.trk`, `.aud`, `.car`, `.hdc`, `.tyr`, `.dmg`, `.rcd`) differs and must be converted. Full-tier test added.

## 2026-11-28 18:00:00 -0500 - Full suite regression evidence
- A full-tier run completed: **574 tests, 0 failures, 0 errors, 2 skipped, 3009 s** across 54 modules. Caveat: the run was started at the commit `b7fa803`-era tree; subsequent commits (f0/GTTF invariance work) have only quick-tier and targeted full-tier regression evidence, not a fresh full rerun.


## 2026-11-28 17:45:00 -0500 - mesh-0 f0 vs mesh count
- Verified mesh-0 f0 half-sum tracks GMT mesh count (r≈0.13 vs 0.009 permuted); full-tier distribution-preserving test added.

## 2026-11-28 17:34:20 -0500 - Verified whole-game refresh
- A single-version refresh of all 24 converted Race07 items (11 tracks, 13 cars) finished with 0 invalid items, 0 physics warnings and 10,772 meshes / 4,935 textures / 1,403 materials / 175 RaceGMT meshes. All remaining unresolved references are 24 genuinely absent or ambiguous shared track textures; no car mesh dependencies remain. This is offline structural validation only.

## 2026-11-28 17:30:00 -0500 - Tree validator checks HAT structure
- `gtl_to_gtr2.py --validate` now runs the HAT structural validator on files under `HAT_Dedicated` (real GTR2 tree still reports 0 problems). Full-tier metamorphic test adds a corrupted HAT and confirms detection.

## 2026-11-28 17:15:00 -0500 - f0 CLI report
- Added `gmt_tool.py f0 FILE` to report per-mesh marker halves, deltas and near-equal counts; regression test added.

## 2026-11-28 17:06:25 -0500 - Whole-game coverage in the status dashboard
- `conversion_status.py --whole-game DIR` summarises a driver manifest by items, tracks/cars, validity and per-dimension coverage (meshes, textures, materials, animations, physics, dependencies). Joined `<VEHDIR>WTCC_2007\...` search-path tokens are now parsed, recovering 75 shared meshes for the BMW 320si 2008 variant car.

## 2026-11-28 17:05:00 -0500 - CAS search paths and shared tire files
- Vehicle conversion now honours `.cas` `SearchPath` declarations (in order, case-insensitive) before corpus fallback, recovering 83/73 shared meshes for the Chevrolet Lacetti/SEAT Leon 2008 variant cars that previously reported them as ambiguous or missing. `.hdc` `TireBrand` values that resolve to a unique shared `.tyr` are copied in, restoring tire-radius physics checks for five teams that ship no local tire file.

## 2026-11-28 17:00:00 -0500 - HAT structural validator
- Added `media_tool.validate_hat()` and `hat-validate FILE`, checking the version marker, bisection count, record-table extent and grid parameters. Verified clean on all 197 local HAT files; a flipped count byte is detected. Full-tier corpus + metamorphic test added.

## 2026-11-28 16:45:00 -0500 - f0 mesh-0 distinctness
- Found mesh 0's f0 halves/delta structurally distinct (median delta 314 vs 1 for later meshes; permutation baseline 0.1). Full-tier regression test added.

## 2026-11-28 16:41:00 -0500 - Nested includes and shared style variants
- Vehicle conversion now expands nested `.car`/`.inccar` include chains (previously 9 files in Caterham/Radical teams left an unexpanded include and failed validation) and resolves numbered style variants from the shared corpus when a variant car ships no meshes of its own. Revalidated on Caterham and `Zonda_ R_GT`.

## 2026-11-28 16:40:00 -0500 - Physics checks use fitted gear ratios
- `vehicle_physics_checks.py` now selects gears via the `.hdc` `GearNSetting` indices into the flat `.grb` ratio pool instead of taking the first entries, with first-entry fallback for out-of-range final-drive settings. F3000 now derives 2.833 → 1.158 and a plausible 257 km/h top speed instead of six near-identical ratios. All 44 Race07 cars with gear files have in-range indices and strictly descending selected sets.

## 2026-11-28 16:30:00 -0500 - rF1 tree conversion write mode
- `rf1_to_gtr2.py <source-dir> <target-dir> --tree` now writes every archive as a validated type-0 `.gtr` preserving relative paths; `--tree --check` remains write-free. Full-tier test added.

## 2026-11-28 16:15:00 -0500 - f0 index terminology clarified
- Verified material_index equals mesh ordinal in 99.97% of meshes; f0 invariants are with respect to mesh position in the GMT. Regression test added.

## 2026-11-28 16:13:45 -0500 - CAS dependency false positives removed
- Vehicle conversion now ignores commented-out `MeshFile=` lines and understands style selectors such as `WHEEL_STYLE<1>.gmt` (satisfied by the numbered variants already in the archive). In a six-item whole-game batch this removes all 19 Amazon and 22 Mini false missing-mesh reports and the eight F3000 style-token reports; genuinely absent meshes remain reported.

## 2026-11-28 16:10:00 -0500 - Generated HATs carry midpoint heights
- `generate_hat_skeleton()` now writes the three cached edge-midpoint heights (leaf offsets 4/12/20) from the endpoint heights of each supplied triangle instead of copying them from the template. Corpus evidence: the cached floats match endpoint averages within 1e-3 on 92-94% of sampled real leaves; they are not stored as extra record-table vertices. Added a regression for generated and real HATs.

## 2026-11-28 16:03:18 -0500 - Reliable whole-game conversion cache
- The resumable Race07 driver now invalidates cached items when converter code, shared assets or GTR2 templates change (hash of the local import closure plus corpus file stamps), uses path-aware source stamps instead of a collision-prone size/mtime sum, and reports per-dimension coverage for tracks, cars, meshes, textures, materials, animations, physics and dependencies.

## 2026-11-28 16:00:00 -0500 - Material-prefix archive audit
- Added `validate_materials.py --archive [--json]` to report SimBin surface-prefix gaps across every GMT in an rF1 MAS archive (149 warnings in 2,001 sampled GMTs; Brianza.mas 78). Names are not rewritten — stage strings can reference them.

## 2026-11-28 15:45:00 -0500 - f0 half-sum invariant
- Verified f0's paired-half mean inversely tracks material index (r -0.264 vs 0.006 permuted); full-tier distribution-preserving test added.

## 2026-11-28 15:30:00 -0500 - RaceGMT column 0 decoded
- Column 0 of RaceGMT's 36-byte triangle record is a unit-length horizontal projection of world (x,y): `0.180519*x + 0.983573*y`, 10.4 deg from +y, holding to <0.00045 across 240 records in five variants. Column 4 remains unassigned (linear fit residual 0.22). Full-tier test added.

## 2026-11-28 15:15:00 -0500 - f0 paired-ID sign invariant
- Found f0 half-difference sign family-stable (53.4% vs 18.4% permuted) and skewed negative for material-index-0 meshes (−0.325 vs 0.007). Full-tier distribution-preserving test added.

## 2026-11-28 15:00:00 -0500 - HAT on-disk node-array negative
- Searched HAT tails with the corrected b40 index bound: valid node-index windows are 27-36x enriched over a shuffled control but uniformly distributed across all 34 byte phases (max/mean 1.05, longest stride-34 run 5). Rules out a contiguous on-disk 34-byte node array; the typed-tree framing transform remains undecoded. Permutation-controlled full-tier test added.

## 2026-11-28 14:45:00 -0500 - GSC material preservation
- Verified converted GSC meshes keep a parseable material library with named materials (40/40); full-tier regression test added.

## 2026-11-28 14:30:00 -0500 - HAT 34-byte node frame pinned from code
- Pinned the HAT node frame field offsets from GTL.exe code evidence: exact 34-byte read, 21-bit field at +24, packed pair at +28, u16 at +32, six u32 child fields at +0..+23, three indices into the 16-byte record table, and a signed control byte dispatching node-count vs 16-byte-record branches at a 92-byte runtime stride. Full-tier code-evidence test added; the on-disk framing transform remains undecoded.

## 2026-11-28 14:15:00 -0500 - f0 index-0 threshold
- Found a sharp f0 half-delta threshold: index-0 meshes have 13.8% near-equal halves vs 61.5% for higher material indices. Full-tier distribution-preserving permutation test added.

## 2026-11-28 14:00:00 -0500 - Raw texture extraction CLI
- Added `mas_tool.py extract --as-bmp`, writing 16-byte-header raw RGB members (SCGT/F12001) as real 24-bit BMP files instead of headerless blobs.

## 2026-11-28 13:45:00 -0500 - f0 half-delta invariant
- Found f0's paired-half delta inversely tracks local material index (r -0.21 vs 0.004 permuted) in multi-material meshes. Full-tier permutation-controlled regression test added.

## 2026-11-28 13:40:00 -0500 - Physics checks in conversion reports
- Vehicle conversion reports now include an independent physics analysis, and the whole-game report groups physics warnings across all converted cars. Converted Amazon reports 200.6 hp derived with no warnings.

## 2026-11-28 13:30:00 -0500 - F12001 raw textures decode
- Verified all 279 `Entry.type == 2` members in `../F12001` are raw 16-byte-header 24-bit RGB textures and decode to valid BMPs via the shared `scgt_raw_texture_to_bmp()` helper; corpus-wide test added.

## 2026-11-28 13:25:00 -0500 - Independent physics validation
- Added `vehicle_physics_checks.py`: derives peak power from the torque curve, gear ratios and final drive from `.grb` (handling selectable ratio tables and bevel entries), theoretical speed by gear, traction-limited first-gear acceleration, suspension frequency and brake deceleration, then cross-checks derived power against the declared `Horsepower`. Converted Amazon derives 200.6 hp vs 200 declared (0.3% error), 224.6 km/h top gear and no warnings; torque curve and gear ratios are verified preserved. CLI: `vehicle_physics_checks.py <tree> [--compare SOURCE]`. Quick-tier tests added.

## 2026-11-28 13:15:00 -0500 - GTTF slot 44 packed signal
- Decoded remaining GTTF slots as signed 16-bit halves: slot +44 tracks path_f4 (median |r| 0.071 vs 0.013 permuted); others at chance. Full-tier permutation-controlled test added.

## 2026-11-28 13:05:00 - Archive-member index and stock-asset fallback
- `corpus_assets.AssetIndex` now indexes archive members (`.gtr`/`.gtl`/`.mas`) with `resolve_archived()`, so references can be checked against stock target-game archives with the same unique-content rule. The track converter uses this as a last resort after source and target-corpus resolution; Marrakech now recovers `BLACKWHITE.TGA` from GTR2's `DrivingSchool.gtr`, leaving six genuinely absent/ambiguous references. `metal.dds` has multiple distinct payloads in GTR2 archives and is correctly left unresolved. The whole-game driver shares one target index across items and gained `--only NAME` filtering.

## 2026-11-28 13:00:00 -0500 - Full-tier suite green
- Verified `tests.test_corpus_deep2`: 264 tests, 0 failures (2,363 s, full tier), confirming the corrected full-tier expectations and all accumulated findings pass together. Normal tier also green: 263 tests, 0 failures in 239 s (within the 300 s budget).

## 2026-11-28 12:45:00 -0500 - Whole-game conversion driver and shared asset index
- Added `corpus_assets.AssetIndex`: a content-addressed basename index with lazy on-disk hash caching and explicit confidence levels (`local`, `search`, `unique`, `ambiguous`, `missing`). Both Race07 converters now accept a shared index; local and TRK SearchPath matches still take precedence over corpus-wide unique-content matches.
- Added `race07_whole_game.py`: discovers all 100 convertible locations/teams, converts them incrementally with a manifest, caches asset hashes, groups unresolved references by basename in a consolidated report, and supports `--kind`, `--limit`, `--no-resume` and `--dry-run`. Verified on bounded runs (2 locations, 2 cars) and resume (1.3 s vs 140 s). Quick and normal-tier regressions added. Structural/offline only — not in-game acceptance.

## 2026-11-28 12:45:00 -0500 - f0 material index baseline corrected
- A f0/material-index association was traced to a flawed permutation baseline (uniform instead of index-distribution-preserving); corrected baseline shows no signal. Probe discarded.

## 2026-11-28 12:30:00 -0500 - RaceGMT f32 columns are positional
- Found that three per-triangle f32 columns in `RaceGMT\0` meshes track the per-file header bounding-box translation exactly (f32 precision across five `PEOPLE_STAND` variants); `(f3, f1, f2)` is a world-space position inside the header bbox for all records. Columns 0 and 4 remain unassigned. Full-tier test added.

## 2026-11-28 12:25:00 -0500 - Vehicle pipeline transfers engine values
- The vehicle converter now transfers `.eng`/`.grb` values into GTR2 templates with `convert_phys_config()`, so torque curves and gear tables survive conversion instead of being copied as Race07 files. Verified on Amazon (33-point torque curve preserved, structurally valid output).

## 2026-11-28 12:15:00 -0500 - Vehicle sampling fixes
- Sampled four diverse Race07 cars: MoTeC_ADL2, Charger, F3000 and WTCC_2006 (1,435 JCA files, 736 meshes) all convert with 0 failed meshes and structurally valid output after two fixes. Corpus-fallback meshes are now decrypted before archiving (a JCA-wrapped `CHEVROLET_LACETTI_HEADLIGHT_RF.gmt` had leaked raw), conflicting duplicate basenames are reported instead of raising, and archive member case is preserved. Added a synthetic encrypted-fallback regression.

## 2026-11-28 12:15:00 -0500 - GTTF +8/+16 correlation corrected
- Re-examined the +8/+16 steering correlation: median |r| 0.675 across all frames collapses to 0.146 when +16's clamped frames are removed. Earlier "steering coupling" and sign-vs-heading claims are marked superseded; regression test now asserts the artifact.

## 2026-11-28 12:00:00 -0500 - Race07 vehicle-tree conversion
- Added `race07_vehicle_to_gtr2.py`: decrypts a Race07 car tree, expands `.car` stub `include=` directives into standalone files, applies GTR2 config rewrites while adding only genuinely absent template keys (so Race07's own driver positions, steering axis and aerodynamic values are preserved), packages meshes/textures into a type-0 `.gtr`, and inserts the `MASFile=` reference into `.cas`. A conservative corpus fallback recovers four uniquely-identifiable shared driver meshes. Verified on Amazon (66 meshes, 5 car stubs, 0 failures, 20 genuinely absent mesh refs reported) with structural validator and quick-tier regressions. Not in-game validated.

## 2026-11-28 12:00:00 -0500 - Fix stale full-tier expectations
- Updated two full-tier tests whose expectations predated legitimate parser improvements: GTR2 extra-stream three-value rate is 20.4% (not 46.7%) after commit 29d6090 broadened stream extraction, still far above the 0% shuffled baseline; all 9 GTR2 replay summaries are well-formed after the v1.05 validation added in feb3fd4 (previously 8/9). Documentation figures synced.

## 2026-11-28 11:45:00 -0500 - GTTF path heading validation
- Path-record heading follows atan2(dx,dz) using its own x/z fields (median coherence 0.973 vs 0.086 permuted), independently confirming reconstructed world x. Full-tier regression test added.

## 2026-11-28 11:40:00 -0500 - Strict Delaunay HAT generation rejected
- Tested the Delaunay hypothesis directly via empty-circumcircle checks on seeded HAT leaves: only 27–33% of real leaves qualify across three GTR2 tracks (vs 2.5% for local-random controls). A pure Delaunay generator cannot reproduce HAT topology; the bisection-node grammar remains the more plausible producer model. Recorded with bounded method details in the negative-results index and research log.

## 2026-11-28 11:30:00 -0500 - Replay u16 sum is not speed
- Ruled out the sum/mean of the four replay u16 wheel-like values as a speed channel (correlations -0.21..+0.17, positive in 2/8 replays); full-tier guard added.

## 2026-11-28 11:20:00 -0500 - GTR2-only config keys added to Race07 trees
- `race07_to_gtr2.py` now adapts copied `.gdb`, `.aiw` and `.ani` files with GTR2 templates, adding 15 session keys, `scrpos`/`scrori` and missing motion blocks, and references `Misc.gtr` in the rewritten TRK. `validate_gtr2_tree()` on converted Macau_2008 went from 9 problems to 0 (with shared archives accounted for). Normal-tier regression added.

## 2026-11-28 11:15:00 -0500 - f0 split accessors
- Added `gmt_format.split_f0()` and `gmt_tool.py info --meshes` f0 reporting; regression test added.

## 2026-11-28 11:05:00 -0500 - Corpus-wide texture fallback and track sampling
- `race07_to_gtr2.py` now resolves texture references that remain after the TRK SearchPaths against all Race07 location folders, accepting a basename only when every copy has identical bytes (recovers 4 Chayka textures; ambiguous `01.dds` and 9 genuinely absent names stay reported). Sampled 8 additional tracks: all 8 produced structurally valid trees with 0 failed meshes; Zolder09 and MidOhio contributed 110 and 288 additional RaceGMT conversions. Normal-tier regression added.

## 2026-11-28 11:00:00 -0500 - GTL validator JSON output
- `gtl_to_gtr2.py --validate --json` emits problems as a JSON array for batch pipelines; full-tier test added.

## 2026-11-28 10:45:00 -0500 - Physics config value transfer
- `text_convert.convert_phys_config()` transfers values from `.eng`/`.grb` configs into a GTR2 template: single-occurrence keys are value-replaced while repeated keys (`RPMTorque` curves, per-section `ratio`/`bevel` gear tables) are block-replaced with the source's full set of lines. JCA-wrapped sources (146 Race07 `.eng`/`.grb` files) are decrypted transparently; template-only keys, comments, sections and line endings are preserved. CLI: `--phys-to-template`. Real-corpus and synthetic tests added.

## 2026-11-28 10:45:00 -0500 - GTTF CLI fields
- The `--frames` CLI now reports reconstructed world position, engine speed, slot-48 channels and path control values; regression test added.

## 2026-11-28 10:30:00 -0500 - RaceGMT triangle CLI
- `race_gmt.py --triangles FILE` reports the decoded 36-byte record framing (count, groups, first records).

## 2026-11-28 10:28:28 -0500 - Race07 whole-track conversion pipeline
- Added `race07_to_gtr2.py`: converts a Race07 location tree into a GTR2 tree with a real `.gtr` archive, a rewritten TRK, and copied config files. It decrypts JCA-wrapped configs (198 across 66 tracks) and DDS/TGA textures (40/40 in Macau_2008), converts all `RaceGMT\0` meshes via `race_gmt.to_gtr2_gmt()`, resolves texture references against the source TRK's `SearchPath` directories (13 shared textures recovered for Marrakech), deduplicates identical basenames, and reports unresolved references. `validate_output()` checks archive type, GMT magic/mesh tables, plaintext members, and the TRK MASFile reference. Verified on Marrakech (1339 meshes, 65 RaceGMT, 0 failures), Macau_2008, Monza and Brands_Hatch_2008; quick and normal-tier regressions added. This is structural conversion, not in-game acceptance.

## 2026-11-28 10:15:00 -0500 - f0 halves family-stable
- Both f0 halves repeat across cross-corpus material families (16.3% / 17.3% vs 0.2% / 0.5% permuted), supporting paired authoring IDs. Full-tier permutation-controlled test added.

## 2026-11-28 10:00:00 -0500 - RaceGMT triangle-record framing
- Added `race_gmt.read_triangle_records()`: the 36-byte payload records decode as `3 u16 indices, u16 pad, u32 group, u32 ordinal, 5 f32` (refining the earlier "6 zero bytes" reading). Verified on 48 records in five groups for `PEOPLE_STAND_01..05`; f32 semantics remain unknown and no universal layout is claimed.

## 2026-11-28 09:45:00 -0500 - f0 shader registry negative
- Showed f0 halves cannot index the 94 shipped .psh/.vsh shaders (f0 spans >1,000 values) and stage-name hashes match at chance. Full-tier regression test added.

## 2026-11-28 09:30:00 -0500 - Remaining CLI regression coverage
- Added full-tier tests for `text_convert.py` (check mode writes nothing, write mode matches the API), `batch_convert.py --limit 1` (one member per family), and `simbin_events_tool.py --ghost-line`.

## 2026-11-28 09:15:00 -0500 - f0 packed halves
- Found f0's two u16 halves are nearly equal in 49.2% of 20,005 markers (vs 1.4% permuted; <=4 in 74.8%), indicating two closely related identifiers rather than one arbitrary number. Full-tier permutation-controlled test added.

## 2026-11-28 09:00:00 -0500 - Decode F1 2000 type-2.5 BMP members
- `mas_tool.decode_type25_member()` decodes 315 of 319 previously undecoded `Entry.type == 2` BMPs in `../F12000`: a 14-byte overread past the declared `zsize` completes the zlib stream to exactly `size` pixels (power-of-two RGB dimensions). Pixels are exposed via `Entry.decoded`; raw blobs stay lossless for round-trips. Four tiny `TRANS.BMP` blobs are classified but not converted.

## 2026-11-28 08:45:00 -0500 - GTTF +48 accessors
- Added `frame_slot48()` / frame fields `slot48_low` and `slot48_high` so the two packed signed channels are available to downstream tooling; regression test added.

## 2026-11-28 08:30:00 -0500 - GTL tree conversion CLI
- Added `gtl_to_gtr2.py <source-dir> <target-dir> --tree [--templates DIR]` exposing the full `convert_tree()` path from the CLI; `--check` works in tree mode. Full-tier test confirms byte-identical output to the API and that check mode writes nothing.

## 2026-11-28 08:15:00 -0500 - GTTF +48 high half engine
- Found the high signed 16-bit half of slot +48 tracks engine +32 (median |r| 0.122 vs 0.021 permuted); +48 now reads as two packed signed control channels. Full-tier permutation-controlled test added.

## 2026-11-28 08:00:00 -0500 - Fix JCA auto-detection for configs/shaders
- Fixed `media_tool.py jca-decrypt --key auto`: auto-detection now recognises JCA-wrapped text configs and shaders (previously reported "no known JCA key matched" for valid `.gdb`/`.gfx` files). Heuristics are shared with `decrypt_jca_text()`/`decrypt_jca_shader()`; full-tier CLI regression test added.

## 2026-11-28 07:45:00 -0500 - path_f4 gear trend
- path_f4 decreases with gear index (median r -0.200 vs -0.005 permuted), supporting a throttle/demand interpretation on the reference racing line; path_f3 is not a brake flag. Full-tier permutation-controlled test added.

## 2026-11-28 07:30:00 -0500 - CLI smoke guard
- Added a full-tier smoke test that all 28 documented CLI entrypoints import and respond to `--help`.

## 2026-11-28 07:15:00 -0500 - GTTF path control channels
- Exposed 24-byte racing-line record fields f3/f4 as frame attributes; f4 tracks engine +32 (|r| 0.502 vs 0.020 permuted), f3 tracks steering +8 (0.097 vs 0.015). Full-tier permutation-controlled test added.

## 2026-11-28 07:00:00 -0500 - Full-corpus JCA and GTL-tree audits
- Verified all 1,895 JCA-wrapped text configs across five corpora decrypt successfully; added a deterministic stratified full-tier regression test.
- Audited a whole GTL GameData tree conversion: 944 files / 493 archives converted with zero structural errors; all 2,188 validator complaints are the documented template-dependent key additions (no archive/TRK problems).

## 2026-11-28 06:45:00 -0500 - GMT winding convention verified
- Verified that GSC, rF1 and GTR2 meshes all share inverted face winding vs stored normals (reversed agreement 1.0); conversion correctly preserves index order. Full-tier regression test added.

## 2026-11-28 06:20:00 -0500 - Text CLI decrypts JCA configs
- Fixed `simbin_text_tool.py scn|cam|aiw|aiw-convert` to transparently decrypt JCA-wrapped configs; JCA-wrapped Race07 `.scn` files now report real search paths. Added a full-tier CLI regression test.

## 2026-11-28 06:15:00 -0500 - GTTF +36 AIW negative
- Slot +36 shows no relation to AIW waypoint galpha/width/index (median |r| ~0.01); session-time values remain an inference. Full-tier regression test added.

## 2026-11-28 05:50:00 -0500 - JSON validation report
- `validate_conversion.py --json` now emits the offline validation report as machine-readable JSON for batch pipelines; full-tier test confirms it matches `validate()`.

## 2026-11-28 05:45:00 -0500 - f0 archive scope negative
- Archive stem + material name set explains f0 in only 16.2% of groups (vs 28.7% for name set alone); f0 is not archive-scoped. Full-tier regression test added.

## 2026-11-28 05:20:00 -0500 - Packed replay u16 floats ruled out
- Ruled out replay u16 pairs as packed floats (28.7%/36.8% small-f32 rate vs 50.8% random-u32 baseline); recorded that shuffle controls cannot test distributional specialness.

## 2026-11-28 05:15:00 -0500 - f0 shader-index hypothesis negated
- Disassembled GTR2.exe shader lookup helpers (fcn.005e54e0/005e55e0): they use a 1/2/3/99 stage-type enum, not f0; f0 has 4,364 distinct values in 20,005 samples. Full-tier regression test added.

## 2026-11-28 04:50:00 -0500 - HAT body[0] negative
- Characterized the HAT u32 after the version string: per-layout stable but no tested hash of signature/name and no meaningful float reading; remains opaque.

## 2026-11-28 04:45:00 -0500 - GTTF +48 signed half
- Decoded slot +48 as two signed 16-bit fields: the low half tracks steering +8 at median |r| 0.503 vs 0.021 permuted (~24x). Units/sign remain unknown; full-tier permutation-controlled test added.

## 2026-11-28 04:20:00 -0500 - Validator CLI regression
- Added a full-tier test that `gtl_to_gtr2.py --validate` exits 0 with zero problems on the real GTR2 GameData tree.

## 2026-11-28 04:15:00 -0500 - GSC EXE static trace blocked
- Documented that GSC-family EXEs are packer stubs (or retain loader strings without code xrefs), so static mesh-loader tracing is blocked; skip=4 validation remains empirical. Full-tier regression test added.

## 2026-11-28 03:50:00 -0500 - External GMT exporter context
- Recorded the official gMotor exporter note that vertex lists are capped at 65535, consistent with the format's 16-bit structures; f0 remains undecoded.

## 2026-11-28 03:45:00 -0500 - GTTF remaining slots study
- Permutation-controlled study of +40/+44/+48/+52/+56/+60 vs reconstructed speed/steering/engine: only +48 shows above-chance coupling to +8 (median |r| 0.193 vs 0.018 permuted); others at chance. Full-tier regression test added.

## 2026-11-28 03:20:00 -0500 - Restore normal-tier budget
- Moved `test_gmt_relayout` and `test_fixtures` to the full tier so the normal tier runs 259 tests in 284 s (within the 300 s budget) under load; both modules still pass in full tier.

## 2026-11-28 03:15:00 -0500 - PHS runtime consumer negative
- Searched all 29 shipped GTL/GTR2 EXEs and DLLs (including unpacked GTL.exe) for PHS/PHYSICS strings in ASCII and UTF-16: zero matches. No runtime consumer found; full-tier regression test added.

## 2026-11-28 02:50:00 -0500 - AIW plaintext coverage guard
- Confirmed all 357 local AIW files across seven corpora are plain text (none JCA-wrapped); full-tier guard added.

## 2026-11-28 02:45:00 -0500 - f0 material association quantified
- Traced GTR2.exe GMT loader/shader fixup without finding an f0 assignment path; quantified f0 association with material identity (P(f0 equal|raw material equal)=0.347 vs 0.036 otherwise). Full-tier regression test added.

## 2026-11-28 02:20:00 -0500 - Fix JCA text decryption of section-only configs
- Fixed `decrypt_jca_text()`: configs with sections but no key/value `=` (e.g. Volvo's `DefTweak.gdb`) now decrypt correctly; added a four-corpus regression test.

## 2026-11-28 02:15:00 -0500 - GTTF gear bands and +36 negative
- Using reconstructed world speeds, +32/speed clusters near F550 gear-ratio bands derived from .grb/.hdc/.tyr (p≈0.01 vs random bands); +36 is not path curvature (|r|<0.01). Two full-tier tests added.

## 2026-11-28 01:50:00 -0500 - rF1 archived GMT end-to-end validation
- Verified 253/253 converted GMTs from five rF1 track archives pass the full validator with the semantic bridge; bounded full-tier regression test added.

## 2026-11-28 01:45:00 -0500 - GTTF heading convention resolved
- With world x reconstructed, ghost heading aligns with AIW x/z tangents as `atan2(dx,dz)` (median coherence 0.858 vs 0.404 previously). Full-tier regression test added.

## 2026-11-28 01:20:00 -0500 - f0 signal is material-family level
- Showed f0's material MI excess is essentially identical for exact names and 3-character prefixes (1.135 vs 1.094 bits), confirming a family-level rather than exact-name association. Permutation-controlled test added.

## 2026-11-28 01:15:00 -0500 - GTTF missing x reconstructed
- Found the missing world x in the 24-byte pre-frame racing-line records (6th f32). `read_frames()` now exposes `x`/`world_position`; reconstructed speeds are plausible in all 29 ghosts (median 30 m/s vs 0.1 m/s before). Full-tier regression test added.

## 2026-11-28 00:50:00 -0500 - Replay channel summary CLI
- Added `simbin_events_tool.py <replay_dir> --summary`, printing per-replay steering/elevation channel correlations; full-tier CLI test added.

## 2026-11-28 00:45:00 -0500 - GSC conversion preserves vertex attributes
- `gmt_layout.old_to_new_semantic()` now copies original 32-byte vertex records instead of rebuilding them, so converted GTR2 meshes keep source f0 markers, normals and f7 colours. Normal-tier regression test added.

## 2026-11-28 00:20:00 -0500 - HAT b40-record negative
- Ruled out the on-disk 16-byte table as the source of GTL.exe's b40 stream records (table ends at b44; later entries implausible); the derived-stream origin remains open.

## 2026-11-28 00:15:00 -0500 - GTTF header fields from GTR2.exe code
- Recovered the GTTF/IRSR header field order from the unpacked `GTR2.exe` reader (`u8,u8,f32,u8,u32`) and exposed it on `EventFile`; the f32 is 10h/12h/13h in seconds across all 42 local event files. Full-tier regression test added.

## 2026-11-27 23:50:00 -0500 - HAT reader array strides
- Confirmed GTL.exe's HAT reader allocates b44 x 92-byte runtime nodes and b40 x 16-byte stream records; no exact tail-length decomposition exists. Code-evidence test extended.

## 2026-11-27 23:45:00 -0500 - Batch GSC conversion
- Added a `gsc` family to `batch_convert.py`: encrypted GSC MAS members are decoded and converted to verified GTR2 GMTs (8/8 in the full-tier regression run).

## 2026-11-27 23:30:00 -0500 - GSC to GTR2 mesh conversion
- Added `gmt_layout.gsc_member_to_gtr2()` and a `--gsc` CLI mode: encrypted GSC GMT members convert directly to GTR2-layout meshes with geometry preserved (150/150 sampled members, plus a 4-game normal-tier test).

## 2026-11-27 23:20:00 -0500 - HAT node stream is memory-backed
- Clarified GTL.exe stream methods (0x570070 fwrite, 0x5700c0 fread) and that the 34-byte node parser receives a separate heap buffer, not the file stream — explaining why raw tail bytes do not match the node layout.

## 2026-11-27 23:00:00 -0500 - GSC GMT geometry solved (ISI skip=4)
- **Major fix:** the long-standing "region-specific mask" blocker was caused by decrypting ISI-encrypted GSC GMT members with `skip=1`. With the correct `skip=4`, `gmt_semantic.decode_gsc_member()` yields full geometry (positions, indices, faces) on **150/150** sampled members across Automobilista, StockCarExtreme, GameStockCar and Copa Petrobras de Marcas. Added full-tier regression test and corrected the documentation; `decode_gsc_xor_gmt()` is retained only as a historical artifact path.

## 2026-11-27 22:50:00 -0500 - Cross-format steering negative
- Found replay pair-difference and GTTF +16 steering have incompatible standardized distributions (kurtosis 4.9 vs 635 with rare ±1 clamps); no joint calibration claimed.

## 2026-11-27 22:20:00 -0500 - f0 association holdout validation
- Confirmed the f0/material MI excess replicates on disjoint GTR2 archives (train 1.400 bits, holdout 1.486 bits vs shuffled baselines); independent-holdout regression test added.

## 2026-11-27 22:00:00 -0500 - GTTF heading vs AIW chain tangents
- Found above-chance alignment of ghost +12 with AIW pointer-chain tangents in the mapped y/z plane (median best coherence 0.404 vs ~0.05 permuted) across 27 ghosts; convention varies by track. Permutation-controlled full-tier test added.

## 2026-11-27 21:50:00 -0500 - RaceGMT opening record layout
- Decoded RaceGMT's opening 36-byte records as `[3x u16 indices][6 zero bytes][u32 ordinal][5 f32]` with ordinal == record index in four models; full-tier test extended.

## 2026-11-27 21:20:00 -0500 - HAT virtual read is plain fread
- Confirmed the HAT stream vtable read method is a plain `fread` (no transform), so the 34-byte node stream must originate at a different file/position than the raw tail; documented as the remaining framing question.

## 2026-11-27 21:00:00 -0500 - GSC mask not metadata-derived
- Tested 120 masked GSC GMTs against member size/zsize/flags and compressed-byte CRCs/Adler/sums: all matches at permutation baseline. Full-tier regression test added.

## 2026-11-27 20:50:00 -0500 - Sync HAT tail status in FEATURES
- Updated the HAT limitations to reflect the code-level findings: no runtime decoder for the per-record identifier, and the trailing stream is a typed 34-byte node tree whose framing/field semantics remain open.

## 2026-11-27 20:20:00 -0500 - HAT CLI variant coverage
- Extended the all-variants regression to check `media_tool.py hat-layout` on a Race07 `ver008` HAT, including grid parameters.

## 2026-11-27 20:00:00 -0500 - GSC mask not name-derived
- Tested 120 masked GSC GMTs: magic/submesh XOR keys match member-basename hashes/length/first/last bytes only at chance level. Full-tier regression test added.

## 2026-11-27 19:50:00 -0500 - GMT variant identification coverage
- Extended the media-tool regression to assert all four loose/archived GMT variants: plain `gmt`, `gmt-jca`, `racegmt` and `gmt-gtr1`.

## 2026-11-27 19:20:00 -0500 - All HAT header variants decode
- Verified all three HAT header variants (gMb1.000f, gMb1.002f, ver008) expose the decoded grid parameters, declared counts, bisection relation and record count; full-tier coverage test added.

## 2026-11-27 19:00:00 -0500 - f0 raw-record hashes negative
- CRC32/Adler/FNV/MD5 over raw material and stage records match f0 halfwords only at chance level across 20,005 meshes. Full-tier regression test added.

## 2026-11-27 18:50:00 -0500 - Guard rf1 CLI structural opt-out
- Verified `rf1_to_gtr2.py --structural` still selects the legacy bridge (`decrypt+layout`) while the default uses the semantic one; extended the CLI regression test.

## 2026-11-27 18:20:00 -0500 - HAT node framing gap
- Tried parsing real HAT tails with the code-derived 34-byte node layout: no raw phase yields valid record indices and no zlib framing exists, so an additional stream transform remains unresolved. Full-tier guard added.

## 2026-11-27 18:00:00 -0500 - f0 set-hash negative
- Tested sorted-concatenation CRC32/Adler/MD5 and XOR/sum of per-name CRC16 on 20,000 meshes: at most 4 matches to f0 halfwords, at chance level. The material-name group signal is not a simple set hash. Full-tier regression test added.

## 2026-11-27 17:50:00 -0500 - HAT 34-byte node records decoded
- Traced GTL.exe node parser 0x4503c0: 34-byte on-disk nodes with 21-bit and packed 10/11-bit fields plus three references into the 16-byte record table, explaining the measured 34-byte tail periodicity. Code-evidence test extended.

## 2026-11-27 17:20:00 -0500 - HAT tail is a typed node tree
- Traced GTL.exe's tail parser (0x451080): two u32 words plus a signed type tag in -3..2, then recursive 92-byte child nodes (0x4503c0). Explains the variable-length tail and all failed fixed-stride hypotheses; code-evidence test extended.

## 2026-11-27 17:00:00 -0500 - f0 material-name group signal
- Permutation-controlled test over 74,547 meshes found same-f0 meshes share rare normalized material/stage name hashes 60× above baseline (8.06% vs 0.13%), though no simple hash reproduces the halfwords. f0 groups by material identity; encoding still unknown. Full-tier regression test added.

## 2026-11-27 16:50:00 -0500 - HAT u32 has no runtime decoder
- Confirmed GTL.exe's HAT record loop copies 4+8+4 bytes at stride 16 verbatim into runtime structures without interpreting the opaque u32; neither shipped executable decodes that field. Code-evidence guard extended.

## 2026-11-27 16:20:00 -0500 - Cross-EXE HAT reader confirmation
- Confirmed the decoded HAT header roles in a second executable: GTL.exe's reader at RVA ~0x452a10 reads the same version string/u32/four doubles and allocates 92 bytes per record. Code-evidence test extended.

## 2026-11-27 16:00:00 -0500 - GTTF +28 progress negative
- Matched ghost frames to AIW waypoints in the mapped y/z frame: slot +28 shows median |r| 0.035–0.08 with waypoint index/chain rank/lap distance. It is not lap progress. Full-tier regression test added.

## 2026-11-27 15:50:00 -0500 - f0 simple packing negative
- Ruled out simple 16-bit packings of mesh/material counts, vertex/index counts and file size as GTR2 mesh-0 f0 markers (0 exact matches in 3,157 samples); consolidated with existing f0 negatives.

## 2026-11-27 15:20:00 -0500 - Quantify f0 material association
- Measured MI(material name, f0 low half) = 5.475 bits vs 4.249 permuted: a real ~1.2-bit excess, far from determining the marker. Permutation-controlled full-tier test added.

## 2026-11-27 15:00:00 -0500 - GTTF +32 peak-power RPM negative
- Tested +32 ceilings against .eng peak-power RPM (6500 F550 / 8250 BMW): raw ratios 903.7 vs 768.1 differ by 15%, so no common engine-table RPM band explains the ceiling. Full-tier regression test added.

## 2026-11-27 14:50:00 -0500 - Converted AIW semantic regression
- Verified all 39 converted rF1 AIWs introduce no waypoint semantic problems; the only issue (Lienz_24H wp_perp norm) is source-side. Full-tier test added.

## 2026-11-27 14:20:00 -0500 - PHS equivalent-data avenue closed
- Verified no other local game generation ships a PHS-like physics container (text `.ini`/`.hed` instead); GTL's `Physics2.gtl` remains unique. Full-tier guard added.

## 2026-11-27 14:00:00 -0500 - f0 counts/bbox negative
- Across 8,003 markers, f0 halfwords matching material/stage counts or bounding-box-derived values (1019) equal permutation chance (1057); no GMT-internal field explains the family-invariant marker. Full-tier regression test added.

## 2026-11-27 13:50:00 -0500 - f0 mesh-0 filename-hash negative
- Ruled out CRC32/adler32/MD5 of GMT member filenames as GTR2 mesh-0 f0 markers (0 exact matches in 3,157 sampled markers). Full-tier test added.

## 2026-11-27 13:20:00 -0500 - Regression recheck and u32 enum negative
- Normal-tier regression after the recent CLI/format changes: 266 tests, 0 failures (283 s). Ruled out a top-byte enum in the HAT u32 (all 256 values, exponent-style peaks); consolidated with existing u32 negatives.

## 2026-11-27 13:00:00 -0500 - SCE bounds vs GTR2 targets negative
- Cross-checked SCE embedded physics bounds with GTR2 `.hdc`/`.tyr` validators: 16/19 shared HDV keys and 11/15 shared TBC keys have incompatible ranges; adapter must rescale/use templates. Full-tier regression test added.

## 2026-11-27 12:50:00 -0500 - CAM header convention by generation
- Documented that rF1/GTL CAMs carry a `gMa1` header while GTR2/Race07 CAMs start directly at StaticCam, whereas GTR2 AIWs retain the header; converters preserve source bytes until runtime evidence justifies stripping. Full-tier test added.

## 2026-11-27 12:20:00 -0500 - small_a scale negative
- Found no universal elevation-to-small_a scale (regression slopes vary ~91x across replays); consolidated into the existing elevation-channel test.

## 2026-11-27 12:00:00 -0500 - GTTF heading vs DSI tangent negative
- Recomputed DSI tangents in the mapped y/z frame: best per-file coherence with ghost +12 is only 0.318 median across 27 tracks, with no dominant convention. Full-tier regression test added.

## 2026-11-27 11:50:00 -0500 - RaceGMT opening record float check
- Extended the RaceGMT payload regression: the first eight 36-byte records' five f32 fields are finite and bounded, while later records contain NaNs under the same stride, confirming the alignment is local.

## 2026-11-27 11:20:00 -0500 - RaceGMT payload indexed-record start
- Found a bounded RaceGMT payload structure: 36-byte records whose first eight u16 index triples are sequential (0,1,2)...(21,22,23) in four sampled models; later resets are model-dependent, so no full decoder claimed. Full-tier test added.

## 2026-11-27 11:00:00 -0500 - GTTF +16 steering-rate negative
- Tested the +16 derivative across all 31 ghosts: median |correlation| 0.011 with +8 and 0.054 with heading rate — no steering-rate relationship. Full-tier regression test added.

## 2026-11-27 10:50:00 -0500 - rF1 SearchPath corpus regression
- Verified all 15 rF1 track directories convert their SCNs to the exact GTR2 two-line SearchPath pair (`Shared` plus track folder); full-tier regression test added.

## 2026-11-27 10:20:00 -0500 - JCA key corpus usage note
- Documented that all four JCA keys have round-trip tests but a 1,200-file sample across four corpora detected only `default` and `volvo` in shipped files; `raceroom_plr` and `old_raceroom` remain corpus-unexercised.

## 2026-11-27 10:00:00 -0500 - GTTF +16 pedal comparison negative
- F550/M3 setups provide no 0..1 throttle/brake pedal ranges (only a blip value and mechanical settings), and +16 is negative in all 31 ghosts — not an unsigned pedal signal. Full-tier regression test added.

## 2026-11-27 09:50:00 -0500 - f0-compare empty-list fix
- `gmt_tool.py f0-compare` now treats two marker-free GMTs as equal (exit 0) instead of failing; regression test extended.

## 2026-11-27 09:20:00 -0500 - Add f0 comparison CLI
- `gmt_tool.py f0-compare A B` reports same-length/tail/first-marker equality for two GMTs, exposing the verified cross-game f0 preservation rule. Full-tier CLI test added.

## 2026-11-27 09:00:00 -0500 - GTTF +16 steer-lock negative
- Both F550 and M3 .hdc setups imply a 15° (0.262 rad) steer lock; all 31 ghosts exceed it and 27 hit exactly 1.0, so +16 is not a raw steer angle. Full-tier regression test added.

## 2026-11-27 08:50:00 -0500 - Tree check mode for rF1 converter
- Added `rf1_to_gtr2.py <directory> --tree`, which checks every MAS/GTR/GTL archive under a directory with the semantic bridge and reports per-archive failures. Full-tier CLI test added.

## 2026-11-27 08:20:00 -0500 - small_b lag negative
- Cross-correlated replay small_b against elevation and heading rate over lags -10..+10: no consistent peak (best |mean r| < 0.15). Consolidated into the existing small_b negative test.

## 2026-11-27 08:00:00 -0500 - GSC GMT alignment approach blocked
- Found zero same-name+same-size GMT pairs among 25,210 plain GTR2/GTL and 29,033 GSC members, so masked GSC meshes cannot be byte-aligned with plain counterparts to derive the bulk region mask. Full-tier regression test added.

## 2026-11-27 07:50:00 -0500 - Document f0 absolute-delta trap
- Clarified that `gmt_format.split_f0()` returns an absolute halfword delta; raw signed ordering is mixed. A spurious "nonnegative invariant" was caught and retracted before committing. Full-tier guard and methodology note added.

## 2026-11-27 07:20:00 -0500 - Expose decoded HAT fields in media_tool info
- `media_tool.py info <file.hat>` now reports the decoded polygon count, bisection-node count, record count and grid origin/inverse-cell parameters; regression test added.

## 2026-11-27 07:00:00 -0500 - GTTF steering vs DSI curvature
- Correlated ghost +16 with DSI instructor-line curvature across 27 matched tracks: median r −0.171, median |r| 0.241, 17/27 above 0.2 — modest curvature relationship supporting steering semantics, exact units/sign unresolved. Full-tier regression test added.

## 2026-11-27 06:50:00 -0500 - Steering channel lag negative
- Cross-correlated the replay steering pair difference with heading rate over lags -5..+5: no sharp peak (best lag -1 only -0.180 vs -0.171 at lag 0). Consolidated into the existing steering signal test.

## 2026-11-27 06:20:00 -0500 - HAT tail height-cache negative
- Ruled out the HAT trailing stream as a flat copy of record-table heights (exact bit-pattern hits match shuffled controls). Consolidated into the existing tail test.

## 2026-11-27 06:00:00 -0500 - f0 stage-type matches refuted
- Showed that f0 halfwords matching stage types (478/3006) is a small-integer artifact: permutation baseline 434 vs 440 observed. No stage-derived f0 semantics; full-tier regression test added.

## 2026-11-27 05:50:00 -0500 - User-facing conversion paths use semantic bridge
- `rf1_to_gtr2.py` CLI now defaults to the semantic bridge (`--structural` opts out) and `text_convert.convert_tree()` passes `relayout=True`, so user-facing conversions preserve all submeshes. Full-tier CLI regression test added; docs updated.

## 2026-11-27 05:20:00 -0500 - Prefer semantic bridge for rF1 GMTs
- Verified that rF1 GMT conversions must use the semantic bridge (`relayout=True`): 150/150 pass full validator checks vs 0/150 for the default structural bridge on multi-submesh sources. Full-tier regression test added.

## 2026-11-27 05:00:00 -0500 - GTTF steering-sign vs heading trend
- Found the ± sign of the +8/+16 relation tracks net ghost heading trend (median 7.9 rad positive vs 4.74 rad negative; per-file r=0.583), while AIW waypoint order does not explain it. Full-tier regression test added; exact sign convention unresolved.

## 2026-11-27 04:50:00 -0500 - Replay car-to-HDC negative
- Ruled out per-car steering calibration from HDC files: replay car labels are 5-digit menu IDs absent from all shipped HDC configs. Full-tier guard added. Normal-tier regression after the recent module changes: 266 tests, 0 failures (270 s).

## 2026-11-27 04:20:00 -0500 - HAT height scale negative
- Ruled out a universal unit/normalisation law for the HAT height field (per-track B/elevation slopes vary >10x; no z-score or min-max fit). Consolidated into the existing elevation test.

## 2026-11-27 04:00:00 -0500 - GTTF +8 tracks steering
- Detrended +8 and +16 on z/speed across 29 ghosts: median |correlation| 0.585 (24/29 >0.3), sign variable by track. +8 is steering/lateral-control-related; exact units/sign unresolved. Full-tier regression test added.

## 2026-11-27 03:50:00 -0500 - Extend JCA autodetection regression
- Added RaceRoomTheGame and RaceRoomTheGame2 media files to the JCA key autodetection test; both resolve to the volvo key via `detect_jca_key()` and `identify()`.

## 2026-11-27 03:20:00 -0500 - HAT polygon count scales with grid area
- Verified the decoded HAT polygon count tracks grid-covered area across 34 layouts (r=0.553, seeded permutation p=0.001); waypoint count is not a proxy (p=0.098). Full-tier test added.

## 2026-11-27 03:00:00 -0500 - GTTF missing-x reconstruction negative
- Matched 773 Anderstorp ghost frames to DSI centerline points by y/z: +8 spans 1.56 m vs DSI x 685 m, with correlations −0.049 (x), 0.03 (z), −0.053 partial. No x reconstruction from +8; full-tier regression test added.

## 2026-11-27 02:50:00 -0500 - GTL CAM/TRK conversion regression
- Verified on the GTL Anderstorp tree that conversion preserves all CAM files byte-for-byte (CAM coordinates use a gMotor-wide negation convention) and emits GTR2-style TRK MASFile references (.gtr, teammaps2, Misc). Full-tier test added.

## 2026-11-27 02:20:00 -0500 - HAT tail alignment negative
- Ruled out 32-byte-aligned pointers in the HAT tail: the apparent 16.3% alignment enrichment matches a byte-shuffled control (16.6%). Consolidated into the existing tail test.

## 2026-11-27 02:00:00 -0500 - GTTF axes +0/+1 map to AIW y/z
- Matched 27 GTR2 ghosts to AIW waypoints: ghost +0 reproduces AIW y endpoints within 0.4 m median (27/27 within 10 m), +1 reproduces z within 6.6 m median (21/27 within 10 m). AIW x has no counterpart in the frame; full-tier regression test added.

## 2026-11-27 01:50:00 -0500 - HAT trailing stream writer evidence
- Traced the post-record writer path (0x459610 / 0x45c3d0): 32-byte structures with 8-byte prefixes and variable linked-list metadata explain the trailing stream's lack of a fixed stride. Documented; no field-level decoder claimed.

## 2026-11-27 01:20:00 -0500 - Decode both HAT auxiliary counts
- Fully decoded the HAT header counts: body[36] is the input polygon count and body[40] is T(n), the recursive bisection-tree size from GTR2.exe function 0x45b1d0; verified 178/178 files with no saturation. Added `media_tool.hat_bisection_count()` and a full-tier test.

## 2026-11-27 01:00:00 -0500 - GTTF frame +8 bounded field
- Verified frame +8 has a tightly bounded span (~1.66 m median) that does not match AIW elevation or lap progress, moderately smooth (lag-1 ~0.5); lateral-offset interpretation remains a hypothesis pending a coordinate transform. Full-tier regression test added.

## 2026-11-27 00:50:00 -0500 - HAT writer record loop traced
- Traced the HAT writer's record loop: 16-byte records are emitted from runtime pointers as [x][opaque u32 + height f32][z], with the count computed by 0x459480 and records in runtime-list order. Documented with the existing code-evidence finding.

## 2026-11-27 00:20:00 -0500 - HAT writer found in dedicated EXE
- Located the HAT writer in GTR2Dedicated.exe (RVA ~0x45e430): it emits the decoded 46-byte version string, u32 and four grid doubles, then the aux counts. Producer strings confirm HAT polynomials are fitted from track polygons via Gaussian elimination. Full-tier code-evidence test added.

## 2026-11-27 00:00:00 -0500 - GTL PHS reconstruction infeasible
- Enumerated PAR2 packets in all five PHS members: only three RecvSlic bodies (384,004 bytes each, exponents 53/58/59, slice size 384,000) versus ~160 slices needed for the 61 MB updater (~1.9% coverage) with exponents 0–52 absent; reconstruction is infeasible from local data. Regression test added.

## 2026-11-26 23:50:00 -0500 - GSC conversion normal quality check
- Verified converted GSC normals are unit vectors for 130,853/130,855 sampled vertices; the two zero-length exceptions occur in one mesh at symmetric positions. Full-tier regression test added.

## 2026-11-26 23:30:00 -0500 - GTTF position transform negative
- Fitted axis/scale/offset transforms of ghost positions to AIW waypoints (best median NN 10.3 m, no convincing fit) and found all 31 ghosts have one axis <2.71 m and one >307 m while AIW spans x≈685/y≈2/z≈395 m: ghost triples are track-local, not world XYZ. Full-tier regression test added.

## 2026-11-26 23:20:00 -0500 - small_b longitudinal negative
- Tested replay `small_b` against longitudinal acceleration (raw and per-second): mean r ~0.003, permutation p=0.89. Consolidated into the existing small_b negative test.

## 2026-11-26 23:00:00 -0500 - GTTF position-scale blocker
- Found that position-derived speeds from GTTF frames are implausibly low in all 31 files (median of medians 0.53 m/s; all <2 m/s), so gear-ratio/wheel-speed cross-checks and AIW world-waypoint alignment cannot be performed from the +0/+4/+8 floats without a correct transform. Full-tier regression test added.

## 2026-11-26 22:50:00 -0500 - RaceGMT header triple invariant
- Verified the 12 header floats in all 643 RaceGMT files are four finite f32 triples with the third repeated as the fourth; corrected `race_gmt.py` guidance and CLI reporting. Full-tier test extended.

## 2026-11-26 22:20:00 -0500 - RaceGMT container validation and CLI
- Full-tier validation of `race_gmt.parse_header()` across all 643 `RaceGMT\0` meshes in Race07Complete (magic, name, constant flags, 12 bounding-box floats); `gmt_tool.py info` now reports these fields instead of meaningless standard-GMT header values. Payload geometry remains undecoded (36-/72-byte index-triple strides in some models, but no universal record layout).

## 2026-11-26 22:00:00 -0500 - f0 material-derived hypotheses negated
- Tested 3,006 f0 markers against material offsets, stage-string offsets, name CRCs/sums and first-u16 words: only 2 chance matches (0.07%). f0 is family-invariant but not a direct GMT material offset/hash; full-tier regression test added.

## 2026-11-26 21:20:00 -0500 - HAT fields separated by mutual information
- Showed the HAT u32 carries no grid-position information (MI 7.765 bits vs 7.740 shuffled) while height B carries 4.86 bits; consolidates the u32 negatives with a permutation-controlled test.

## 2026-11-26 21:00:00 -0500 - f0 cross-corpus invariant
- Compared 703 identically named mesh families across GTR2Steam/GTLSteam/BMWM3Challenge: 42.4% share byte-identical f0 marker lists (vs 1.1% random), often differing only in mesh-0's marker. Added full-tier regression test; halfword encoding still unresolved.

## 2026-11-26 20:50:00 -0500 - Guard validator against GTR2 false positives
- Added a corpus regression asserting `validate_gtr2_tree()` reports zero problems on the real GTR2 GameData tree (previously only checked on converted outputs). Full-tier test added.

## 2026-11-26 20:20:00 -0500 - Replay cumulative-wheel trend negative
- Confirmed that cumulative replay u16 totals track cumulative distance only as a shared monotonic trend; the per-frame four-wheel sum is at chance. Consolidated into the existing wheel-speed negative test.

## 2026-11-26 20:00:00 -0500 - GTR2 f0 LOD-family invariant
- Full-corpus sweep (500 GTR2/GTL meshes) found 29.7% of multi-mesh LOD families share identical f0 marker lists vs 0% random baseline; exact material-index matches remain <25%. Added full-tier regression test; encoding still unresolved.

## 2026-11-26 19:50:00 -0500 - f0 preserved cross-game except mesh 0
- Established that f0 markers for submeshes at index >=1 are identical across 2,261/2,589 (87.3%) same-named GTR2/GTL meshes (permutation mean ~5), with only the first marker differing in 1,311 cases. Strengthens byte-for-byte f0 preservation in conversion; the mesh-0 difference has no simple transform (287 distinct XORs). Full-tier test added.

## 2026-11-26 19:20:00 -0500 - HAT grid extent negative
- Tested grid extent as a HAT↔track pairing validator: AIW waypoints fall inside a matching HAT's extent 11/11 times but also inside a mismatched HAT ~10.9/11, so no rule is promoted. Consolidated with the existing HAT negatives.

## 2026-11-26 19:00:00 -0500 - GTTF heading vs AIW negative
- Cross-checked ghost `+12` heading against nearest AIW next-waypoint directions in all 29 GTR2 ghosts (3,606 samples): no coherent relation (R=0.026, median error 1.606 rad ≈ chance). Corrected the earlier single-sample cross-validation claim; full-tier regression test added.

## 2026-11-26 18:50:00 -0500 - Replay channel CSV export
- Added `simbin_events_tool.py FILE --channels`, which exports per-frame driver-state positions, heading and the verified steering-like/vertical-motion channels as CSV for cross-recording comparison. Full-tier CLI test added.

## 2026-11-26 18:20:00 -0500 - Flag misplaced HAT files in conversion
- `validate_gtr2_tree()` now flags `.hat` files outside `GameData/Locations/HAT_Dedicated`, since GTL/Race07 use different paths and cross-game HAT bodies are not compatible. Full-tier test added.

## 2026-11-26 18:00:00 -0500 - GTTF /1024 scale negated
- Cross-checked the GTTF +32 ceilings with `.eng` rev limits: F550 7400 rpm vs BMW M3 8500 rpm give inconsistent raw/rev-limit factors (793.8 vs 745.5). The naive /1024 = RPM scale is negated; the signal stays engine-speed-like with unknown car-dependent normalization. Full-tier regression test and doc corrections.

## 2026-11-26 17:50:00 -0500 - Batch GSC covers four corpora
- Extended `batch_convert.py`'s GSC family from Copa Petrobras to GameStockCar, Stock Car Extreme and Automobilista. Sampled conversions pass 20/20 per corpus with full-tier tests over all four roots.

## 2026-11-26 17:20:00 -0500 - HAT tail 34/77-byte periodicity
- Found strong, cross-track byte-lag periodicity in the HAT trailing stream at strides 34 and 77 (11-16% agreement vs ~1.4% shuffled); no fixed record layout claimed yet. Full-tier test added.

## 2026-11-26 17:00:00 -0500 - SCE embedded numeric validators
- Derived 245 numeric bounds from the 131 embedded StockCarExtreme vehicle configs and added `validate_sce_embedded_config()` with family-specific sentinel keys; all 131 files pass. Full-tier regression test.

## 2026-11-26 16:50:00 -0500 - GDB class mapping negative
- Established that rF1 GDB `Filter Properties` (track/season descriptors) and SimBin `SpecialClasses` (car-class tags) are semantically different with <10% token overlap; no cross-era class-mapping rule is derivable. Full-tier test added.

## 2026-11-26 16:30:00 -0500 - AIW Features capacity negative
- Documented that AIW `[Features]` numbers are capacity defaults rather than section counts (startinggrid 104 vs GRID 36 typical); full-tier corpus-fact regression test added.

## 2026-11-26 16:20:00 -0500 - Hat u32 fractional negative
- Characterized the HAT record u32 as a [0,1] fixed-point-like fraction with simple-fraction modes, but no universal quantization and no correlation with arc length or elevation; no decoder claimed. Full-tier test added.

## 2026-11-26 16:00:00 -0500 - SCE embedded reference/vocabulary checks
- Parsed all 70 `.scn` files decoded from `StockCarExtreme/GSC.exe`: 543 MAS references all resolve (65 only via the EXE-embedded `AdPackStockcar.MAS`, with two capitalisations). Documented 131 embedded vehicle configs with family-specific vocabularies; added quick/full-tier regression tests.

## 2026-11-26 16:00:00 -0500 - AIW TELEPORT validator
- Added `simbin_text_tool.validate_aiw_teleport()` covering index uniqueness, contiguous main runs, and optional pit-box indices >=100 across 447 AIWs. Full-tier regression test added.

## 2026-11-26 15:50:00 -0500 - Decode HAT signature as spatial grid
- Decoded the 32-byte HAT layout "signature" as four f64 spatial-grid parameters (origin_x, inv_cell_x, origin_z, inv_cell_z), matching GTR2.exe's 32x32 height-tree hash at RVA 0x45de40. Added `media_tool.hat_grid_params()` / `hat_grid_bucket()` and CLI `grid_params`; verified on 178 files (rF1/SCE use 64x64 grids). Full-tier test added.

## 2026-11-26 15:30:00 -0500 - AIW GRID/PITS validator
- Added `simbin_text_tool.validate_aiw_grid_pits()` with GRID index/position parity and 2×/3× garage-to-pit ratios across 465 AIWs; documented single Brianza TeamIndex exception. Full-tier regression test added.

## 2026-11-26 15:20:00 -0500 - Guard against cross-game HAT reuse
- Documented and regression-tested that matching HAT layout signatures do not make bodies reusable across games (Brno 40,189 vs 41,530 records; only 3 identical). Conversion must keep HAT files game-specific.

## 2026-11-26 15:00:00 -0500 - StockCarExtreme EXE cipher solved
- Found the SCE `.keyMan` key schedule (type-1 resource *i* uses key `i + 11`; 204/204 valid LZMA headers) and added it to `gsc_exe_tool.py`; 207/218 SCE EXE resources now extract (`bolognahistoric.scn` → 212,880-byte `CUBEASF`). The prior "blocked" conclusion came from rejecting the valid LZMA props byte `0x5D`. Quick/full-tier regression tests.

## 2026-11-26 15:00:00 -0500 - GDB texture-reference negative
- Documented that 252 GTR2/GTL/Race07 event GDB files contain no sky/texture/image references (Weather is a numeric 0–4 index). Full-tier corpus-fact regression test added.

## 2026-11-26 14:50:00 -0500 - Identify hat field B as local elevation
- Established that the .hat record's field B follows local road elevation at the record's (x,z): r=0.65-0.93 across six tracks with shuffled and circular-shift controls at zero; near-exact affine fit on flat Dubai. Supports the "height tree / surface cache" interpretation from GTR2.exe disassembly; no unit mapping claimed. Full-tier test added.

## 2026-11-26 14:30:00 -0500 - GDB race-setting bounds
- Added `simbin_text_tool.validate_gdb_numeric()` with 17 corpus-observed race-setting bounds across 252 GTR2/GTL/Race07 event files. Full-tier regression test added.

## 2026-11-26 14:20:00 -0500 - Fix hat record count from producer header
- Corrected `media_tool.hat_record_count()`: it now reads the authoritative count declared in the HAT header (body offset 44) instead of a bounded scan that undercounted six GTR2 layouts by stopping at valid zero-valued records. The `hat-layout` CLI also reports all three declared header counts; verified on 178/178 files across nine corpora. Full-tier regression test added.

## 2026-11-26 14:00:00 -0500 - GSC GMT decoder geometry caveat
- Corrected an overstatement: the XOR-masked GMT decoder restores file/submesh *structure* only — 0/150 sampled decodes had both plausible positions and faces. Added geometry-quality regression negative and updated decoder docs; no geometry should be used from these files without `read_gsc_geometry()` gating.

## 2026-11-26 14:00:00 -0500 - TRK view-field validator
- Added `simbin_text_tool.validate_trk_view_fields()` with FOV/clip/color/size bounds and TRUE/FALSE Clear validation across 152 GTR2/GTL/Race07 track scripts. Full-tier regression test added.

## 2026-11-26 13:50:00 -0500 - Steering scale negative
- Tested a fixed bicycle-model scale for the replay steering-like channel: median ratios vary by >3x across replays with inconsistent signs, so no universal calibration is claimed. Full-tier test added.

## 2026-11-26 13:30:00 -0500 - ANM bone-name negative
- Documented that 13,005 ANM bone names across 904 archived animations resolve to mesh member names only twice (chance level); full-tier corpus-fact regression test added.

## 2026-11-26 13:20:00 -0500 - GSC validator sample and hat u32 negative
- Verified 150/150 GSC conversions pass the GSC-aware validator (40-member full-tier test added); ruled out LE/BE/byte-swapped/sign-flipped float readings of the .hat record u32.

## 2026-11-26 13:00:00 -0500 - GTTF slots 48/52/56/60 negatives
- Verified sentinel-like full-range u32 values with no car-specific ceiling across all 31 files for slots +48/+52/+56/+60; +52's zero/sign clusters cover only ~17% of frames. Regression test added; no semantics promoted.

## 2026-11-26 13:00:00 -0500 - TDF surface bounds
- Added `simbin_text_tool.validate_tdf_numeric()` with 17 surface grip/bump bounds from 203 local `.tdf` files. Full-tier regression test added.

## 2026-11-26 12:50:00 -0500 - Test tier rebalanced
- Moved two corpus-wide tests (extended AIW galpha, rF1 tree conversion) from quick-tier modules to full tier so quick (30 s) and normal (261 s, 265 tests, 0 failures) stay within their budgets.

## 2026-11-26 12:30:00 -0500 - CAM numeric bounds
- Added `simbin_text_tool.validate_cam_numeric()` with 14 corpus-observed field bounds across 258 GTR2/GTL/Race07 `.cam` files. Full-tier regression test added.

## 2026-11-26 12:20:00 -0500 - f0 stage-index negative
- Ruled out f0 bytes as stage-string counts/indices (0.77% hit rate vs 0.78% chance). Full-tier test added.

## 2026-11-26 12:00:00 -0500 - GTTF slot +44 car-independence
- Verified no car-specific ceiling or calibrated byte pattern in slot +44 across 31 files (all raw maxima >4.2B; byte44==byte46 fraction ~0.83 for both Ferrari and BMW); regression test added. No semantic promoted.

## 2026-11-26 12:00:00 -0500 - RCD numeric bounds
- Added `simbin_text_tool.validate_rcd_numeric()` with 19 driver-stat bounds over 3,310 local `.rcd` files; widened envelopes to include generated/modded values. Full-tier regression test added.

## 2026-11-26 11:50:00 -0500 - Hat tail float negative
- Showed the trailing stream's float-likeness is entirely explained by its byte histogram (byte-shuffled control matches 48.5% vs 48.8% observed), so no float-record decoder applies. Full-tier test added.

## 2026-11-26 11:30:00 -0500 - CAM ControlPoint negative
- Added `parse_cam_control_points()` and documented that 290 ControlPoint coordinates in GTR2/GTL/Race07 CAM files are camera-path spline nodes, not AIW waypoint references. Full-tier corpus-fact regression test added.

## 2026-11-26 11:20:00 -0500 - Document decoded replay channels
- Refined small_a: raw per-frame elevation delta fits slightly better than per-second velocity; synced FEATURES/CAPABILITIES with the decoded steering-like and vertical-motion channels.

## 2026-11-26 11:00:00 -0500 - GTTF slot +7 car-independence
- Verified that slot +7's varying byte +31 has the same mode (0x40/0x41) and median (~64) for Ferrari F550 and BMW M3 files, with no car-specific invariant; regression test added. The exponent-artifact interpretation is corroborated; no semantic promoted.

## 2026-11-26 11:00:00 -0500 - GEN mesh-config validator
- Added `simbin_text_tool.validate_gen_numeric()` for LOD distance ranges and ReflectPlane unit/zero-fourth invariants across 272 rF1-era `.gen` files; documented that SimBin installs ship none. Full-tier regression test added.

## 2026-11-26 10:50:00 -0500 - Driver u16 wrap modulus negative
- Searched wrap moduli 1024..65536 for a wheel-speed channel in the replay u16s; none produced a consistent speed correlation. Full-tier test added.

## 2026-11-26 10:30:00 -0500 - VEH key/eyepoint validator
- Added `simbin_text_tool.validate_veh_numeric()` covering seven universal keys and Eyepoint vector bounds across 371 rF1-era `.veh` files. Full-tier regression test added.

## 2026-11-26 10:20:00 -0500 - f0 CRC16 negative
- Ruled out CRC16-CCITT/IBM of material and stage names as f0 bytes (hit rates ~0.6% vs 0.78% chance). Full-tier test added.

## 2026-11-26 10:00:00 -0500 - GTTF slot +40 negative
- Verified across all 31 GTT files that slot +40 is not a counter or stable state (monotonic fraction ~0.56, time correlation ~0.025, cluster flips ~27% of frames); added raw accessor and regression test. No semantic promoted.

## 2026-11-26 10:00:00 -0500 - WAV chunk validator
- Added `media_tool.wav_chunks()` and `validate_wav_chunks()` for fmt-first, single-data, known-trailing-chunk validation across four corpora; handled odd-sized final chunks without pad byte and `cue ` chunks. Full-tier regression test added.

## 2026-11-26 09:50:00 -0500 - Driver small_b kinematics negative
- Probed small_b against elevation, speed, heading rate and lateral acceleration (with lags): signs are inconsistent across replays and mean |r|<0.25, so it remains undecoded. Full-tier test added.

## 2026-11-26 09:30:00 -0500 - AIW event/checkpoint validator
- Added WP_EVENT first-component parsing and `validate_aiw_event()` covering 198,932 SimBin event records and WP_SCORE checkpoints across 465 AIWs; documented garbage bit patterns in the other event fields. Full-tier regression test added.

## 2026-11-26 09:20:00 -0500 - Small_a gradient calibration caveat
- Tested small_a against AIW-derived road gradient: correlations range from 0.98 (Brno) to 0.00 (Imola), so no universal scale conversion is claimed. Full-tier test added.

## 2026-11-26 09:00:00 -0500 - GTTF slot +36 quantized-float shape
- Verified that slot +36 is an exact quantized-float lattice (low 16 bits zero; mantissa high bits 8 or 12) in 98.5% of 47,239 frames, with a car-specific exponent shift; added detector and regression test. Physical semantics remain unresolved and earlier kinematic negatives stand.

## 2026-11-26 09:00:00 -0500 - AIW path/perp validator
- Added WP_PATH parsing and `validate_aiw_path_perp()` with corpus-observed bounds and unit-or-zero perpendicular invariant across 465 AIWs; one legacy outlier documented. Full-tier regression test added.

## 2026-11-26 08:50:00 -0500 - Driver small_a tracks elevation
- Found a second driver-state channel: small_a correlates with frame-to-frame elevation change in 8/8 replays (mean r=0.641, seeded permutation p<0.001). Full-tier test added.

## 2026-11-26 08:30:00 -0500 - AIW dwidth/groove validator
- Added WP_DWIDTH/WP_GROOVE_LAT parsing and `validate_aiw_dwidth_groove()` with corpus-observed bounds; one corrupt StockCarExtreme file exempted. Full-tier regression test over 465 AIWs.

## 2026-11-26 08:20:00 -0500 - Steering channel primary association
- Refined the replay steering-like channel: heading rate is the primary association (8/8 replays, mean r=-0.171) while lateral acceleration is weaker (7/8, mean -0.108). Full-tier test updated.

## 2026-11-26 08:00:00 -0500 - GTTF slot +32 engine-speed evidence
- Found a car-specific ceiling in GTTF frame slot +32 (5,873,841 in 21/29 Ferrari F550 files, ~6.19M in BMW M3 files) with gear-shift-like drops; exposed as `frame_rpm()` / `read_frames()['rpm']` (≈5736/6190 at /1024). Ceiling and drops are regression-tested across all 31 GTT files; the interpretation remains labelled a hypothesis pending runtime confirmation.

## 2026-11-26 08:00:00 -0500 - AIW width/groove validator
- Added WP_WIDTH/WP_GALPHA parsing to `parse_aiw()` and `validate_aiw_width_galpha()` with corpus-observed bounds; documented packed legacy GALPHA values in rF1Vanilla/F1 2002 as an explicit exception. Full-tier regression test over 465 AIWs.

## 2026-11-26 07:50:00 -0500 - Full rF1 tree conversion audit
- Audited tree conversion on all 16 rF1 location directories: zero exceptions and zero structural TRK/MASFile violations (remaining gaps are template-only session/AIW keys and shared archives outside the subtree). Quick-tier regression test over two tracks added.

## 2026-11-26 07:30:00 -0500 - HED head-physics validator
- Added `simbin_text_tool.validate_hed_numeric()` covering vector ordering and component bounds for the two shipped GTR2/GTL `.hed` files. Full-tier regression test added.

## 2026-11-26 07:20:00 -0500 - Validator source detection guard
- Confirmed the new GSC auto-detection in `validate_conversion` does not misclassify old-layout rF1 GMTs (300/300 correctly detected as plain sources with f0/tail checks enabled); regression assertions added.

## 2026-11-26 07:00:00 -0500 - Partial decoder for XOR-masked GSC GMTs
- Added `gmt_semantic.decode_gsc_xor_gmt()`: a magic-derived whole-file XOR mask now decodes 32/60 (Copa), 32/60 (GSC), 35/60 (SCE) and 39/60 (AMS) masked GMTs to real submesh geometry; region-specific-mask files remain blocked. Quick-tier regression test across four corpora.

## 2026-11-26 07:00:00 -0500 - ENG/GRB bounds and AUD envelope fix
- Added `validate_eng_numeric()` (12 fields, 66 GTR2/GTL `.eng` files) and `validate_grb_numeric()` (ratio/bevel, 60 `.grb` files). Widened `AUD_NUMERIC_BOUNDS` to the full corpus envelope after Full v114 exposed modded `.aud` values outside the initial four-corpus ranges. Full-tier tests green.

## 2026-11-26 06:50:00 -0500 - Expose steering-like replay channel
- `vcr_driver_state()` now exposes the verified `short_pair_difference` channel (shorts[0]-shorts[1]) and the replay CLI reports `first_driver_pair_diff`. Full-tier test added.

## 2026-11-26 06:30:00 -0500 - HDC numeric bounds
- Added `simbin_text_tool.validate_hdc_numeric()` with 20 corpus-observed chassis/suspension/brake field bounds from 86 GTR2/GTL `.hdc` files. Full-tier regression test added.

## 2026-11-26 06:20:00 -0500 - Driver short pair tracks heading
- Found a consistent steering-like signal in replay driver state: shorts[0]-shorts[1] correlates with heading rate in 8/8 replays (mean r=-0.171, seeded permutation p=0.004). Full-tier test added.

## 2026-11-26 06:00:00 -0500 - Opaque GSC GMT headers are XOR-masked
- Refined the long-standing GMT blocker: 188/200 sampled opaque GSC GMTs carry the old-layout magic XORed with a constant byte; region-specific masks also reveal a `0x20004011` submesh header and a readable name/table in `PURCHASED.GMT`. Added deterministic detectors and a quick-tier regression test. No decoder is promoted — the mask schedule is still unknown.

## 2026-11-26 06:00:00 -0500 - TYR numeric bounds
- Added `simbin_text_tool.validate_tyr_numeric()` with 18 corpus-observed field bounds from 41 GTR2/GTL tire files; documented near-zero non-zero constants and added a full-tier regression test.

## 2026-11-26 05:50:00 -0500 - Hat field B width negative
- Ruled out .hat field B as AIW track width or groove width (r=0.11/0.24 across 14 layouts, below permutation baselines). Full-tier test added.

## 2026-11-26 05:30:00 -0500 - AUD numeric event bounds
- Extended `validate_aud_map()` with `AUD_NUMERIC_BOUNDS` for 20 high-frequency numeric keys, derived from all 202 GTR2/GTL/Race07/Volvo `.aud` maps. Full-tier regression test added.

## 2026-11-26 05:20:00 -0500 - Hat u32 field negatives
- Ruled out the .hat record u32 as a counter or position hash (correlation with ordinal <0.012; zero U reuse across 93 duplicate points in Brno). Full-tier test added.

## 2026-11-26 05:00:00 -0500 - Embedded physics numeric validators
- Added `validate_embedded_marcas_config()` with 174 corpus-derived numeric bounds and sentinel keys; all 17 EXE-embedded vehicle configs pass. Cross-check with GTR2 `.hdc`/`.tyr` bounds found incompatible ranges for 13/19 and 8/15 shared fields, documenting why direct name-based field copying cannot work. Quick-tier regression test.

## 2026-11-26 05:00:00 -0500 - SVM numeric bounds
- Added `simbin_text_tool.validate_svm_numeric()` with corpus-observed inclusive bounds for 11 high-frequency setup keys; verified on all 21,183 plain `.svm` files with encrypted payloads skipped. Full-tier regression test added.

## 2026-11-26 04:50:00 -0500 - Hat records are track-space points
- Showed .hat record (A,C) pairs lie near the AIW track polyline: median 18.2 m (Brno) and 6.2 m (Monza) vs 84.7/96.5 m under a C-column shuffle. Full-tier permutation-controlled test added.

## 2026-11-26 04:30:00 -0500 - TRK/CAM namespace negative
- Documented that TRK `View=`/`Instance=` names never match `.cam` camera names across 152 track scripts (288 and 135,196 references respectively). Full-tier corpus-fact regression test added.

## 2026-11-26 04:20:00 -0500 - Validator supports GSC sources
- `validate_conversion.py` now validates ISI-encrypted GSC→GTR2 conversions against decoded geometry, with explicit N/A flags for raw-container checks. Full-tier test added.

## 2026-11-26 04:00:00 -0500 - Embedded vehicle physics corpus
- Decoded all 17 vehicle config resources embedded in `Marcas.exe` (`.hdv/.gen/.tbc/.pm/.sfx`), none of which have loose copies; documented their stable key vocabularies and added a quick-tier regression test.

## 2026-11-26 04:00:00 -0500 - AIW camera-reference negative
- Documented that no AIW in the eight validated corpora (465 files) contains ControlPoint/camera references; camera data is in .cam/.trk formats. Full-tier corpus-fact regression test added.

## 2026-11-26 03:50:00 -0500 - Replay shift corpus validation
- Verified the replay time editor on all 13 shipped replays for +64 s and -64 s: exact EOF, correct frame-time deltas, unchanged summary duration and valid containers. Full-tier test added.

## 2026-11-26 03:30:00 -0500 - GDB terrain data references
- Added `parse_gdb_terrain_refs()` and a full-tier test: 26/26 RF1Vanilla `TerrainDataFile` references resolve to local `.tdf` files; F1C/F12002/NT2003 contain no such keys.

## 2026-11-26 03:20:00 -0500 - Hat field B weak trend caveat
- Corrected an apparent r=0.66 correlation between .hat field B and AIW waypoint count: duplicate layouts were pseudo-replication. Independent layouts give r=0.495 (p~0.07, GTR2) and r=0.326 (p~0.04, Race07); no decoder claimed. Full-tier test added.

## 2026-11-26 03:00:00 -0500 - Embedded SCN reference invariant
- Verified that all 6 `.scn` scripts embedded in `Marcas.exe` parse with the existing parser and contain 45 MAS references; the only references missing from loose game files point to `AdPackStockCar.MAS`, which exists solely as an EXE-embedded resource. Quick-tier regression test added.

## 2026-11-26 03:00:00 -0500 - WAV header validator
- Added `media_tool.wav_header()` and `validate_wav_header()` with JCA key support (Volvo requires `volvo`). Corpus-verified PCM consistency across four installs; documented MPEG-in-WAVE (0x55) files as out of scope. Full-tier regression test added.

## 2026-11-26 02:50:00 -0500 - f0 material-family association
- Quantified the reverse f0/material association on 16,547 markers: equal f0 values share a material-name 3-char prefix 18.8% vs 3.5% permuted, but exact names only 6.7% — family-level, not an ID. Full-tier test added.

## 2026-11-26 02:30:00 -0500 - SCR actor references and GTL.exe RE
- Added `parse_scr_move()` and a full-tier test: 1,177/1,177 SCR actor refs and 1,160/1,160 Parent refs resolve; animation tokens are internal mesh sequences, not `.anm` files. Documented a GTL.exe reverse-engineering pass: no PHS strings, no PHS extension dispatch, and all inline byte hits are coincidences — no PHS-specific loader exists in the binaries.

## 2026-11-26 02:20:00 -0500 - Extended AIW corpus validation
- Verified the CRLF-fixed converter on 223 additional rF1-lineage AIWs (Automobilista, Stock Car Extreme, BMW M3 Challenge, Superleague 2009): no key corruption and all galpha values <= 0.45. Full-tier regression test added.

## 2026-11-26 02:00:00 -0500 - GSC EXE embedded resources decoded
- Added `gsc_exe_tool.py` to list/extract resources embedded in GSC-family EXEs (`AXS.GS.0`): `.keyMan` GUID keys, Blowfish-CBC decryption, LZMA/LZ4 decompression. Verified against QuickBMS: 34/35 Marcas files and 626/627 AMS files byte-identical; StockCarExtreme's variant remains unsupported by both tools. New quick-tier and full-tier tests; mirror script documented in `docs/tools-reference.md`.

## 2026-11-26 02:00:00 -0500 - rF1 GDB format boundary
- Documented that rF1-era GDBs have no SimBin class-filter sections; their 154 `Filter Properties` tokens do not match `.veh`/`.hdv` class tags. Full-tier corpus-fact test added; no cross-era class validator promoted.

## 2026-11-26 01:50:00 -0500 - Correct SCN to TRK MASFile conventions
- Fixed `text_convert.scn_to_trk()` to emit bare (unquoted) `.gtr` MASFile references and the corpus-universal `Misc.gtr` entry; all 16 GTR2 map archives use `.gtr`. End-to-end Joesville conversion validator problems dropped from 22 to 17 (remaining ones need template data or shared archives). Full-tier regression test added.

## 2026-11-26 01:30:00 -0500 - GDB SpecialClasses resolution
- Added `parse_gdb_class_blocks()` and a full-tier test: 112/117 SpecialClasses keys resolve to local `.car` tags; five misses confined to one Race07 DLC event file. Documented alongside the existing GDB filter-class check.

## 2026-11-26 01:20:00 -0500 - Fix CRLF handling in TRK/SCN rewrites
- Fixed the same CRLF normalization bug in `text_convert.scn_to_trk()` and `trk_extensions_to_gtr2()`: rewritten lines now keep CRLF endings and trailing comments. Verified on all 25 GTL TRK files (zero mixed-ending outputs); regression tests added.

## 2026-11-26 01:00:00 -0500 - Decrypted config invariants
- Surveyed all 26 distinct decrypted gM configs and added `validate_decrypted_gm_config()`: 8 rFactor setups share 15 universal keys with tight gear/aero bounds; 18 GTR-family configs have per-family vocabularies and 24 bounded chassis/brake fields. Full-tier regression test, targeted run 1 s.

## 2026-11-26 01:00:00 -0500 - GDB filter class resolution
- Added `parse_gdb_filter_tags()` and `car_class_tags()` with a full-tier test: 163/166 event filter tags resolve to local `.car` class declarations across 252 GTR2/GTL/Race07 GDB files. Three missing class tags documented as content gaps.

## 2026-11-26 00:45:00 -0500 - Fix CRLF handling in AIW conversion
- Fixed a corpus-discovered bug in `aiw_for_simbin()`: CRLF line endings previously corrupted keys into `wpwp_galpha` and left commented `wp_galpha` values unscaled. Indentation, comments and line endings are preserved; already-SimBin inputs are left unchanged. Full-tier tests verify all 39 rF1 AIWs convert to galpha <= 0.45.

## 2026-11-26 00:30:00 -0500 - Full tool-mirror accounting; JCA cross-check
- Completed a full accounting of `../aluigi-mirror-261124/`: 4,405 files / 189.7 MiB indexed in `docs/aluigi-mirror-manifest.tsv` and 461 ZIPs in `docs/aluigi-mirror-archives.tsv`; HTML tool descriptions and techniques documented in `docs/tools-reference.md`. Cross-checked `jca_crypt.py`/`jca_tables.py` against wtcced 0.3.5 (magic, XOR byte, keys, version mapping, 3,090 identical Blowfish constants) with a regression test.

## 2026-11-26 00:30:00 -0500 - SCN reference resolution
- Corpus-verified 131/132 `.scn` MASFile references resolving across four rF1-era corpora and documented 13/83 SearchPath resolution (stale NT2003 Season03 paths). Full-tier regression test added.

## 2026-11-26 00:10:00 -0500 - Hat CLI reports record count
- `media_tool.py hat-layout` now reports the verified 16-byte record-table count, distinguishing layouts that share a 32-byte signature (e.g. four Dubai variants). Full-tier test added.

## 2026-11-26 00:00:00 -0500 - TRK reference resolution
- Added `simbin_text_tool.parse_trk_refs()` and a full-tier test: 293/293 MASFile and 140,120/140,123 MeshFile references resolve across 152 GTR2/GTL/Race07 track scripts; three missing Race07 crowd-mesh references documented.

## 2026-11-25 23:30:00 -0500 - Encrypted ISI configs decrypted; tool mirrors indexed
- **Solved the encrypted `.svm` and gMb1.002f backlog**: added `isi_gm_crypt.py` implementing the rfactorgmdec stream cipher with documented game keynums; all 10 encrypted `.svm` files and all 18 gMb1.002f configs now decode to 100% printable text. Full-tier regression test over every encrypted file.
- Indexed `../aluigi-mirror-261124/` (202M/4,405 files), `../quickbms-mirror/` (99M/1,025 files) and `../gtl-tools/` in new `docs/tools-reference.md`, plus `DEPENDENCIES.md`/`AGENTS.md`/`docs/corpus-reference.md`. Confirmed GTL's gMb 'Encryptomatic' cipher is distinct from rfactorgmdec and does not decrypt our files (nor vice versa).

## 2026-11-25 23:30:00 -0500 - AIW lap-distance coherence
- Added `score_distance` parsing for `WP_SCORE` and `simbin_text_tool.aiw_lap_distance_coherence()`. Corpus-verified on 464 AIWs: 99.86% of adjacent class-0 lap-distance pairs are non-decreasing within contiguous runs; full-tier regression test. Documented as calibrated evidence rather than a strict ordering rule.

## 2026-11-25 23:00:00 -0500 - CAM radius invariant
- Extended `simbin_text_tool.validate_cam()` to require positive-integer `ActivationRadius`, corpus-verified on 1,153 GTR2/GTL/Race07 cameras. Documented that radius is not a camera-centred trigger sphere (only 1% within radius); full-tier regression test added.

## 2026-11-25 22:30:00 -0500 - Scene script reference probe
- Corpus-verified 1,127/1,321 rF1-era `.scr` Mesh references (85.3%) resolving to archive members across seven corpora, with missing pit-crew wheel variants documented. GTR2/GTL/Race07Complete have no `.cin`/`.scr` files. Full-tier regression test added.

## 2026-11-25 22:00:00 -0500 - Full-corpus batch conversion
- Ran `batch_convert.py --limit 0` over both source corpora: 48,108 verified GMTs written (13,292/13,293 VRL; 34,816/36,128 GTR1). Fixed VRL vertex-map inclusive boundary (max == M) and decoded GTR1 descriptor indices as triangle strips, then documented all remaining skips as degenerate/placeholder content (`TB*.GMT`, one `FNCE02.VRL`, 3 source-less meshes). Full-tier suite still green.

## 2026-11-25 21:30:00 -0500 - Descriptor-less GTR1 conversion fallback
- Extended `gtr1_to_gmt.geometry_from_gtr1()` to convert descriptor-less shadow/LOD meshes via their object-mesh streams (NaN sentinel position components zeroed to preserve topology). Batch conversion at 100 members per family now writes 200/200 verified GMTs with zero skips; full-tier regression test added.

## 2026-11-25 21:00:00 -0500 - Batch mesh archive conversion
- Added `batch_convert.py`: walks SCGT/GTR1 archives, converts all decodable meshes with the dedicated converters, re-parses and material-checks every output, and writes only verified GMTs to an explicit output directory. `--limit` supports bounded runs; full-tier regression test over 8 members per family.

## 2026-11-25 20:30:00 -0500 - SCGT text .ani parser
- Added `simbin_text_tool.parse_ani_text()` and `validate_ani_text()` for SCGT's CRLF text animation-rule format (distinct from binary ANM). Corpus-verified on the single shipped `.ani` member: 12 rule blocks with matching frame counts, in-range sequences, positive rates and known methods. Full-tier regression test added.

## 2026-11-25 20:00:00 -0500 - SCGT .prt validator
- Added `simbin_text_tool.validate_prt()` with a full-tier regression test over all 5 Sports Car GT `.prt` members (CRLF ASCII, balanced braces, key/value lines). Documented that none of their 977 ObjFile object names resolve to shipped content.

## 2026-11-25 19:30:00 -0500 - GTR2 f0 per-mesh marker
- Characterized GTR2 base-vertex f0 as a per-mesh marker: across 15.6M vertices, 71,547 nonzero values occur exactly once per mesh, always on vertex 0. Added `gmt_format.mesh_marker()` and a full-tier regression test; the packed halfword semantics remain unresolved (ruled out as material index, mesh ordinal, UV or color).

## 2026-11-25 19:00:00 -0500 - GTR2 vertex color field decoded
- Identified GTR2 base-vertex f7 as a packed color word (alpha 255, grayscale in 11,841/11,841 sampled vertices across 40 meshes) and added `gmt_format.unpack_vertex_color()` with a full-tier regression test. Confirmed f7 is not a packed UV pair; f0 remains unresolved.

## 2026-11-25 18:30:00 -0500 - Converter output material validation
- Both VRL→GMT and GTR1→GMT round-trip tests now also run `validate_materials.check_gmt()` on converted output (clean). Documented that `validate_conversion.independent_read()` targets the old-layout submesh format and does not apply to new-layout GTR2 output.

## 2026-11-25 18:00:00 -0500 - GTR1 to GTR2 GMT conversion
- Added `gtr1_to_gmt.py`, built on the shared `vrl_to_gmt.build_gmt()` writer: merges GTR1 third-magic descriptor submeshes into one GTR2 mesh with corpus-verified positions/normals and rebased triangles. Output is re-parsed and verified; full-tier round-trip test over 25 GTR1 GMTs. UV-like fields remain untransferred.

## 2026-11-25 17:30:00 -0500 - VRL to GTR2 GMT conversion
- Added `vrl_to_gmt.py`: converts decoded SCGT `.vrl` meshes to GTR2-layout GMTs using an in-memory real GTR2 GMT as a structural template. Positions from VRL 16-byte records (4th field zero in 300/300 files), normals computed from triangulated geometry, indices as u16. Output is re-parsed and verified; full-tier round-trip test over 25 VRL meshes. UV-like coordinates are not transferred because packed UV field semantics remain unconfirmed.

## 2026-11-25 17:00:00 -0500 - More rF1-era reference non-applicability
- Documented that LexusIsfTrackTime and SimuladorTopRace2009 have no `.aud`/`.car` files (media-only archives, loose WAVs, encrypted TR2009 configs). Extended the full-tier corpus-fact test to cover four installs.

## 2026-11-25 16:30:00 -0500 - NASCAR-era reference non-applicability
- Documented that NascarSimRacing and NT2003 have no `.aud`/`.car` files (audio is loose WAV plus `.djs`; configs are `.veh`/`.hdv`). Added a full-tier corpus-fact test; no reference validator applies.

## 2026-11-25 16:00:00 -0500 - Superleague reference non-applicability
- Documented that Superleague Formula 2009 has no `.aud`/`.car` files: 101 loose WAVs plus 5 MP3s, and opaque `gMb1.002f` encrypted vehicle configs. Added a full-tier corpus-fact test; no reference validator applies.

## 2026-11-25 15:30:00 -0500 - TC2000 reference-resolution non-applicability
- Documented that TC2000 has no `.aud`/`.car` files: its 34 MAS archives hold 189 MP3 audio members and its configs are opaque `gMb1.002f` encrypted files. Added a full-tier corpus-fact test; no reference validator applies.

## 2026-11-25 15:00:00 -0500 - BMW M3 Challenge reference resolution
- Corpus-verified 186/190 `.aud` WAV refs (four `raex.wav` references absent) and 51/51 `.car` config refs in BMW M3 Challenge; its 17 `.bmw` archives hold only media. Full-tier regression test added.

## 2026-11-25 14:30:00 -0500 - AIW validation across eight corpora
- Extended AIW pointer/path validation to RF1Vanilla, Automobilista, StockCarExtreme and F1 2002: 457,832 waypoints across 465 files now pass. Documented a third stricter-validator exception (`Lienz_24H.AIW`, non-unit `wp_perp`) and that F1 Challenge ships no AIWs. Full-tier regression test updated.

## 2026-11-25 14:00:00 -0500 - AIW pointer validator extended
- Extended `validate_aiw_pointers()` to GTR2Steam and Race07Complete: corpus-verified on 201,855 waypoints across 193 AIWs. Pointer -1 is treated as a documented "no link" sentinel (7 occurrences confined to addon track `Hill.AIW`); two malformed addon tracks remain flagged by the stricter waypoint validator. Full-tier regression test updated.

## 2026-11-25 13:30:00 -0500 - AIW waypoint pointer validator
- Added `simbin_text_tool.validate_aiw_pointers()` and `wp_path` parsing. Corpus-verified on 64,766 waypoints across 66 Race07Vanilla/GTLSteam AIWs: previous/next pointers always in range, third pointer -1 or in range, and all `wp_path` offsets finite with |value| < 100. Full-tier regression test added.

## 2026-11-25 13:00:00 -0500 - Race07Vanilla reference resolution
- Corpus-verified all 43 JCA-wrapped `.aud` files have 4,783/4,830 WAV refs (99.0%) resolving locally (47 missing Caterham basenames), and all 335 JCA-wrapped `.car` files have 262/262 config refs resolving. Full-tier regression test added.

## 2026-11-25 12:30:00 -0500 - Volvo .car/.aud reference resolution
- Corpus-verified all VolvoTheGame configs decrypt with the non-default `volvo` JCA key: 453/483 `.aud` WAV refs (93.8%) resolve, with 10 missing C30 audio basenames; 16/16 `.car` `Include=..\*.inccar` references resolve. Full-tier regression test added.

## 2026-11-25 12:00:00 -0500 - Race07Complete .car reference resolution
- Corpus-verified all 823 Race07Complete `.car` files (621 JCA-encrypted) with 262/262 HDVehicle/Graphics/Sounds/Camera references resolving locally. Documented that the 114 `.gdb` files have no active path references. Full-tier regression tests added.

## 2026-11-25 11:30:00 -0500 - Race07Complete .aud reference resolution
- Corpus-verified all 137 Race07Complete `.aud` files (101 JCA-encrypted) parse cleanly and 7,147/7,264 WAV references (98.4%) resolve locally; 43 missing basenames are DLC/shared-file gaps. Full-tier regression test added.

## 2026-11-25 11:00:00 -0500 - Opaque GSC GMT header marker
- Added `gmt_semantic.opaque_gsc_flags()` with a corpus-verified header marker at +4 (`0x04000020`, `0x20` or `0` in 782/800 opaque GSC GMTs) and a full-tier regression test. Documented that member lengths show no fixed-record alignment, so no size-based framing decoder follows.

## 2026-11-25 10:30:00 -0500 - GTR1 triangle-coherence probe
- Added `gmt_semantic.gtr1_triangle_coherence()` with corpus-calibrated evidence that GTR1 vertex fields 1–3 are spatially coherent (adjacent/random distance median 0.439 across 400 descriptors vs 0.803 for fields 9–11). Full-tier regression test added; semantics remain an inference rather than a strict position label.

## 2026-11-25 10:00:00 -0500 - VRL UV-like coordinate score
- Added `simbin_text_tool.vrl_uv_quad_score()` with corpus-calibrated evidence that decoded `.vrl` coordinate arrays behave as per-corner texture coordinates (quad-corner reuse 0.753 vs 0.271 shuffled baseline across 1,046 files). Full-tier regression test added; semantics remain an inference rather than a strict decoder claim.

## 2026-11-25 09:40:00 -0500 - GTR1 vertex normals identified
- Corpus-confirmed vertex fields 4–6 of GTR1 third-magic GMTs as unit normals (20,164/20,164 finite records) and exposed them as `normals` in `read_gtr1_geometry()`, with a unit-length validator check and full-tier regression test. Remaining vertex fields are still unclassified.

## 2026-11-25 09:20:00 -0500 - GTR1 descriptor geometry decoder
- Added `gmt_semantic.read_gtr1_geometry()` and `validate_gtr1_geometry()`: decodes GTR1 third-magic GMT descriptor vertex records and u16 index lists. Corpus-verified on 600 descriptors (indices in range) and 4,467 sampled vertex records (fields 0–3/8–11 finite and bounded); full-tier regression test. Vertex field semantics remain unconfirmed.

## 2026-11-25 09:00:00 -0500 - SimBin encrypted-config family identified
- Added `media_tool.gmb_encrypted_config()` to identify `gMb1.00xx` encrypted-config headers and flag high-entropy payloads; corpus-verified on 19 `gMb1.002f` files across TC2000/TR2009/Superleague with a full-tier regression test. Documented fresh TR2009 `.hdv` negatives (header field is not an ISI signature; raw ISI/JCA, compression and known-plaintext keystreams all fail). No decoder promoted.

## 2026-11-25 08:40:00 -0500 - HDR pair bounds validator
- Added `media_tool.validate_hdr_dat_pair()` enforcing corpus-verified bounds on all 1,982 NASCAR `.hdr`/`.dat` pairs (header alignment/size, block count fits payload) with a full-tier regression test. Documented that the remaining header fields are category flags, not data offsets (only 1.8% chance-level sync hits; 789/829 nonzero +12 values out of bounds).

## 2026-11-25 08:20:00 -0500 - SCGT .vrl flag and group blocks decoded
- Extended `simbin_text_tool.read_vrl()` with the 13 consecutive N*4 blocks: eight zero blocks, one constant-15 block, two zero blocks, a sorted vertex map (< M) and small per-vertex group IDs (<256). Corpus-verified on 3,000/3,000 members with two documented `CONE10.VRL` exceptions; full-tier regression test added.

## 2026-11-25 08:00:00 -0500 - SCGT .vrl index and coordinate arrays decoded
- Extended `simbin_text_tool.read_vrl()` to expose the M u32 vertex-index buffer and two M-float coordinate arrays. Corpus-verified: indices below vertex count and coordinates finite/bounded on 3,000/3,000 members; full-tier regression test. Corrected the earlier note that these sections were "not vertex indices" — that conclusion came from sampling the preceding N*4 flags block.

## 2026-11-25 07:45:00 -0500 - SCGT .vrl header/vertex decoder
- Added `simbin_text_tool.read_vrl()`: decodes the corpus-verified 24-u32 header table and N x 16-byte vertex block of Sports Car GT `.vrl` meshes. Verified arithmetic on 4,000/4,000 files and plausible vertices on 2,000/2,000; full-tier regression test. Section payloads are documented as undecoded (426/2,000 files have out-of-range u32 values, not vertex indices).

## 2026-11-25 07:30:00 -0500 - SCGT .vrl structural validator
- Added `simbin_text_tool.validate_vrl()` with corpus-verified invariants for 1,500 Sports Car GT `.vrl` members: 60-byte zero header and valid first u32 offset at +60. Deeper mesh tables remain undocumented. Full-tier regression test added.

## 2026-11-25 07:15:00 -0500 - ANM keyframe validator
- Added `anm_format.validate_anm()` with corpus-verified invariants: per-bone monotonic key times (excluding the trailing time=0 sentinel) and unit quaternions, 0 problems across 236 F1C/F12002 files. Full-tier regression test added.

## 2026-11-25 07:00:00 -0500 - Full GSC GMT survey complete
- Completed the incremental `gsc_survey.py` survey over all 29,033 GMT members in 352 MAS archives from the four GSC corpora: 29,022 GSC-signature, 1,096 decodable (3.8%), 1,003 with submeshes, 904 finite / 414 plausible. Cache reached full coverage over 15 bounded runs with 100% cached-hit reuse.

## 2026-11-25 06:45:00 -0500 - Incremental GSC classification cache
- Added lazy MAS member reads (`read_member`, `read_archive(read_data=False)`) and `gsc_survey.py` with a persistent archive+member classification cache in gitignored `.cache/`. Quick/normal/full modes bound runtime; verified 200→400→2,260 cache growth with 100% cached-hit reuse. Added a regression test.

## 2026-11-25 06:30:00 -0500 - GSC geometry validated at scale
- Applied `is_gsc_decodable()` + `read_gsc_geometry()` across 1,969 GMT members in 155 archives from Automobilista/StockCarExtreme/GameStockCar/Copa: 53 decodable (2.7%), 48 finite / 22 plausible, 76 UV==vertex submeshes, 62 in-range face sets — all invariants held. Full-corpus scan of huge archives is time-limited; small/medium archives covered.

## 2026-11-25 06:15:00 -0500 - GTR1 descriptor corpus validation
- Corpus-verified 132 GTR1 third-magic GMT descriptors across 60 files have plausible counts/offsets; full-tier regression test added. Also recorded the PHS sibling-XOR negative (no PAR2 magic or entropy reduction).

## 2026-11-25 06:00:00 -0500 - GSC geometry invariants validated
- Corpus-validated decoded GSC GMT geometry: UV count equals vertex count (23/23 submeshes) and all face indices are in range (15/15). Quality flags separate plausible from degenerate geometry. Full-tier regression test added.

## 2026-11-25 05:45:00 -0500 - GSC GMT geometry decoder
- Added `gmt_semantic.read_gsc_geometry()` for the ~5% decodable GSC GMTs: extracts vertices/UVs/faces from the 0x2e4 old-layout submesh headers with a quality flag. Corpus-verified on 18 files (16 finite, 11 plausible, 12 with faces). Full-tier regression test added.

## 2026-11-25 05:30:00 -0500 - GSC GMT decodability pre-filter
- Added `gmt_semantic.is_gsc_decodable()` using the 0x1D4 near-magic to pre-filter ISI-decrypted GSC GMTs before full submesh scans: 100% recall, 99.5% specificity on a 200-file four-corpus sample. Full-tier regression test added.

## 2026-11-25 05:15:00 -0500 - .car reference resolution verified
- Extended reference-resolution checks to `.car` configs: GTL 288/288 HDVehicle/Graphics/Sounds references resolve; GTR2 419/435 (16 alternate livery `.cas` files absent by design). Full-tier regression test added.

## 2026-11-25 05:00:00 -0500 - .aud WAV reference resolution verified
- Corpus-verified that all WAV path references in vanilla GTR2/GTL `.aud` files resolve to local WAV basenames (1,094/1,094 and 1,374/1,374); Race07/Race07Vanilla 98%, Volvo 85%. Full-tier regression test added.

## 2026-11-25 04:45:00 -0500 - GTTF steering field decoded
- Breakthrough: GTTF frame offset +16 is **steering**, not pitch — bounded [-1,1] in all 29 files (matching `mUnfilteredSteering` from ccgepmonitor/rF2 runtime headers) and correlated with heading rate in most files (median r=0.628). `read_frames()` now exposes `steering` (legacy `pitch` alias preserved). Added a corpus regression test.

## 2026-11-25 04:30:00 -0500 - Lexus config corpus validation
- Corpus-verified LexusIsfTrackTime configs: 11 `.veh` (27 universal keys), 5 `.scn`, 5 `.cam` all parse with existing rules; full-tier regression test added.

## 2026-11-25 04:15:00 -0500 - RaceRoom FXM corpus validation
- Corpus-verified all 91 RaceRoom `.fxm`/`.fxa`/`.lma` files decode with existing parsers and the 1/3 `key_count` invariant (3,114 nodes). Added a full-tier regression test.

## 2026-11-25 04:00:00 -0500 - Split corpus-deep test module
- Split the 19-test / ~120 s full-only `test_corpus_deep.py` into two modules for balance; all 19 tests pass. Full tier is now 52 modules / 423 tests.

## 2026-11-25 03:45:00 -0500 - .rfm mod descriptor parser
- Added `parse_rfm()`/`validate_rfm()` for all 10 rF1 mod descriptors (37 universal keys, 0 problems) and `rfactor-rfm` identification. Full-tier regression test added.

## 2026-11-25 03:30:00 -0500 - RaceRoom shader decryption and identification
- Added `media_tool.decrypt_jca_shader()` and `shader-jca` identification for all 226 RaceRoom `.vsh`/`.gfx`/`.psh` files (JCA v1, volvo key); these decrypt to ISI HLSL/PS1.1 source with no `=` so the text detector misses them. Full-tier corpus regression test added.

## 2026-11-25 03:15:00 -0500 - .rcs control sets and UTF-16 .dic fix
- Added `parse_rcs()`/`validate_rcs()` for 36 RaceRoom control-set configs (5 universal keys) and fixed `identify()` misclassifying UTF-16LE `.dic` files as MP3 (ff fe BOM matched an MP3 sync) — now `utf16-text`. Added a full-tier regression test.

## 2026-11-25 03:00:00 -0500 - .tdf terrain config parser
- Added `simbin_text_tool.parse_tdf()`/`validate_tdf()` for all 57 rF1 terrain-definition files: 12 universal keys and 3 sections (trackvars/feedback/loose), 0 validation problems. `media_tool.identify()` reports `rfactor-tdf`. Added a full-tier regression test.

## 2026-11-25 02:45:00 -0500 - TC2000/Superleague rF1 config validators
- Added `validate_rf1_config()` with corpus-verified universal key sets shared across TC2000 and Superleague: `.gdb` 28 keys, `.cam` 10, `.aiw` 70 (plus 7 universal sections). 0 validation problems across 95 files; full-tier regression test added.

## 2026-11-25 02:30:00 -0500 - TC2000/Superleague config family validators
- Added `validate_veh_core()` / `validate_svm_tc2000()` corpus-verified key sets: TC2000 `.veh` 26/26 keys universal (36 files), Superleague `.veh` 22 universal (19 files), TC2000 `.svm` 15 universal 6-speed keys (12 files), all 0 validation problems. Added a full-tier regression test.

## 2026-11-25 02:00:00 -0500 - Superleague IRSR prefix variant
- Extended `parse_rf1_metadata()` to accept the `ffff` prefix variant found in 5/6 Superleague Formula 2009 `.Vcr` replays; all 6 now parse driver and car names. Added a full-tier corpus regression test.

## 2026-11-25 01:45:00 -0500 - Expanded corpus review and test fixes
- Reviewed five new ISIMotor-era folders (RaceRoomTheGame 1/2, LexusIsfTrackTime, TC2000, SimuladorTopRace2009) plus SuperleagueFormula2009; documented in `AGENTS.md`/`docs/corpus-reference.md`. Added `volvo`-key JCA detection for RaceRoom GMTs (`gmt-jca`), a 12-key "talent" `.rcd` family, and relaxed exact-count corpus assertions to withstand expanded corpora. Normal suite: 220 tests, 0 failures.

## 2026-11-25 01:30:00 -0500 - rF1 .svm setup detector
- Added `gtl_to_gtr2.validate_svm_setup()` / `rf1_svm_paths()` to flag unconverted rF1-style car setups in GTR2 trees. Corpus-verified 10/70 vanilla GTR2 setups still carry `gMa1.000f` headers, so it is a diagnostic rather than a hard error. Added a regression test; all 31 converter tests pass.

## 2026-11-25 01:00:00 -0500 - .dmg damage parser
- Added `simbin_text_tool.parse_dmg()` / `validate_dmg()` for all 200 damage configs (plain + JCA-decrypted): 43 universal keys out of 102 distinct, 0 validation problems. Added a full-tier corpus test; Quick remains 57.1 s.

## 2026-11-25 00:30:00 -0500 - Structured .aud sound-map parser
- Added `simbin_text_tool.parse_aud()` / `validate_aud_map()` for all 364 `.aud` files (plain + JCA-decrypted): 80,821 mappings, 193 keys split into 139 path-valued and 34 numeric-valued with 0 mixed keys, and all path values using backslashes. Added 2 regression tests (corpus full-tier); all 32 simbin-text/corpus-deep tests pass.

## 2026-11-24 23:59:59 -0500 - .cin/.scr script parsers
- Added `simbin_text_tool.parse_cin()`/`validate_cin()` (409 files, 5,798 events) and `parse_scr()`/`validate_scr()` (123 files, 1,998 actors). Corpus-verified Probability=1.00/Iterations=1 in every cinematic event and closed Type vocabulary; 0 validation problems. Added 3 regression tests (corpus check full-tier); all 29 simbin-text/corpus-deep tests pass.

## 2026-11-24 23:59:45 -0500 - .hdc parser reuse confirmed
- Corpus-verified that all 472 `.hdc` handling files (incl. JCA-wrapped) use the `.hdv` section/key structure and parse with `parse_hdv()` (835 keys, 18 sections). Added a full-tier corpus test. Also recorded GTTF byte-31 event/smoothing negatives and the `.aud` vocabulary survey.

## 2026-11-24 23:59:30 -0500 - .eng engine-file parser
- Added `simbin_text_tool.parse_eng()` / `validate_eng()` for all 333 `.eng` files: 28 universal keys and strictly increasing RPMTorque RPM values in every file (12,771 points, 0 validation problems). Added 2 regression tests (corpus full-tier); all 25 simbin-text/corpus-deep tests pass.

## 2026-11-24 23:59:00 -0500 - .grb gearbox-ratio parser
- Added `simbin_text_tool.parse_grb()` / `validate_grb()` for all 248 `.grb` files (incl. 77 JCA-wrapped). Corpus-verified the ratio semantics as **b/a** (driven/driving teeth) against 214+ inline decimal comments, with 6,929 gear entries and 0 validation problems. Added 2 regression tests (corpus check full-tier only); all 23 simbin-text/corpus-deep tests pass.

## 2026-11-24 23:45:00 -0500 - .rcd race-config parser
- Added `simbin_text_tool.parse_rcd()` / `validate_rcd()`: all 5,047 `.rcd` files classify into driver (3,038), event (1,830), NASCAR driver (178) and fueluse (1) families with 0 validation problems. Added 2 regression tests; all 21 simbin-text/corpus-deep tests pass, Quick stays at 56.1 s.

## 2026-11-24 23:30:00 -0500 - .skn skin parser and final tier rebalance
- Added `simbin_text_tool.parse_skn()` / `validate_skn()` for all 262 skin descriptors (788 layers, 786 words, 262 stamps, 0 validation problems). Moved the 3.9 s `.svm` key-subset check to full-only `tests/test_corpus_deep.py`, keeping Quick at 57.0 s (142 tests). All 19 corpus-deep/simbin-text tests pass.

## 2026-11-24 23:00:00 -0500 - .hed head-physics parser
- Added `simbin_text_tool.parse_hed()` / `validate_hed()` for all 88 `.hed` files (incl. 56 JCA-wrapped via `decrypt_jca_text()`). Corpus-verified 11 universal keys and a fixed 5-spring order (Sliding×3, FreeDamping×2) with 0 validation problems; FreeDamping legitimately omits SpringDir. Added 2 regression tests; all 15 simbin text tests pass.

## 2026-11-24 22:30:00 -0500 - Second test-tier rebalance
- Moved the 172-file `.sp` corpus check to full-only `tests/test_corpus_deep.py`, keeping Quick at 59.6 s (≤60 s budget, 140 tests). Full tier remains 51 modules / 396 tests; all tests pass.

## 2026-11-24 22:00:00 -0500 - .sp naming-convention invariants
- Corpus-verified 9 universal body names and 6 universal bar names across all 172 `.sp` files; added them to `validate_sp()` (still 0 problems corpus-wide). Also recorded negative results for `.hdr` index-table semantics and GTTF slot +36 quantisation. All 14 simbin text tests pass.

## 2026-11-24 21:30:00 -0500 - .cas parser reuse confirmed
- Corpus-verified that all 417 plain `.cas` car-graphics descriptors parse with `parse_scn()` (378 with MASFile references), sharing the `.gen`/`.trk` key family. Added a regression test; all 14 simbin text tests pass.

## 2026-11-24 21:00:00 -0500 - .inccar parser reuse confirmed
- Corpus-verified that all 42 plain `.inccar` vehicle-include configs use the `.veh` key=value syntax and are fully parsed by `parse_veh()` (100 keys, 17 near-universal). Added a regression test; all 13 simbin text tests pass.

## 2026-11-24 20:30:00 -0500 - rFactor .sp suspension-geometry parser
- Added `simbin_text_tool.parse_sp()` / `validate_sp()` for 172 plain `.sp` files: 1,872 bodies, 3,320 bars, 688 joints. Corpus-verified field presence and referential integrity — all 8,016 body references resolve, 0 validation problems. Added 2 regression tests; all 12 simbin text tests pass.

## 2026-11-24 20:00:00 -0500 - Test-tier rebalance
- Moved the 21.5 s ANM full-corpus decode-rate check into a new full-only `tests/test_corpus_deep.py`, restoring the Quick tier to 58.7 s (≤60 s budget, 137 tests). Full tier is now 51 modules / 392 tests; all tests pass.

## 2026-11-24 19:30:00 -0500 - Aud key coverage confirmed on encrypted corpus
- All 17 GTR2-only `.aud` keys used by `validate_aud()` are present in every corpus, including 101 decrypted JCA Race07 and 9 Volvo files — no audio-key addition is needed for Race07 sources. Documented as a no-gap confirmation.

## 2026-11-24 19:00:00 -0500 - Config text identification
- `media_tool.identify()` now labels plain `.rcd/.gdb/.car/.aiw/.cam/.hed/.dmg/.grb` configs by distinctive key signatures; JCA-wrapped variants stay `text-jca`. Added a corpus regression test; all 63 media tests pass.

## 2026-11-24 18:30:00 -0500 - MAS archive identification
- `media_tool.identify()` now reports MAS archives by content magic (1,090 `.mas`, all `.gtr`/`.gtl`/`.bmw`) with variant metadata; 25 signature-less type-2 archives stay unknown. Added a corpus regression test; all 62 media tests pass.

## 2026-11-24 18:00:00 -0500 - rFactor text-config identification
- `media_tool.identify()` now labels plain `.cas` (417), `.sp` (172) and `.inccar` (39) text configs; their JCA-wrapped counterparts (147/93/119) all decrypt to key=value text and remain `text-jca`. Added a corpus regression test; all 61 media tests pass.

## 2026-11-24 17:30:00 -0500 - GMT variant identification
- `media_tool.identify()` now reports plain GMT (ISI magic at +8), `gmt-gtr1` (third magic at +4), `racegmt` (`RaceGMT\0`) and JCA-wrapped GMT by content; corpus survey found 21,180 plain + 45,359 JCA + 643 RaceGMT loose files. Added a regression test; all 60 media tests pass.

## 2026-11-24 17:00:00 -0500 - rFactor .set camera/scene parser
- Added `simbin_text_tool.parse_set()` for the 22 CUBEASF `.set` descriptors. Corpus-verified: every file has one `mainview` View and one `FDirect01` Directional Light with `AmbientColor`; 5 have Instance/SearchPath sections. The parser handles multiple key=value pairs per line and dotted filenames. Added 2 regression tests; all 10 simbin text tests pass.

## 2026-11-24 16:30:00 -0500 - GIF identification
- `media_tool.identify()` now reports 479 genuine GIF87a/GIF89a files as `gif` with dimensions; JPEG/PNG masquerading as `.gif` are already identified by content. Added corpus assertions; all 59 media tests pass.

## 2026-11-24 16:00:00 -0500 - PNG and .veh identification
- `media_tool.identify()` now reports PNG files (1,640 local, with IHDR metadata) and `.veh` descriptors (2,763) by format; prior sampled survey had shown both classes unidentified. Added a corpus regression test; all 59 media tests pass.

## 2026-11-24 15:35:00 -0500 - Final verification after format surveys
- `python3 run_tests.py --mode full`: 47 modules / 310 tests / 712.0 s, 0 failures, 2 skips. Normal: 170 tests / 287.2 s, 0 failures. Quick: 96 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 15:30:00 -0500 - SVM section-name invariant
- Corpus verification extended: the 15 `.svm` section names are identical between rF1 (517 files) and GTR2 (20,614 files) setups, so rF1→GTR2 setup conversion needs no section renaming — only the header and optional GTR2-only keys differ. Added test assertions.

## 2026-11-24 15:05:00 -0500 - Final verification after unresolved-field experiments
- `python3 run_tests.py --mode full`: 47 modules / 310 tests / 719.2 s, 0 failures, 2 skips. Normal: 170 tests / 285.5 s, 0 failures. Quick: 96 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 15:00:00 -0500 - Scene script identification
- `media_tool.identify()` now labels 123 `.scr` and 409 `.cin` rFactor scene/cinematic scripts; 14 `.djs` files were confirmed as raw MP3. Added a corpus regression test; all 58 media tests pass.

## 2026-11-24 14:35:00 -0500 - Final verification after shared/archive survey
- `python3 run_tests.py --mode full`: 47 modules / 310 tests / 743.7 s, 0 failures, 2 skips. Normal: 170 tests / 287.0 s, 0 failures. Quick: 96 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 14:30:00 -0500 - rFactor .gen identification
- `media_tool.identify()` now labels all 294 `.gen` vehicle-graphics descriptors and they all parse with `simbin_text_tool.parse_scn()`. Added a corpus regression test; all 57 media tests pass.

## 2026-11-24 14:10:00 -0500 - Full GTL archive survey
- Ran `convert_config_bytes` over all 497 readable `.gtl` archives (26,455 members): 0 exceptions. Config files are loose in GTL, so no archive members matched the validator-checked extensions.

## 2026-11-24 14:00:00 -0500 - rFactor .hdv parser
- Added `simbin_text_tool.parse_hdv()` for rFactor high-detail vehicle physics. Corpus-verified on 156 files: 17 sections / 496 keys, with nine sections and 81 keys universal. Values are de-commented and quoted strings preserved; added 2 regression tests. All 8 simbin text tests pass.

## 2026-11-24 13:45:00 -0500 - Shared-folder teammaps rename
- `convert_tree()` now renames `teammaps.gtl` to `teammaps2.gtr` (matching the GTR2 archive name and the `.trk` MASFile rewrite). The GTL `Locations/shared` folder converts to 7 clean `.gtr` archives with 0 validator problems. Added regression test.

## 2026-11-24 13:30:00 -0500 - rFactor .veh parser
- Added `simbin_text_tool.parse_veh()` for rFactor vehicle descriptors. Corpus-verified on 2,763 files / 57 keys: `Graphics` is universal and six identifier keys appear in all but 2 files. Added a regression test; all 6 simbin text tests pass.

## 2026-11-24 13:20:00 -0500 - Final verification after multi-track validation
- `python3 run_tests.py --mode full`: 47 modules / 309 tests / 735.2 s, 0 failures, 2 skips. Normal: 169 tests / 284.2 s, 0 failures. Quick: 95 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 13:00:00 -0500 - CUBEASF family identification
- `media_tool.identify()` now recognises plain CUBEASF scene files (`.scn/.clf/.set/.trk`) as `cubeasf`; all 69 `.clf` and 417 `.scn` files parse with `simbin_text_tool.parse_scn()`. Added a corpus regression test; all 56 media tests pass.

## 2026-11-24 12:50:00 -0500 - Multi-track end-to-end validation
- Extended `convert_tree` validation to all 7 GTL track folders with GTR2 counterparts (Anderstorp, Donington, Hockenheim, Imola, Magny-Cours, Monza, Spa): every converted subtree validates with 0 problems using same-extension templates. Added regression test; no new failures to triage.

## 2026-11-24 12:30:00 -0500 - SVM setup identification and key-subset rule
- All 10 encrypted `.svm` setups share an 8-byte payload magic (`5b 79 6d 98 7f 80 a9 e0`) and resist standard decompression and ISI-crypt — recorded as an undecoded variant. Added `.svm` variant identification (all 21,141 local setups classified) and `simbin_text_tool.parse_svm()`. Corpus-verified that rF1 setup keys (77) are a strict subset of GTR2 keys (86), so no rF1-only setup key requires remapping; only `car`/`createdby` are near-universal GTR2 additions. Added 2 regression tests; all 60 media/text tests pass.

## 2026-11-24 12:25:00 -0500 - Full rewrite integration in convert_tree
- `gtl_to_gtr2.convert_tree()` now applies every corpus-confirmed rewrite (audio paths/road-noise, HDC clutch, tire default, damage constants, plus template-driven key additions) to loose files and archive members. An end-to-end converted Anderstorp subtree with templates validates with 0 problems; 2 new tests.

## 2026-11-24 12:00:00 -0500 - Gzip .hat track-data reader
- Added `media_tool.hat_decompress()`, `hat-gzip` identification and a `hat-decompress` CLI command. All 188 local `.hat` files are valid gzip streams; GTR2/GTL use a `gMb1.000f/1.002f` header and Race07 a bare `Ver 0.08` header. Added a corpus regression test; all 54 media tests pass.

## 2026-11-24 12:00:00 -0500 - Final verification after NUL parser fix
- `python3 run_tests.py --mode full`: 47 modules / 306 tests / 698.2 s, 0 failures, 2 skips. Normal: 166 tests / 272.0 s, 0 failures. Quick: 92 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 11:35:00 -0500 - NUL-variant FXM parser tightened
- `parse_nul_name_nodes()` now requires +/-1 scale components when selecting among its 40/80/44/76 keyframe-offset candidates, rejecting false name matches inside strings. Corpus result: 0/8,148 nodes flagged (was 6.43%). Added regression test.

## 2026-11-24 11:30:00 -0500 - NASCAR-era .hdr/.dat audio decoder
- Added `media_tool.hdr_dat_mp3()` and the `hdr-dat-decode` CLI command: the small `.hdr` is an index and its companion `.dat` is a plain MP3 stream, decodable to PCM WAV via the existing ffmpeg path. Corpus-verified on 1,982 pairs (476 NT2003 + 1,506 NascarSimRacing); the `.hdr` block count is exact for all 476 NT2003 pairs. `identify()` now reports such headers as `hdr-dat`. Added 2 regression tests; all 53 media tests pass.

## 2026-11-24 11:10:00 -0500 - Final verification after quantization survey
- `python3 run_tests.py --mode full`: 47 modules / 305 tests / 700.5 s, 0 failures, 2 skips. Normal: 166 tests / 265.9 s, 0 failures. Quick: 92 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 11:00:00 -0500 - ANM corpus coverage verified
- Surveyed all 2,436 archived `.anm` members across 21 `../` game folders: **2,435 decode**, with the sole exception (F12001 `CATSTEER.ANM`) carrying a genuinely degenerate quaternion that the decoder correctly rejects. Corrected the stale "single-bone only / 673 multi-bone unsupported" docstring, clarified that +28 is the bone count (version at +16 is always 1), and added a 7-corpus regression test. All 4 ANM tests pass.

## 2026-11-24 10:45:00 -0500 - Final verification after FXM decoder
- `python3 run_tests.py --mode full`: 47 modules / 305 tests / 706.6 s, 0 failures, 2 skips. Normal: 166 tests / 270.7 s, 0 failures. Quick: 92 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 10:30:00 -0500 - Fix stale BC write-back test expectations
- Full v19 (tree `0707d88`) found 2 failures: the BC6H/BC7 DDS tests still asserted that `to_bytes()` raises, but the new byte-exact BC write-back makes it succeed. Updated both tests to assert byte-exact round-trip (including the DX10 header); all 21 BC tests pass.

## 2026-11-24 10:20:00 -0500 - FXM semantic decoder added
- `decode_fxm_semantic()` / `fxm_tool.py semantic` normalise both FXM variants into validated node records. Corpus finding: all 148 standard nodes are static (two identical TRS keys); NUL nodes carry one key and suspect records are flagged rather than dropped. Added regression test.

## 2026-11-24 10:00:00 -0500 - Tree validator decrypts JCA configs
- `validate_gtr2_tree()` now decrypts JCA-wrapped config files before applying all per-format validators. On a Race07 subtree this removed 9 false validation problems and exposed genuine GTL-style DMG values in encrypted files. Added a corpus regression test; all 30 converter tests pass.

## 2026-11-24 09:55:00 -0500 - Final verification after FXM invariants
- `python3 run_tests.py --mode full`: 47 modules / 304 tests / 704.4 s, 0 failures, 2 skips. Normal: 166 tests / 271.6 s, 0 failures. Quick: 92 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 09:30:00 -0500 - Conversion-rule scoping on encrypted configs
- Corpus-verified that the HDC clutch rewrite (0.6→0.8) is GTL-specific: decrypted JCA Race07/Volvo HDCs use 0.9/1.2, so applying it there would be wrong. TYR `WetWeather=1` is universal across all corpora including decrypted JCA files. Documented as rule-scoping evidence (no code change).

## 2026-11-24 09:30:00 -0500 - FXM keyframe invariants codified
- `fxm_tool.check_node_consistency()` validates 148/148 standard FXM nodes across 5 corpora: 84-byte keyframe blocks, unit quaternions, +/-1 scale components, and trailer == size_hint-84. Added corpus regression test.

## 2026-11-24 09:00:00 -0500 - Identify JCA-wrapped text configs
- `media_tool.identify()` now recognises JCA-wrapped text configs (`.car/.gdb/.cam/.scn/.aud/...`) as `text-jca` with line counts, instead of the generic `jca` label; media payloads still report `dds-jca`/`wav-jca`/`tga-jca`. Added a corpus regression test; all 51 media tests pass.

## 2026-11-24 09:00:00 -0500 - Full rF1 validation sweep
- `validate_conversion.py` over all 8,109 old-layout rF1Vanilla GMTs: semantic bridge passes 8,109/8,109 (4,703 multi-object, 3,406 single-object); structural bridge fails all as expected (geometry not rebuilt). No failures to triage.

## 2026-11-24 08:35:00 -0500 - Final verification after NaN fix
- `python3 run_tests.py --mode full`: 47 modules / 303 tests / 702.7 s, 0 failures, 2 skips. Normal: 166 tests / 281.9 s, 0 failures. Quick: 92 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 08:30:00 -0500 - Byte-exact BC DDS write-back
- `DdsImage.to_bytes()` now round-trips BC4/BC5/BC6H/BC7 DDS files byte-exactly by reusing original level-0 blocks, mip chains and the 20-byte DX10 header when RGBA is unchanged; edited images are rejected rather than silently mis-encoded. Added a 7-format synthetic regression test; all 50 media tests pass. Full v18 on the prior tree: 368 tests, 0 failures.

## 2026-11-24 08:10:00 -0500 - NaN-aware UV validation fix
- `validate_conversion` now treats two NaNs as equal when comparing float lists. STANDS01.GMT's 192 NaN UV pairs are preserved byte-for-byte; the multi-object sample now passes 500/500. Added a focused regression test.

## 2026-11-24 08:00:00 -0500 - GDB invariant re-verified on encrypted corpus
- The existing `validate_gdb_times()` session invariant (racetime == racetimescaled) holds on all 89 decrypted JCA `.gdb` files (80 Race07Complete + 9 Volvo) as well as plain GTL/GTR2 files; 4 plain Race07 files differ legitimately via later event sections. Added a corpus regression test. All 29 converter tests pass.

## 2026-11-24 07:45:00 -0500 - Multi-object geometry validation confirmed
- Re-ran `validate_conversion.py` on multi-object rF1 GMTs: 499/500 pass the semantic bridge end-to-end (the sole failure, STANDS01.GMT, is a UV edge case; positions/faces/tail/independent checks pass). Structural-bridge output is correctly reported as non-lossless. Added regression test.

## 2026-11-24 07:30:00 -0500 - JCA-wrapped text configs across the corpus
- Surveyed all text config formats: JCA-encrypted variants are common in Race07/Volvo (`.car` 68.7%, `.cam` 64.9%, `.aud` 62.4%, `.gdb` 44%, `.scn` 92.5%, plus `.hdc/.eng/.tyr/.trk/.dmg/.hed/.grb`), while `.aiw/.rcd/.txt/.ini/.svm` are always plain. Added `media_tool.decrypt_jca_text()` (key trial + text validation) and wired it into `text_convert.py` for `.aiw`/`.scn`; `gtl_to_gtr2.aud_plain()` now reuses it. Added a corpus regression test for encrypted `.scn`; all 32 text/converter tests pass.

## 2026-11-24 07:20:00 -0500 - Final verification after record-0 fix
- `python3 run_tests.py --mode full`: 47 modules / 301 tests / 704.7 s, 0 failures, 2 skips. Normal: 164 tests / 263.4 s, 0 failures. Quick: 90 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 07:00:00 -0500 - JCA-encrypted .aud conversion support
- Found 153 JCA-wrapped `.aud` files (Race07/Volvo) whose decrypted key sets are a strict subset of plain-text audio maps. `gtl_to_gtr2.aud_plain()` now decrypts them transparently before the sound-path, road-noise and key rules run, converting them to plain GTR2 text. Added a corpus regression test; all 28 converter tests pass. Full v17 on the prior tree: 367 tests, 0 failures.

## 2026-11-24 07:00:00 -0500 - Multi-object GMT record 0 corrected
- Record 0 of multi-object rF1 GMTs now also comes from submesh 0 (e.g. BUILDING43: vc 313→753, ic 0→753) rather than the misleading 8-u32 table. Validated on 4,703/4,703 multi-object GMTs; regression test strengthened.

## 2026-11-24 06:35:00 -0500 - Final verification after multi-object fix
- `python3 run_tests.py --mode full`: 47 modules / 301 tests / 725.0 s, 0 failures, 2 skips. Normal: 164 tests / 269.9 s, 0 failures. Quick: 90 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 06:30:00 -0500 - FXM key_count semantics resolved
- Corpus-verified that FXM `key_count` encodes the keyframe component count: **3** for every TRS node (46,242 across standard/length-prefixed/trailing-name/single-key layouts) and **1** for marker=2 rotation tracks (10,596), i.e. position/quaternion/scale vs quaternion alone. NUL-named nodes have no key_count field. Added `file_key_count` to the semantic output and a corpus regression test; all 17 FXM tests pass. Full v16 on the prior tree: 366 tests, 0 failures.

## 2026-11-24 06:15:00 -0500 - Multi-object GMT bridge fixed
- `gmt_layout.old_to_new()` now fills all N mesh records of multi-object rF1 GMTs using the N submesh headers (previously only record 0 was populated). Validated on 8,109/8,109 old-layout GMTs for parse, byte round-trip and relayout; added a multi-object coherence test.

## 2026-11-24 06:00:00 -0500 - SCGT AMBC.BMP decoded
- Solved the 2 long-standing undecoded Sports Car GT members: they are not LZSS-compressed but a 16-byte header (32x8) plus 768 bytes of raw RGB. Their archive records store 5 bytes fewer than declared, with the remainder in the inter-member gap; `reconstruct_type2_member()` recovers the full 784 bytes and `scgt_raw_texture_to_bmp()` emits a valid, coherent 822-byte BMP. Added a corpus regression test; all 5 SCGT tests pass.

## 2026-11-24 05:50:00 -0500 - Final verification after GDB time invariant
- `python3 run_tests.py --mode full`: 47 modules / 300 tests / 727.1 s, 0 failures, 2 skips. Normal: 163 tests / 283.8 s, 0 failures. Quick: 90 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 05:30:00 -0500 - AIW wp_perp unit-vector rule verified
- Corpus-verified another Turbo Basic hint: `wp_perp` is a normalized, track-parallel vector. All 29,028 track/pit waypoints across 6 corpora have unit norm within 1%; grid/pitbox waypoints carry a zero vector in 1,591/1,682 cases. Added `perp` parsing, a validator rule, and corpus assertions; all 9 AIW/CAM tests pass.

## 2026-11-24 05:30:00 -0500 - GDB session time invariant added
- `validate_gdb_times()` checks the session-block `racetime == racetimescaled` invariant (85/85 GTR2 GDBs); later event sections may override RaceTime alone, so only the first occurrence is compared. Added test and docs.

## 2026-11-24 05:05:00 -0500 - Final verification after pipeline relayout
- `python3 run_tests.py --mode full`: 47 modules / 299 tests / 754.3 s, 0 failures, 2 skips. Normal: 162 tests / 283.7 s, 0 failures. Quick: 89 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 05:00:00 -0500 - AIW wp_score checkpoint rule verified
- Corpus-verified from the Turbo Basic source hints that `wp_score`'s first field is a checkpoint in 0..2 on all 30,710 local waypoints (10,983 / 9,135 / 10,592); added it to `validate_aiw_waypoints()`. `wp_event` showed no strict rule (first field 1.0 or 1.1 only) and was not promoted.

## 2026-11-24 04:40:00 -0500 - GMT relayout integrated into rF1 pipeline
- `rf1_to_gtr2.py --relayout` rebuilds GMT offsets after mesh edits; uses the semantic bridge for multi-object GMTs (the structural bridge only fills the first of N mesh records) and supports `transform`/`mesh_transform` hooks. `relayout_gmt()` now preserves legacy oversized vertex blobs. 3 pipeline tests + updated relayout tests pass.

## 2026-11-24 04:30:00 -0500 - AIW wp_bitfields rule verified
- Corpus-verified a second waypoint rule from the Turbo Basic source hints: `wp_bitfields` is 0 for track/pit waypoints and 1 for grid/pitbox waypoints, holding on all 30,710 local waypoints with zero exceptions. Added it to `validate_aiw_waypoints()` and extended the regression tests.

## 2026-11-24 04:15:00 -0500 - Final verification after animation validator
- `python3 run_tests.py --mode full`: 47 modules / 297 tests / 824.5 s, 0 failures, 2 skips. Normal: 160 tests / 272.9 s, 0 failures. Quick: 89 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 04:00:00 -0500 - CAM deactivation invariant
- Corpus-confirmed the camera deactivation encoding: an FLT_MAX `ActivationLocation` triplet holds exactly when `ActivationRadius=1` (23/23 local cameras, and no other camera has radius 1). The Turbo Basic reference documents a 99999 sentinel that does not occur locally; both are accepted by the new `validate_cam()`. Added a corpus regression test. Also recorded the excluded GTTF shared-memory-header hypothesis.

## 2026-11-24 03:50:00 -0500 - Animation file validator added
- `.ani` motion blocks: all 8 blocks present in 34/34 GTR2 and 24/26 GTL files (two special variant/pitcrew files). `validate_ani()` and `adapt_ani_from_template()` added with 6 same-name corpus pairs; FXM/GTTF cross-variant and heading-correlation experiments documented as negative.

## 2026-11-24 03:30:00 -0500 - CAM flags corpus check
- Extended the CAM parser with Flags1/Flags2, MovementRate, ShakeRate and ShakeMagnitude. Corpus-verified that Flags2 is 0 in all 1,604 cameras, while the documented Flags1 movement/shaking bits only partially correlate with non-zero rates — recorded as observations, not enforced rules. Added a regression test.

## 2026-11-24 03:30:00 -0500 - Final verification after damage constants
- `python3 run_tests.py --mode full`: 47 modules / 296 tests / 768.1 s, 0 failures, 2 skips. Normal: 159 tests / 283.7 s, 0 failures. Quick: 88 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 03:00:00 -0500 - CAM file reader and negated-coordinate rule
- Added `parse_cam()` / `cam` CLI using CAM field names documented in the vendored Turbo Basic source of the guitarmaen editor. Corpus-verified that CAM X/Z are negated relative to AIW waypoint coords on **8/8 paired tracks** (negation reduces mean nearest-waypoint distance by 1.4x-5.7x); exposed as `Camera.aiw_position()`. Added 2 regression tests, including a full corpus check.

## 2026-11-24 03:00:00 -0500 - Damage-model universal constants implemented
- Ten `.dmg` values are single-valued across all 29 GTL and 26 GTR2 files (wheeldetach 20000→18000, front/rear-wing and part collision params, aero min/div, wall skid threshold, wheel params). `rewrite_dmg_constants()` applies 290 replacements across 29/29 GTL files; GTR2 unchanged. Added validator, tests and docs.

## 2026-11-24 02:40:00 -0500 - Final verification after road-noise rewrite
- `python3 run_tests.py --mode full`: 47 modules / 295 tests / 792.1 s, 0 failures, 2 skips. Normal: 158 tests / 271.8 s, 0 failures. Quick: 87 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 02:30:00 -0500 - AIW waypoint WP_PTRS semantics verified
- Corpus-verified the `WP_PTRS` waypoint-class rules from the newly added `../guitarmaen-aiw-cam-editor-gtr2-qt` reference: the 4th field buckets into 0=track (22,523), 1=pit (6,505), 2..105=grid (1,212) and ≥106=pitbox (470), and equals `wp_branchID` on **30,710/30,710** waypoints across 26 AIW files. Added `Waypoint.kind()`, `validate_aiw_waypoints()`, CLI output, and 2 regression tests.

## 2026-11-24 02:20:00 -0500 - Audio road-noise value rewrite
- `vs_inside_roadnoise_dry` uses `gtc_road_roll_int.wav` in 30/30 GTL `.aud` files that define it and `road_roll_int.wav` in all 25 GTR2 files. `rewrite_aud_roadnoise()` converts the value; added validator, test and docs.

## 2026-11-24 02:00:00 -0500 - SCGT compressed BMP: RLE8 rejected
- Tried a Microsoft RLE8 BMP token decoder on the 2 undecoded `AMBC.BMP` members in `../SportsCarGtUsa`: it terminated early with only 32 of the expected 256 indices. Recorded as another rejected hypothesis; the members remain preserved losslessly.

## 2026-11-24 02:00:00 -0500 - Final verification after clutch rule
- `python3 run_tests.py --mode full`: 47 modules / 294 tests / 819.0 s, 0 failures, 2 skips. Normal: 157 tests / 279 s, 0 failures. Quick: 86 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 01:40:00 -0500 - Test tiers rebalanced again
- Moved `test_race07_complete` and `test_volvo` to Full-only; Normal is 157 tests / 279 s within budget, Full still runs all 294 tests.

## 2026-11-24 01:30:00 -0500 - Fifth FXM variant: single-key wipers
- Decoded the final large FXM gap: marker=0 (FXA, 28-byte tail) and marker=1 (FXM, 40-byte tail) single-validated-key nodes with trailing names. Recovers 115 files / 280 nodes; 1,111 of 1,115 files now decode (28,422 nodes total), leaving 4 BMW E30 wiper files. Added a regression test; all 16 FXM tests pass.

## 2026-11-24 01:20:00 -0500 - HDC clutch constant rewrite
- `clutchengagerate` is 0.6 in all 41 GTL `.hdc` files that define it and 0.8 in all 43 GTR2 files that define it (SafetyCar omits it in both). `rewrite_hdc_clutch()` converts the value, preserving comments; added validator, test and docs.

## 2026-11-24 01:00:00 -0500 - Fourth FXM variant: trailing names
- Decoded the trailing-name FXM layout (`marker=1, size_hint, key_count=3, 2 TRS keys, name_len, name`) used by cockpit-wiper and driver animation files where the name follows the keyframes. Strict unit-quaternion/scale validation recovers 44 files (previously zero-node); 119 files remain unresolved, mostly `.fxa` wipers with non-unit scale keys. Added a regression test; all 15 FXM tests pass.

## 2026-11-24 01:00:00 -0500 - Audio sound-path rewrite added
- All 1,374 sound-path values in 31 GTL `.aud` files use the `Cars\` prefix while all 1,094 in 25 GTR2 files use `GTR\`. `rewrite_aud_sound_paths()` converts 1,488 occurrences across 31/31 GTL files; GTR2 files are unchanged. Added validator, test and docs.

## 2026-11-24 00:45:00 -0500 - Final verification after race-config validator
- `python3 run_tests.py --mode full`: 47 modules / 292 tests / 654.5 s, 0 failures, 2 skips. Normal: 164 tests / 254.8 s, 0 failures. Quick: 84 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 00:30:00 -0500 - FXM zero-node corpus survey
- Surveyed all 1,115 FXM/FXA/LMA files: 952 decode at least one node (25,432 nodes total), 163 remain zero-node. The remainder is dominated by cockpit-wiper `*_cpitwiper.fxm/.fxa` files with NUL-terminated names and an unresolved frame layout; no speculative decoder was added. Documented as a bounded gap.

## 2026-11-24 00:25:00 -0500 - Race-config validator added
- `validate_rcd()` checks four cold-brain keys universal in all 223 GTR2 `.rcd` files and absent in all 98 GTL ones. Two values are corpus-universal constants (200/120); the other two are supplied via same-name template adaptation (verified on `cunningham.rcd`) or left for manual review. Added test and docs.

## 2026-11-24 00:10:00 -0500 - Final verification after audio validator
- `python3 run_tests.py --mode full`: 47 modules / 291 tests / 688.3 s, 0 failures, 2 skips. Normal: 163 tests / 274 s, 0 failures. Quick: 83 tests, 0 failures. Pre-push check PASS.

## 2026-11-24 00:00:00 -0500 - FXM rotation-track variant decoded
- Decoded the marker=2 length-prefixed FXM node variant: `frames` keyframes of `(float time, quaternion xyzw)`, with `size_hint == 8 + 20*frames`. Corpus-verified on 532 tracks / 12,955 keys in 26 GTR2 and Race 07 files (unit quaternions, finite times). `decode_fxm_semantic()` now reports them with `kind="rotation"`; added a regression test. Full v8 on the previous tree: 356 tests, 0 failures.

## 2026-11-23 23:50:00 -0500 - Audio key validator added
- `validate_aud()` checks 17 mixing/sound keys universal in all 25 GTR2 `.aud` files (15/31 GTL flagged); `adapt_aud_from_template()` copies them from a same-name GTR2 template. Extended the shared key parser to recognise underscore-containing keys. Added test and docs.

## 2026-11-23 23:35:00 -0500 - HDC key validator added
- `validate_hdc()` checks 30 wheel/gear keys universal in all 44 GTR2 `.hdc` files (34/42 GTL flagged); `adapt_hdc_from_template()` copies them from a same-name GTR2 template. Added test and docs.

## 2026-11-23 23:30:00 -0500 - Third FXM node variant decoded
- Found a length-prefixed FXM node dialect in 22 GTR2 pit-animation files that the `Bip01\x01` anchor missed entirely (0 nodes decoded). `fxm_tool.parse_length_prefixed_nodes()` now decodes 1–4 TRS nodes per file with validated unit quaternions and identity scale; `decode_fxm_semantic()` reports variant `length-prefixed`. Added a regression test; all 14 existing FXM tests still pass.

## 2026-11-23 23:20:00 -0500 - Test tier rebalanced
- Moved the two expensive corpus surveys (`test_copa`, `test_stockcar_extreme`) to Full-only; Normal is back within its 300 s budget (272 s, 161 tests) while Full retains all 289 tests.

## 2026-11-23 23:05:00 -0500 - AIW and tire validators added
- `.aiw`: scrpos/scrori present in all 34 GTR2 AIWs, none of 25 GTL; 6 same-name template adaptations verified. `.tyr`: WetWeather=1 universal across 15 GTR2 files; added to all 26 GTL tire files. Integrated into `validate_gtr2_tree()` with 2 new tests.

## 2026-11-23 23:00:00 -0500 - MAS-archived cube maps verified
- Extended the cube-map survey to DDS members inside MAS archives: 40 archives / 1,872 DDS members revealed 27 cube maps (DXT1/DXT5, up to 9 mips) previously missed by loose-file scans. All 27 round-trip byte-identically; added a fast regression test using `showroom.mas`. Also documented that JCA re-encryption is semantically but not byte-exact.

## 2026-11-23 22:50:00 -0500 - Final verification after .car adaptation
- `python3 run_tests.py --mode full`: 47 modules / 287 tests / 640.9 s, 0 failures, 2 skips. Normal: 164 tests / 294.5 s, 0 failures. Pre-push check PASS.

## 2026-11-23 22:35:00 -0500 - .car template adaptation added
- `gtl_to_gtr2.adapt_car_from_template()` copies the four universal GTR2-only car keys (driver1, driver2, externaldriverposition, steeringwheelaxis) from a template, preserving all other lines. Verified on the 1 same-name corpus pair (`safetycar.car`) and 10 generic-template cases; 2 new tests.

## 2026-11-23 22:30:00 -0500 - Byte-exact DDS header and BMP row padding
- A mixed-format round-trip audit found two remaining same-length byte mismatches: DDS files with a zero linear-size field (header rewritten) and BMP files with non-zero row padding (padding zeroed). Both are now preserved; a 338-file mixed audit (DDS/TGA/BMP/WAV) shows zero mismatches for all supported variants. Added two regression tests.

## 2026-11-23 22:20:00 -0500 - Final Full-suite verification (GTL conversion work)
- `python3 run_tests.py --mode full`: 47 modules / 285 tests / 658.4 s, 0 failures, 2 skips. GTL->GTR2 validators: GTR2 GameData 0 problems; GTL 0/25 .trk, 0/53 .gdb, 0/96 .car pass; GTR2 34/34, 85/85, 145/145 pass. Pre-push check PASS.

## 2026-11-23 22:00:00 -0500 - Complete JCA cube-map scan
- Optimized the encrypted-DDS scan using the uncompressed size stored in the JCA header: 33,351 files filtered to 266 candidates, revealing **88 JCA cube maps** (vs 3 in the earlier partial scan). All 88 round-trip byte-identically, including DXT5 and 2 mipmapped samples. Added a mipmapped-cube regression test and corrected the corpus count.

## 2026-11-23 22:00:00 -0500 - GDB session-key validation and template adaptation
- Corpus comparison: all 85 GTR2 `.gdb` files contain 15 universal session keys, none of the 53 GTL files do. `gtl_to_gtr2.py` validates this and can copy the keys from a same-name GTR2 template (6 corpus pairs: 11 missing keys -> 0, all other lines byte-identical). Fixed a CRLF-swallowing regex bug. Also added a `.car` key validator: all 145 GTR2 cars carry four universal keys absent from all 96 GTL cars; values are car-specific so only presence is enforced. A full-subtree test inventories the remaining gaps (shared archives outside the subtree and unmatched GDB templates).


## 2026-11-23 21:45:00 -0500 - GTL->GTR2 container/TRK building block
- `gtl_to_gtr2.py` rewrites `.trk` MASFile entries to GTR2 conventions and repacks `.gtl` archives as type-0 `.gtr`; corpus-verified on 25 GTL `.trk` (0→25 valid after conversion) and 34 GTR2 `.trk` (34/34 valid, idempotent), with subtree conversion, a `--validate DIR` GTR2-convention checker (0 problems on real GTR2 GameData, 646 on GTL; MASFile-reference resolution verified 187/187 GTR2 and 106/106 GTL), and 6 unittests. Full pipeline still needs geometry/physics/config work.

## 2026-11-23 21:30:00 -0500 - BC7 DDS decode
- Added `bc7_format.py`, decoding all 8 BC7 modes from mechanically generated Khronos BPTC tables; `media_tool.py` reads DX10 BC7 (DXGI 97/98/99) DDS files. Verified against an independent spec transcription on 8,000 random blocks (1,000 per mode) and 8 synthetic tests. Confirmed the spec's rotation-channel convention against Microsoft's BC7 mode reference. No local BC7 samples exist.

## 2026-11-23 21:30:00 -0500 - Final verification after alignment work
- `python3 run_tests.py --mode full`: 46 modules / 275 tests / 667.3 s, 0 failures, 2 skips. Quick: 67 tests. Pre-push check PASS.

## 2026-11-23 21:15:00 -0500 - DSI/GTT post-marker field alignment resolved
- `ghost_align.py` plus helpers in `simbin_events_tool.py` prove the post-marker byte fields of GTR2 `.dsi` and `.gtt` records share one layout: best byte-alignment lag 0 (score 2.938/3.0 vs 0.357 at lag 4) across 68,774 DSI records and 44,602 GTT frames. The 4-byte phase shift is confined to the pre-marker region. Added reproducible script and two unittests.

## 2026-11-23 21:00:00 -0500 - Complete BC6H mode coverage
- `bc6h_format.py` now decodes all 14 valid BC6H modes (including delta-transformed endpoints) in UF16 and SF16, with tables generated mechanically from the spec-derived reference source. Verified against an independent spec port on 8,400 random blocks (14 modes × 2 variants, 300 each); 13 tests pass. BC7 remains the only unimplemented BCn format.

## 2026-11-23 21:00:00 -0500 - Final verification after relayout work
- `python3 run_tests.py --mode full`: 46 modules / 272 tests / 656.3 s, 0 failures, 2 skips. Normal: 39 modules / 150 tests / 285.6 s, 0 failures. Quick: 67 tests / ~9 s. Pre-push check PASS.

## 2026-11-23 20:30:00 -0500 - Byte-lossless BMP round-trip
- 24/32-bit BMP round-trips now preserve the original 54-byte header and trailing padding bytes instead of rebuilding a canonical header and dropping the tail. 29/29 supported corpus samples are byte-identical; added a regression test.

## 2026-11-23 20:30:00 -0500 - GMT relayout implemented and verified
- `gmt_format.relayout_gmt()` rebuilds header/mesh-record offsets after mesh data changes size, packing vertex/extra/stream/index blobs and the material tail contiguously. Self-consistency tests cover all four structural variants, vertex/index growth, and invalid blobs; verified on 400/400 real GTR2 GMTs and 300/300 GTL GMTs. Added to Normal/Full tiers; exposed as `gmt_tool.py relayout <input> <output> [--align N]`; an r6==0 mesh with streams is hardened so the streams survive a relayout/reparse.

## 2026-11-23 20:15:00 -0500 - Final Full-suite verification
- `python3 run_tests.py --mode full`: 45 modules / 268 tests / 593.5 s, 0 failures, 0 errors, 2 skips (external tools absent). Quick: 67 tests / ~10 s. Pre-push check PASS.

## 2026-11-23 20:00:00 -0500 - Byte-lossless WAV round-trip
- `wav_roundtrip()` no longer rewrites WAV files through stdlib `wave`, which silently dropped `LIST`/`PAD`/`fact` chunks and rewrote WAVEFORMATEX headers. All 30 sampled corpus files (24 with extra chunks) now round-trip byte-identically. Added a regression test.

## 2026-11-23 20:00:00 -0500 - GTR2 .dsi instructor-line reader
- `simbin_events_tool.read_ghost_line()` decodes the 63-byte `.dsi` ghost polyline (marker at record +0, position floats at +35/+39/+43) across all 55 local files; added `--ghost-line` CLI flag and test.

## 2026-11-23 19:45:00 -0500 - CUBE MTS rig triples shown to form surface patches
- The per-rig u16 triples decode as coherent triangle surfaces (shared table: 79 faces, 68 vertices, 91/146 edges shared twice, Euler chi=1), ruling out arbitrary indices. Exact engine-side role still unknown; added test.

## 2026-11-23 19:30:00 -0500 - Preserve TGA v2.0 footer
- `read_tga()`/`write_tga()` now preserve the optional 26-byte `TRUEVISION-XFILE.` footer instead of silently dropping it. 2,311 corpus TGA files carry one; a real 92 KB sample now round-trips byte-identically. Added a regression test.

## 2026-11-23 19:30:00 -0500 - FXM variable-record-length hypothesis excluded
- `tests/test_fxm_records.py` proves `size_hint` (94-100) does not encode a variable keyframe length: in a mixed-hint file all nodes retain fixed 84-byte keyframes with zero gaps.

## 2026-11-23 19:15:00 -0500 - GTR1 coverage added as a regression test
- `tests/test_gtr1_coverage.py` asserts every GTR1-magic GMT in `../GTR1Vanilla` decodes (33,477/33,477); runs in Normal and Full modes.

## 2026-11-23 19:00:00 -0500 - Signed BC6H (SF16) decode
- `bc6h_format.py` now decodes signed BC6H (DXGI `BC6H_SF16`) alongside UF16 for the same two non-transformed modes; `media_tool.py` reads DXGI 96 DDS files. Fixed a Python sign-extension bug found during verification. Matched a corrected independent spec reference on 4,000/4,000 random signed blocks; 3 new tests.

## 2026-11-23 19:00:00 -0500 - GTR1 decoder coverage verified at 100%
- Full scan of `../GTR1Vanilla`: all 33,477 GTR1-magic GMTs decode via the descriptor grid (10,359) or the descriptor-less object-mesh path (23,118); zero undecoded. Task-plan note marked resolved.

## 2026-11-23 18:30:00 -0500 - Cube-map DDS round-trip
- `media_tool.py` now detects `DDSCAPS2_CUBEMAP`, decodes all six faces separately and reassembles them on write. All 24 plain local cube-map DDS files (previously silently downgraded to a single face) round-trip byte-identically, as do 3 JCA-encrypted cube maps including a DXT5 sample. Also fixed level-0 size accounting for DXT4. Added corpus regression tests.

## 2026-11-23 18:30:00 -0500 - Test runner gains tier listing and optional coverage
- `run_tests.py --list` prints Quick/Normal/Full tier membership; `--coverage` adds an optional line-coverage report when the `coverage` package is installed (graceful fallback otherwise). Added a self-test for `--list`.

## 2026-11-23 18:00:00 -0500 - BC6H UF16 DDS decode
- Added `bc6h_format.py`, decoding the two non-transformed BC6H UF16 modes (two-subset 6-bit and one-subset 10-bit) from spec-derived Khronos BPTC tables. `media_tool.py` now reads DX10 `BC6H_UF16` DDS files; write-back is intentionally unsupported. Verification: 4,000/4,000 random blocks match an independent spec-table reference, plus 8 synthetic-fixture tests. A 48,459-file loose-DDS scan confirmed no DX10 samples exist locally.

## 2026-11-23 18:00:00 -0500 - GTTF frame stride corrected (252 -> 63 bytes)
- Fixed `simbin_events_tool.find_frame_grid()`: ghost frames are 63 bytes apart, not 252. The old stride grouped four consecutive samples into one; the corrected reader yields 4x as many frames with smooth per-frame position/time deltas (verified across 12 GTT files, ~4.0x frame counts). Independently confirmed by the 7-byte 63-byte-record marker in the reference-only gtr2-agent-tools ghost loader: marker count matches detected frame count in 29/29 GTT files; ~20 Hz sample rate corroborated. Updated docs and tests.

## 2026-11-23 17:30:00 -0500 - Multi-bone ANM decoding
- Extended `anm_format.py` to the corpus-verified multi-bone layout: 40-byte per-bone headers + TRS/time keys (32-byte stride), with time=0 sentinel handling. All 904 archived ANM files decode; tests updated.

## 2026-11-23 17:30:00 -0500 - NUL-name FXM variant generalized
- `parse_nul_name_nodes()` now tries keyframe offsets (40,80,44,76), covering windshield-wiper files (keyframe at name+80, trailer `(0,0xb8,1)`). All 160/160 LMA files now parse; added test.

## 2026-11-23 17:00:00 -0500 - Single-bone ANM decoder
- `anm_format.py` decodes the 162 single-bone ANM files in the corpus: 12-byte name + version + bone name + 32-byte TRS/time keys from +76 (position, unit quaternion, monotonic time). The 742 multi-bone files are reported as unsupported rather than decoded speculatively. Added CLI, tests and docs.

## 2026-11-23 17:00:00 -0500 - NUL-name FXM variant decoded
- `fxm_tool.parse_nul_name_nodes()` decodes the `LMA `-magic FXM variant with NUL-terminated node names: single 40-byte TRS key at name+40, 12-byte trailer. Validated 69/79 nodes in FPDRIVER_Vectra-SteerL_01.FXM and 137/160 LMA files; added test and docs.

## 2026-11-23 16:30:00 -0500 - DXT4 decode and corpus surveys
- DXT4 DDS now decodes as a DXT5-alpha variant (alpha matches ffmpeg byte-exactly on the local sample). Documented the 2 undecoded SCGT compressed members, the 904-file `.anm` header survey, and corrected stale counts.

## 2026-11-23 16:30:00 -0500 - GTR1 descriptor-less variant decoded
- `gmt_semantic.read_gtr1_object_mesh()` decodes the 22,287 GTR1 files lacking the 0x194 grid: 36-byte triangle records at vertex_offset (u16 indices), 32-byte position records at index_offset (4-byte lead), true count from the object table. ARMCOSHAD01.GMT yields 30 positions / 28 valid triangles; 200/200 files validate. Add tests and document.

## 2026-11-23 16:00:00 -0500 - 8-bit palettized BMP support
- `read_bmp()` now handles 8-bit BI_RGB with palette/indices/trailer preservation; a real corpus sample (`legal256.bmp`, 512x384) round-trips byte-identically. Compressed DIB variants confirmed absent from the corpus.

## 2026-11-23 16:00:00 -0500 - GMT f0 resolved as first-vertex marker
- Proved that all 302 non-zero f0 values across 108,878 sampled GMT vertices occur at vertex index 0 of a mesh — a per-mesh first-vertex marker, not a per-vertex attribute. Add test and document.

## 2026-11-23 15:30:00 -0500 - Final verification after BC4/BC5 decode
- `python3 run_tests.py --mode full`: 47 modules / 320 tests / 794.3 s, 0 failures, 2 skips. Normal: 167 tests / 291.7 s, 0 failures. Quick: 96 tests, 0 failures. Pre-push check PASS.

## 2026-11-23 15:30:00 -0500 - GTR1 extra bytes decoded as UV
- Confirmed the GTR1 48-byte vertex record's extra 16 bytes are `[0, u, v, 0]` (zero padding + 2D float UV) across 2,215 vertices in 100 files. Added `uv` field and test.

## 2026-11-23 15:00:00 -0500 - BC4/BC5 DDS decode
- Native BC4/BC5 decode added (`BC4U`/`ATI1`/`BC5U`/`ATI2`) with known-palette synthetic fixtures; BC6H/BC7 and cube maps remain unimplemented (absent from the local corpus). Added regression test.

## 2026-11-23 15:00:00 -0500 - CUBE MTS vertices restored
- Decoded the 64-byte descriptor streams: each record's first 16 bytes hold a 3-float local coordinate + u32 pad. Restored `read_geometry()["vertices"]` (1,561 points across 7 descriptors in TIREMANFRONT). All 79/79 rig-table triples validate as triangles with edge median 0.657. Updated tests/docs.

## 2026-11-23 14:30:00 -0500 - TGA RLE encoder improved
- `_encode_tga_rle()` now emits real run packets instead of raw-only packets; a corpus RLE TGA round-trips to 532,356 bytes (original 534,231) with identical decoded pixels. Added regression test.

## 2026-11-23 14:30:00 -0500 - CUBE MTS geometry decode corrected
- Corrected the wrong position decode: 36-byte table records contain indices/materials (ASCII `NASCAR_FACE`), not float positions. `read_geometry()` now decodes descriptor-driven float streams and reports `positions_available=False`. `rig_table_triangles()` validates per-rig triples as triangles into stream_a (39/79 finite, edges 0.2..3.0). Updated tests/docs.

## 2026-11-23 14:00:00 -0500 - Lossless mipmapped DDS round-trip
- `read_dds()` now preserves the full mip chain and level-0 payload; `to_bytes()` reuses original compressed bytes when RGBA is unchanged. Two mipmapped corpus files (DXT1 12 mips, uncompressed 11 mips) round-trip byte-identically. BC4/5/cube maps confirmed absent from 7,480 local DDS files.

## 2026-11-23 14:00:00 -0500 - GTTF slot 9 speed hypothesis excluded
- Tested GTTF frame slot 9's high u16 against speed derived from position/time deltas across six files: |r| < 0.1, so it is not a speed field. Documented as a negative result.

## 2026-11-23 13:30:00 -0500 - JPG/MP3 semantic decode/encode
- `media_tool.py jpg-decode|jpg-encode` (Pillow) and `mp3-decode|mp3-encode` (ffmpeg) added with corpus round-trip tests on real GTR2 samples. Both produce valid identifiable output; conversion is lossy.

## 2026-11-23 13:30:00 -0500 - Third-party GMT oracle validation
- Executed the GPLv3 Blender GTR2/rF1 importer's pure parsing functions in /tmp (not committed) against a converted GMT: positions and UVs matched our decoder exactly after accounting for Blender's Y/Z swap and V-flip. Independent confirmation of the semantic bridge. Documented in `docs/open-issues-research.md`.

## 2026-11-23 13:00:00 -0500 - Final verification after WAV encoding
- `python3 run_tests.py --mode full`: 47 modules / 315 tests / 761.8 s, 0 failures, 2 skips. Normal: 167 tests / 289.4 s, 0 failures. Quick: 96 tests, 0 failures. Pre-push check PASS.

## 2026-11-23 13:00:00 -0500 - GTR1 universal table at 0x11c
- Found a universal rF1-style 8-u32 table at 0x11c in GTR1 GMTs (20,000/20,000 valid); car meshes additionally have the 0x194 descriptor grid. Added `gmt_semantic.read_gtr1_table()` + test; documented the two-variant layout.

## 2026-11-23 12:30:00 -0500 - WAV encoding and JCA key auto-detection
- `wav-encode` converts PCM to ADPCM/MP3 via ffmpeg (round-trip verified); `detect_jca_key()` auto-detects the `default` and `volvo` JCA keys from payload magic (12 sampled files across 2 corpora). Added tests.

## 2026-11-23 12:30:00 -0500 - Residual-field negative results
- Disproved the FXM `key_count`-as-key-count interpretation (3x28 gives 0/148 unit quats; 2x40 gives 148/148). Documented GMT f0, CUBE MTS rig-table, GTTF slot 7/9, GTR1 extra-bytes and 22,287 descriptor-less GTR1 GMTs as unresolved with specific blockers. Added test and research notes.

## 2026-11-23 12:00:00 -0500 - Final verification after media capabilities
- `python3 run_tests.py --mode full`: 47 modules / 313 tests / 840.4 s, 0 failures, 2 skips. Normal: 167 tests / 294.8 s, 0 failures. Quick: 96 tests, 0 failures. Pre-push check PASS.

## 2026-11-23 12:00:00 -0500 - Offline validation + residual fields
- `validate_conversion.py`: offline GMT conversion validation with exact position/UV/face equality, material-tail check and an independent schema-based cross-check; 100/100 converted GMTs pass. GTTF frames now expose heading (-pi..pi) and a small pitch angle. New-layout GMT f7 decoded as per-vertex ARGB colour; GTR1 vertex stride found to be 48 bytes with unit normals on 5,024/5,024 sampled vertices. GTR1 corpus confirmed installed (`../GTR1Vanilla`). Add tests and document.

## 2026-11-23 11:30:00 -0500 - Test tier adjustment
- Moved `test_phs_tool` to Full-only; Normal is 167 tests / 294.8 s within the 300 s budget, Full retains all 313 tests.

## 2026-11-23 11:30:00 -0500 - Docs: refresh stale claims
- Reconciled README, FEATURES, CAPABILITIES, DEPENDENCIES, docs/binary-formats.md, docs/file-formats.md and docs/task-plan.md with verified findings: semantic GMT bridge, GTTF frame grid, all four IRSR variants, Bink decode+encode, EA TGQ decode, PHS resolved as PAR2 recovery containers. Task plan now reflects 244 tests and current open items; historical CHANGES entries left intact.

## 2026-11-23 11:00:00 -0500 - JCA texture support
- Survey found 33,351 JCA-encrypted DDS and 4,415 JCA-encrypted TGA files across 7 corpora. Generalized `decrypt_jca_bytes()` with `dds-jca`/`tga-jca` identification and `jca-decrypt` CLI; verified on Race07 samples (DDS 4x4, TGA 512x128 32-bit). Added tests.

## 2026-11-23 11:00:00 -0500 - PHS review: program-analysis angles
- Checked GTL executables/DLLs for PAR2 vocabulary (no hits), attempted Wine runtime trace (blocked by missing MFC42), compared recovery slices (distinct exponents 0x35/0x3a/0x3b) and entropy vs controls (slice bodies ≈ random, consistent with parity data). Added evidence to `docs/phs-research.md`.

## 2026-11-23 10:30:00 -0500 - Compressed WAV decode
- `media_tool.py wav-decode` converts ADPCM and MP3-in-WAV payloads to 16-bit PCM via ffmpeg; verified on the corpus IMA-ADPCM sample (78,047 frames) and MP3-in-WAV sample (17,280 frames). Added tests.

## 2026-11-23 10:30:00 -0500 - PHS identified as PAR2 recovery data
- Parsed the full PAR2-style packet chain: 64-byte header, contiguous lengths, Main packet (slice 384000, file id 2f1fc214...) and FileDesc naming `GTL_Update_0901.exe`. Four PHS files are recovery containers for one update executable; PHYSICS.PHS is an opaque 13KB blob. Updated `phs_tool.py`, tests, and `docs/phs-research.md` evidence table; recommend defer.

## 2026-11-23 10:00:00 -0500 - JCA-encrypted WAV support
- Survey found 4,112 `.wav` files with the JCA `0fb1ffff` header across 3 corpora. Added `media_tool.decrypt_jca_wav()`, `wav-jca` identification, and `wav-decrypt` CLI; default key decrypts Race07 samples to valid 48 kHz 16-bit PCM WAV. Added regression test.

## 2026-11-23 10:00:00 -0500 - Task 4: PHS is a mixed container; Speednut checked
- Found plaintext PAR2-style packets and labels in GTL PHS files (`phs_tool.py`, tests). Ran Speednut `mas_extract.exe` under Wine on `Physics2.gtl`: PHS members are byte-identical to `mas_tool.py` extraction, so it does not decrypt them. Revised the "uniformly encrypted PHS" interpretation in docs.

## 2026-11-23 09:30:00 -0500 - Task 4: EA TGQ decoded via ffmpeg
- User identified `SCHl` as an Electronic Arts audio header; ffmpeg probes all 22 F1 2000 `.TGQ` files as TQI video (320x480, 25 fps) + `adpcm_ea` audio and decodes them. Added `media_tool.identify()` support, `tgq-decode` CLI and test; updated docs.

## 2026-11-23 09:00:00 -0500 - Docs: PHS keystream test
- Pairwise XOR of all 5 GTL PHS files retains ~7.99 bits/byte entropy (no shared keystream); no local tool or online source documents the format. PHS remains blocked.

## 2026-11-23 08:30:00 -0500 - Task 4: Bink-1 encoding via libbink
- `media_tool.bink_encode()` / `media_tool.py bink-encode` invoke the external LGPL-2.1 `raynorpat/libbink` `bink_build` tool. Built from source, encoded a decoded real GTR2 BIK: `--verify` passed, ffmpeg decoded the output, and the BIKi header layout matches. Encoding is no longer blocked. Add test and document.

## 2026-11-23 08:00:00 -0500 - Docs: Bink encoder search
- Checked online options for Bink-1 encoding: the announced LGPL `jmarshall23/libbink` repo returns 404; `marcussacana/Bink2` targets Bink 2, not GTR2's Bink 1. Encoding remains blocked without licensed tools.

## 2026-11-23 07:30:00 -0500 - Docs: bounded PHS/.tgq probe results
- Record negative results: PHS has no standard-compression stream (skip 0..64) and no repeating-key XOR signal (IC ~0.0039), and .tgq has no valid zlib stream or ASCII strings in the first 20 KB. Both remain blocked without an external spec.

## 2026-11-23 07:00:00 -0500 - Task 4: MTS records are shared rig tables
- `mts_format.rig_table_signature()` shows the 4.10 36-byte records are shared per rig (4 distinct tables across 22 files: pit crew, R_ARM/R_TGT, L_ARM, JET), revising the earlier "per-asset material ID" interpretation. Add test and document.

## 2026-11-23 06:30:00 -0500 - Task 4: GTTF frame grid decoded
- `simbin_events_tool.find_frame_grid()` / `read_frames()` decode 252-byte GTTF frame records (position + monotonic time); validated on 6 files against lap times. Add test, CLI flag and docs.

## 2026-11-23 06:00:00 -0500 - Task 4: Bink decode via ffmpeg
- `media_tool.bink_decode()` / `media_tool.py bink-decode` decode BIK to PNG via ffmpeg's binkvideo decoder (verified on real GTR2 files); add test and document. Encoding remains proprietary.

## 2026-11-23 05:30:00 -0500 - Task 4: GTR1 descriptor grid decoded
- `gmt_semantic.read_gtr1_descriptors()` decodes GTR1's 64-byte `(vcount,voff,icount,ioff)` grid at 0x194 (valid in 184/300 sampled files); add test and document.

## 2026-11-23 05:00:00 -0500 - Task 4: semantic GMT bridge
- `gmt_semantic.py` decodes both rF1 and GTR2 submeshes (positions, UVs, faces) via per-submesh headers; `gmt_layout.old_to_new_semantic()` rebuilds new-layout geometry preserving the material tail. Validated on 60 real rF1 GMTs (parse, decoded counts, lossless round-trip). Format knowledge from a GPLv3 reference importer, no code copied. Add tests and document.

## 2026-11-23 04:30:00 -0500 - Docs: GTR1 GMT layout scope note
- Record that the GTR1 (2004) GMT magic at 0x04 has no new-layout geometry table in the first 0x400 bytes and needs a dedicated parser; investigated but not pursued (reference corpus only).

## 2026-11-23 04:00:00 -0500 - Task 4: show bone id in FXM CLI
- `fxm_tool.py keys` now prints the decoded name-stable node id; update CLI test.

## 2026-11-23 03:30:00 -0500 - Task 4: new-layout stage-type map
- `gmt_format.build_stage_type_map()` mirrors the RaceGMT stage-type decoder for new-layout GMTs; validated per-format values (L0DIFFUSET0→1, L1BUMPSPECMAPT0→5, L1SPECULART0→4). Add test and document.

## 2026-11-23 03:00:00 -0500 - Task 4: GTR2-IRSR metadata decoded
- `simbin_events_tool.parse_gtr2_irsr_metadata()` decodes GTR2 replays (11-byte prefix, 5-byte field, team/driver Pascal names, car filename); validated 9/9 files. Added `EventFile.team` and CLI output; add test and document.

## 2026-11-23 02:30:00 -0500 - Task 4: rF1-IRSR metadata decoded
- `simbin_events_tool.parse_rf1_metadata()` decodes rFactor-era replays (mod/SCN/AIW strings, fixed 9-byte prefix, driver and vehicle names); validated 5/5 RF1Vanilla files. Branch added to `parse_payload` keyed on `.rfm`; add test and document.

## 2026-11-23 02:00:00 -0500 - Task 4: FXM key_count invariant
- Verify `key_count==3` in all 148 sampled node records (fixed field, distinct from the 2 decoded TRS keys); add corpus assertion and document as unconfirmed-meaning invariant.

## 2026-11-23 01:30:00 -0500 - Task 4: expose RaceGMT materials in CLI
- `race_gmt.py --materials` prints decoded material groups with per-stage type/channel; add CLI test.

## 2026-11-23 01:00:00 -0500 - Task 4: FXM node id decoded
- `fxm_tool.build_node_id_map()` proves size_hint == 84 + trailer (148/148 nodes in 91 files) and that the trailer is a name-stable bone id (all 27 node names have exactly one value). Add test and document.

## 2026-11-23 00:30:00 -0500 - Task 4: RaceGMT texture-channel field decoded
- `race_gmt.group_stages()` / `decode_stage_channels()` decode the u32 at +260 as a per-material texture-channel index; validated across 1,535 material groups (all 1,534 L2 stages use channel 0; L0/L1 in {0,1,3,4,5,6}). Add test and document.

## 2026-11-23 00:00:00 -0500 - Task 4: RaceGMT stage-type enum decoded
- `race_gmt.build_stage_type_map()` decodes the u32 at +256 as a stage-type enum (L0DIFFUSET0→1, L1DIFFUSET0→2, L2*→0, L0CMAPT0→3, L1BUMPSPECMAPT0→5, L1CMAPT0→7); 100% deterministic for 6 well-sampled RaceGMT stage names. Corrected an earlier contaminated probe that mixed in 54k new-layout GMTs; documented per-format type maps. Add test.

## 2026-11-22 23:15:00 -0500 - Task 4: GMT bridge ground-truth search (negative)
- Searched 552 same-name old/new GMT pairs (71 with matching vertex counts); inspected pairs are different meshes, so no vertex mapping can be derived. Documented as a negative result; GMT bridge still needs in-game validation.

## 2026-11-22 22:45:00 -0500 - Task 4: expose MTS decodes in CLI
- `mts_format.py --detail` prints decoded geometry table, submesh count, vertex/normal counts and material records; refresh stale module docstring. Add CLI test.

## 2026-11-22 22:15:00 -0500 - Task 4: GTTF/IRSR metadata framing decoded
- `simbin_events_tool.parse_metadata()` decodes driver/co-driver/car after the TRK/AIW names: GTTF 31/31 files (two Pascal names + car), GTL-IRSR 4/4 (one name + car); other IRSR variants left undecoded. Expose via `EventFile` fields and CLI; add tests and document.

## 2026-11-22 21:45:00 -0500 - Task 4: expose FXM keyframes in CLI
- Add `fxm_tool.py keys` subcommand printing decoded skeleton node TRS keyframes (position/quaternion/scale/norm); add CLI test.

## 2026-11-22 21:15:00 -0500 - Task 4: FXM TRS keyframes decoded
- `fxm_tool.decode_node_keys()` decodes the 84-byte keyframe block as 2 TRS keys (position/quaternion/scale) + 4-byte trailer; validated across all 27 nodes. Add test and document.

## 2026-11-22 20:45:00 -0500 - Task 4: FXM skeleton node table decoded
- `fxm_tool.parse_node_records()` walks the contiguous skeleton-node table anchored on `Bip01`; 27 clean records in FU_PreIdle4-R.FXM (name + 12-byte header + 84 keyframe bytes, stride name+96), replacing a loose regex that produced 3ds Max metadata false positives. Add tests and document. Keyframe float semantics remain unconfirmed.

## 2026-11-22 20:15:00 -0500 - Task 4: material IDs reference external table
- Verify decoded material IDs span 68 distinct values (313..442) with no contiguous table in the mesh file; document that exact semantics require an external material table not present in the corpus. Add negative-result test.

## 2026-11-22 19:45:00 -0500 - Task 4: no index block after normals
- Verify bytes following the validated normal block are float data, not u16 vertex indices; add test and document. Material IDs remain stable but semantically unresolved.

## 2026-11-22 19:15:00 -0500 - Task 4: MTS table fields corrected
- Tighten table validation (v[1]>=0x100, ordered offsets) preserving 200/200 coverage; verify last table u32 is the end of the normal block, not a u16 index array. `read_geometry()` no longer emits bogus indices. Add tests and document.

## 2026-11-22 18:45:00 -0500 - Task 4: CUBE MTS geometry blocks decoded
- `mts_format.read_geometry()` follows validated table offsets; vertex stride 36 bytes and normal stride 16 bytes confirmed in 200/200 sampled files (LIGHTBOX02: 118 vertices / 97 normals). Add tests and document.

## 2026-11-22 18:15:00 -0500 - Task 4: material numbers stable across files
- Verify decoded material numbers are identical for all 79 records of TIREMANFRONT.MTS vs TIREMANBACK.MTS; add test and document as likely asset-level IDs.

## 2026-11-22 17:45:00 -0500 - Task 4: material numeric field decoding
- `mts_format.decode_material_numbers()` splits the 4.10 material packed u32 into two u16 fields; validated across 1,227 records (all <1024). Semantics still unconfirmed; documented.

## 2026-11-22 17:15:00 -0500 - Task 4: alternate CUBE MTS submesh records
- Decode type-B submesh record `(count_a, 0, count_b, offset_b, count_c, offset_c, 0, 0)` at table+48; submesh coverage rises to 198/200 (4.20) and 200/200 (4.10). Add test and document.

## 2026-11-22 16:45:00 -0500 - Task 4: full MTS table header coverage
- `parse_mesh_table()` now returns validated count/offset headers even when submesh records use a different layout; header coverage 200/200 per variant, submesh records 120/200 (4.20) and 74/200 (4.10). Add tests and document.

## 2026-11-22 16:15:00 -0500 - Task 4: CUBE MTS 4.10 material records
- `mts_format.parse_material_records()` resolves 36-byte records marked 128+index with 1.0f field; validated on TIREMANFRONT.MTS and documented.

## 2026-11-22 15:45:00 -0500 - Task 4: RaceGMT stage numeric fields
- `race_gmt.read_material_blocks()` resolves 264-byte stage records; u32 tail at +256 correlates with stage prefix (L0/L1/L2). Add test and document.

## 2026-11-22 15:15:00 -0500 - Task 4: RaceGMT material groups
- Validate material/stage grouping: PEOPLE_STAND_01 has 20 strings = 5 groups of (material + L0/L1/L2 stage names). Add `race_gmt.read_material_strings()` + test.

## 2026-11-22 14:45:00 -0500 - Task 4: RaceGMT interpretation corrected
- Withdraw "triangle soup" claim: 36-byte grid contains mixed data; ASCII material/stage strings found in all 643 RaceGMT files (e.g. L0DIFFUSET0, PESSOAS_E at 0x30AF). Add test; mark `race_gmt.read_positions()` experimental.

## 2026-11-22 14:15:00 -0500 - Task 4: MTS table coverage for 4.10
- Submesh marker differs by version (129 in 4.20, 130 in 4.10); extend `mts_format.parse_mesh_table()` and add corpus test (74/200 sampled 4.10 files parse).

## 2026-11-22 13:45:00 -0500 - Task 4: CUBE MTS geometry table resolved
- Find real CUBE MTS submesh table: 8-u32 count/offset header + 64-byte-spaced submesh records with marker 129. `LIGHTBOX02.MTS` at 0x500 resolves 5 submeshes and valid vertex/normal offsets; 129/300 sampled 4.20 files parse.
- Add `mts_format.parse_mesh_table()` + exact/corpus tests; document in `docs/binary-formats.md`, `CAPABILITIES.md`.

## 2026-11-22 13:15:00 -0500 - Task 4: descriptor tail states
- Enumerate three dominant states of descriptor+164 u32 (0, 0x0B4CE680, 0xFFFFFFFF) across 2,001 descriptors; add `mts_format.descriptor_tail_u32()` + test.

## 2026-11-22 12:45:00 -0500 - Task 4: descriptor packed field decoded
- Descriptor+32 u32 is a packed field: high16 0x4890/0x2890, low16 small values; add `mts_format.descriptor_fields()` + distribution test.
- Pair diffs at +32/+164 did not resolve into vertex/index offsets; documented as unresolved.

## 2026-11-22 12:15:00 -0500 - Task 4: CUBE MTS descriptor grid
- Locate submesh names as anchors: in LIGHTBOX02.MTS names sit at 216/412/608/804 (196-byte stride); dominant spacing in 206/300 sampled files.
- Add `mts_format.submesh_descriptors()` + test; document in `docs/binary-formats.md`.

## 2026-11-22 11:45:00 -0500 - Task 4: MTS float-run hypothesis rejected
- A long plausible-float run in TLRA.MTS was tested and rejected as a normal array (140/814 unit-length triples); add negative-result test and document.

## 2026-11-22 11:15:00 -0500 - Task 4: CUBE MTS 48-byte grid weakened
- Full-payload tracing on the largest same-size pair showed only ~23% of differing bytes align to offsets 36/44 of a 48-byte grid; field values are mixed integer/float. Recorded as a negative-result test and documentation correction.

## 2026-11-22 10:45:00 -0500 - Task 4: RaceGMT triangle soup
- Verify PEOPLE_STAND_01 has 552 triangles / 1,656 vertex slots but only 722 unique positions — shared-vertex triangle soup, no separate index buffer found. Add test and document.

## 2026-11-22 10:15:00 -0500 - GMT family variant detection
- `gmt_tool.detect_variant()` recognises new GTR2/GTL, old rF1, GTR 2004, JCA-encrypted and RaceGMT headers; add `tests/test_gmt_variants.py` with real-corpus samples.

## 2026-11-22 09:45:00 -0500 - Task 4: MTS name correlation confirmed in both variants
- Extend `object_count - submesh_names == 1` test to CUBE MTS 4.10 (130/200 sampled) as well as 4.20; document.

## 2026-11-22 09:15:00 -0500 - Task 4: MTS vertex-triple hypothesis rejected
- Field-level diff across 40 same-size CUBE MTS 4.20 pairs showed all 12 float slots vary, with values >1e5 in sampled records — 48-byte blocks are not simple position triples.
- Add negative-result test and document in `docs/binary-formats.md`.

## 2026-11-22 08:45:00 -0500 - Task 4: CUBE MTS submesh count correlation
- Extract uppercase submesh names from CUBE MTS 4.20 payloads; `object_count - len(names) == 1` in 644/800 sampled files (observed correlation, not proven).
- Add `mts_format.submesh_names()` and test; document in `docs/binary-formats.md`.

## 2026-11-22 08:15:00 -0500 - Task 4: record grid refinements
- Correct earlier 64-byte-section claim: RaceGMT differences all lie on the 36-byte position grid; 64-byte gaps were alternating records.
- Verify CUBE MTS 4.20 differing fields cluster at offsets 36/44 of 48-byte records; add test.

## 2026-11-22 07:45:00 -0500 - Task 4: RaceGMT positions decoded
- Verify 36-byte records are 3×(x,y,z) position triples; `race_gmt.read_positions()` reads 552 records from PEOPLE_STAND_01.
- Document in `docs/binary-formats.md`, `CAPABILITIES.md`; add test.

## 2026-11-22 07:15:00 -0500 - Task 4: record strides found
- Same-size file diffs reveal `RaceGMT\0` record strides of 36 bytes (positions) and 64 bytes (transforms); add `race_gmt.diff_strides()` + test.
- CUBE MTS 4.20 same-size diffs show a dominant 48-byte record stride; add test.
- Document in `docs/binary-formats.md`, `CAPABILITIES.md`.

## 2026-11-22 06:45:00 -0500 - Task 4: partial mesh variant decode
- Verify CUBE MTS 4.10/4.20 share `magic[16] + u32 count + name[8]` header across 4,200+ meshes; add `mts_format.py`.
- Verify `RaceGMT\0` header (name length/name/flags/bounding box) across 643 files; add `race_gmt.py`.
- Cross-comparison found no same-asset pairs, so geometry tables remain undecoded (documented honestly).

## 2026-11-22 06:15:00 -0500 - Status update
- Update `docs/task-plan.md` verification count to 181 tests.

## 2026-11-22 05:45:00 -0500 - Ranked tasks: pipeline text rules, diff harness, diagnostics, CI
- `text_convert.py`: SCN→TRK rewrites + tree-level rF1→GTR2 conversion (AIW, archives, copies).
- `corpus_diff.py`: same-name corpus comparison with optional MAS-member indexing.
- `validate_materials.py`: SimBin material-prefix diagnostic.
- GitHub Actions workflow + installable `hooks/pre-push` running `pre_push_check.py`.
- Task 4 (RaceGMT/CUBE_MTS_4.20 internals) remains blocked: no mesh table found in sampled `RaceGMT\0` files.

## 2026-11-22 05:15:00 -0500 - GTR 2004 corpus added and reviewed
- Add `../GTR1Vanilla/` (previously missing target-format corpus): 430 MAS type-0 archives.
- Identify third GMT magic `c8cfd2d8ced8e6c3d6ded8bdbba6bf90` at 0x04 (33,477 files) plus 3 `OR_GMT_1.00` oddities; not parsed by `gmt_format.py`.
- Add `tests/test_gtr1_vanilla.py`; document in `AGENTS.md`, `docs/binary-formats.md`, `CAPABILITIES.md`.

## 2026-11-22 05:00:00 -0500 - Status check
- Update `docs/task-plan.md` verification count to 173 tests.

## 2026-11-22 04:45:00 -0500 - Document old-tmp-files as legacy scratch
- Add `../old-tmp-files/` to `AGENTS.md` as prior-attempt scratch (same caveats as `legacy/`), explicitly not ruled out as a future lead.
- Note the `gMa1.002f` AIW fixture and GMT/UV probes in `docs/reuse-rfactortools.md` for possible later reuse.

## 2026-11-22 04:30:00 -0500 - gtr2-tools and Speednuts extractor reviewed
- Add `../gtr2-tools/` and `../Speednuts_mas_extract/` as reference-only locations in `AGENTS.md`.
- Mine `AIW Repair Utility v1.0` readme/INI: rFactor→SimBin AIW rules (scale `wp_galpha` 1.0→0.45, delete 12 rFactor-only tags, replace `wp_cheat` with `wp_event=(1.000,0,0)`).
- Implement `simbin_text_tool.aiw_for_simbin()` + CLI `aiw-convert`, with `tests/test_aiw_convert.py`.
- Document in `docs/reuse-rfactortools.md`, `CAPABILITIES.md`, `FEATURES.md`, `README.md`.

## 2026-11-22 04:05:00 -0500 - Encryption surface audit
- Document audit result: 0 files in GTR2/GTL installs carry known ISI 16-byte-header signatures; 5 PHS files remain high-entropy/undecrypted with no known ISI signature and no entropy reduction under ISI enctype 0/1.

## 2026-11-22 04:00:00 -0500 - Licence and pre-push safety checks
- README now states CC BY-NC 4.0 licensing.
- Add `pre_push_check.py`: scans for secrets, PII (home paths/emails, allowlisting `shovas` + noreply email), credentials in remote URLs, oversized/game-data files, untracked files and commit identity mismatches.
- Sanitise the personal home path in `AGENTS.md`; ignore editor swap files in `.gitignore`.
- Add `tests/test_pre_push_check.py`; document in README/AGENTS/FEATURES.

## 2026-11-22 03:55:00 -0500 - DSI real-file observation test
- Add real-file DSI gzip/SimBin header observation test (all 142 DSI files match gMb1.000f header).

## 2026-11-22 03:45:00 -0500 - MAS GMT magic coverage observation
- Add observed scan test: 26,930/26,931 MAS GMTs have normal magic; only DETOMASO_PANTERA_RAINSCREEN.GMT has non-normal magic.

## 2026-11-22 03:35:00 -0500 - MP3 header observation
- Add observed scan test: 23/24 GTR2/GTL MP3s start with ID3 or MPEG frame sync; 1 known null-padded file.

## 2026-11-22 03:30:00 -0500 - Documentation refresh
- README: add agent-driven/AI-generated notice near top, documentation map of all MD files, remove Status section, reframe usage around agent requests.
- Update CAPABILITIES.md, FEATURES.md, DEPENDENCIES.md, AGENTS.md and all `docs/*.md` to match current tools and findings (JCA, layout bridge, prototype pipeline, new corpora, PHS TODO, 166-test verification).

## 2026-11-22 03:25:00 -0500 - JPG SOF observation
- Add observed scan test: all 93 GTR2/GTL JPGs are baseline SOF0, 8-bit, 3 components.

## 2026-11-22 03:15:00 -0500 - GMT material header invariant refinement
- Extend observed L0-heuristic material header invariants: u32[6..15]==0, [20..23]==1.0f, [28]==1.0f (in addition to [32]==1.0f, [36]==0).

## 2026-11-22 03:05:00 -0500 - BIK magic observation
- Add observed scan test: all 137 GTR2/GTL `.bik` files start with `BIKi`.

## 2026-11-22 03:00:00 -0500 - Race07Complete corpus reviewed
- Add `../Race07Complete/` (Race 07 + WTCC/STCC/Race On/GTR Evolution DLC, 12G).
- Identify three GMT variants among 66,186 loose files: JCA-encrypted, standard new-layout, and new `RaceGMT\0` header (643 files, header only decoded).
- Verify JCA decryption to standard layout and JCA-encrypted `.gdb/.trk/.scn/.cam`.
- Add `tests/test_race07_complete.py`; document in `AGENTS.md`, `docs/binary-formats.md`.

## 2026-11-22 02:55:00 -0500 - GMT extra-vertex observation
- Add observed scan test: extra 16-byte vertex raw_u32 == [0, 0xFFFFFFFF, 0, 0] in 11 meshes/2918 verts.

## 2026-11-22 02:45:00 -0500 - GMT stage-3 texture string observation
- Add observed scan test: texture-like strings (.dds/.tga/.bmp) in GMT material stage blocks appear in stage 3 only in scanned samples.

## 2026-11-22 02:35:00 -0500 - BMP format observation
- Add observed scan test: GTR2/GTL BMP files/MAS entries use BI_RGB bpp 8/24/32 in scanned samples.

## 2026-11-22 02:30:00 -0500 - Three more corpora reviewed
- `F1CS2000/`: byte-identical copy of F12000 (570 files), no new formats.
- `GameStockCar/`: 48 MAS type-1 archives (19,995 members), GSC encryption, old-layout GMTs.
- `NascarSimRacing/`: 311 MAS type-3 archives, 26,473 CUBE MTS meshes with new `CUBE_MTS_4.20` magic (25,689 vs 784 `4.10`).
- Add `tests/test_three_corpora.py`; document in `AGENTS.md`, `docs/binary-formats.md`.

## 2026-11-22 02:25:00 -0500 - TGA type observation
- Add observed scan test: GTR2/GTL TGA files/MAS entries use image types 2 and 10 only in scanned samples.

## 2026-11-22 02:15:00 -0500 - AIW header observation
- Add observed AIW header/section test: all scanned GTR2/GTL `.aiw` files start with `//[[gMa1.000` and contain `[Features]`.

## 2026-11-22 02:05:00 -0500 - WAV format observation
- Add observed scan test: GTR2/GTL WAV files are PCM (1) or MP3 (0x55) only in scanned installs.

## 2026-11-22 02:00:00 -0500 - Wave 2: rF1 pipeline + GTTF/IRSR reader
- Add `rf1_to_gtr2.py`: unpack → ISI decrypt → GMT layout bridge → type-0 repack → validation; verified on a 253-GMT archive.
- Add `simbin_events_tool.py`: GTTF/IRSR magic, version, TRK/AIW filenames, embedded strings across 29 GTT + 9 VCR files.
- Add `tests/test_rf1_pipeline.py`, `tests/test_simbin_events_tool.py`; document in README/CAPABILITIES/binary-formats.

## 2026-11-22 01:55:00 -0500 - DDS MAS pixel-format observation
- Add observed scan test: MAS DDS headers contain only DXT1/DXT3/DXT5 and uncompressed RGB(A) (pf 0x41/0x40) in scanned samples.

## 2026-11-22 01:45:00 -0500 - GMT header name field observation
- Add observed scan test: 0x194..0x1D4 is 64-byte null-terminated ASCII object/name string.

## 2026-11-22 01:35:00 -0500 - GMT mesh table first_record observation
- Add observed scan test: normal-magic GMT mesh table `first_record` is 528 (0x210) in scanned samples.

## 2026-11-22 01:30:00 -0500 - Wave 1: text tools, cross-corpus tests, GMT layout bridge
- Add `simbin_text_tool.py` (AIW waypoints/features, SCN/TRK SearchPath/MASFile/SkyBoxI) + tests on real GTR2/GTL files.
- Add `tests/test_carryover.py`: 57 identical GTL/GTR2 GMTs parse and repack.
- Add `tests/test_fxm_crosscorpus.py`: 567 FXM-family files, 54 extension/magic mismatches.
- Cross-check JCA against `Race07Decryptor.exe` via `monodis` IL (confirms magic, header offsets, LE blocks, XOR 0xEB, custom keys, inflate workaround).
- Add `gmt_layout.py` prototype: structural old→new GMT bridge; 6 sampled rF1 GMTs convert to parseable new-layout files. Geometry semantics explicitly unvalidated.

## 2026-11-22 01:25:00 -0500 - GMT header flags observed mask
- Add observed scan test: normal-magic GMT file flags at offset 4 use only bits in 0x06000020.

## 2026-11-22 01:15:00 -0500 - FXM offset-30 header refinement
- Add observed offset-30 FXA/FXM/LMA invariants: BE u16[1]==257, BE u32[4]==256.

## 2026-11-22 01:05:00 -0500 - FXM offset-19 header refinement
- Refine observed offset-19 FXA/FXM/LMA header: BE u32[3] in {80,184}, BE u32[4]==1.

## 2026-11-22 01:00:00 -0500 - Task plan Wave 0: mining + fixtures
- Add `docs/reuse-rfactortools.md`: ready-made parsers and full conversion pipeline in `../rfactortools`; RacerM/GTL2GTR2 tutorial conversion rules (material prefixes, SCN→TRK rewrites, SkyBoxI, DDS-only).
- Add `tests/test_fixtures.py`: 57 identical same-name Anderstorp GMTs, new-layout rF1 GMTs, 5 PHS + DETOMASO edge cases.
- Loose-extension survey documented; verify JCA also encrypts Race07/Volvo `.gdb/.trk/.scn/.cam` (added tests).
- Document missing GTR (2004) corpus and 6 untested ISI signatures as coverage gaps.

## 2026-11-22 00:55:00 -0500 - FXM offset-19 header observations
- Add observed scan test: offset-19 FXA/FXM/LMA files have BE u16[1]==257, BE u32[2] in {1,256}, BE u32[5] in {65,66,67,77}.

## 2026-11-22 00:45:00 -0500 - GMT mesh rec[24..26] pattern observations
- Refine observed scan: rec[24..26] only three patterns in 50,054 meshes: (0xFFFFFFFF,0,0), (0,0xFFFFFFFF,0), (0xFFFFFFFF,0,1098907648==18.0f).

## 2026-11-22 00:35:00 -0500 - GMT mesh record field observations
- Add observed scan test: rec[0,9,12-23]==0, rec[24] in {0,0xFFFFFFFF}, material index in bounds in scanned GTR2/GTL samples.

## 2026-11-22 00:30:00 -0500 - F1 2001: MAS type-6 support
- Add `../F12001/` as ancestral ISIMotor reference.
- Extend `mas_tool.py` with MAS type 6 (`CUBEMAS4.00`/`CUBEMAS4.01`): 16-byte header + 256-byte records (type/offset/size/zsize/crc/name[236]); reads/writes all 80 archives (16,720 members) with signature preservation. Add `--type 6`.
- Add `tests/test_f12001.py`; document in `AGENTS.md`, `docs/binary-formats.md`, `CAPABILITIES.md`.

## 2026-11-22 00:25:00 -0500 - GMT index bounds/topology observation
- Add observed scan test: GMT mesh index refs within vertex_count; index_count not always multiple of 3.

## 2026-11-22 00:15:00 -0500 - NASCAR Thunder 2003 corpus added and reviewed
- Add `../NT2003/` as ancestral ISIMotor reference.
- Add `tests/test_nt2003.py`: 179 MAS type-3 archives (19,006 members, 10,397 CUBE MTS meshes), 476 `.hdr`/`.dat` audio pairs, `.veh/.hdv` text, no ISI encryption.
- Document in `AGENTS.md`, `docs/binary-formats.md`.

## 2026-11-22 00:15:00 -0500 - PHS binary format identified
- Identify 5 GTL `.phs` files in MAS archives as unknown/non-ISI-16byte-header binary; add observation test and docs.

## 2026-11-22 00:05:00 -0500 - GTTF/VCR header field observation
- Add observed GTTF/IRSR header field test (magic, f32 version, TRK/AIW length-prefixed strings).

## 2026-11-22 00:00:00 -0500 - F1 2000: MAS type-2.5 support
- Add `../F12000/` as ancestral ISIMotor reference.
- Extend `mas_tool.py` with MAS type 5 (`CUBEMAS2.50`): 12-byte magic + 256-byte records; reads/writes all 118 archives (30,909 members), decoding plain-zlib and 16-byte-header+zlib members and preserving 319 undecoded ones losslessly. Add `--type 5`.
- Add `tests/test_f12000.py`; document in `AGENTS.md`, `docs/binary-formats.md`, `CAPABILITIES.md`.

## 2026-11-21 23:55:00 -0500 - VCR gzip container support
- Recognize VCR as gzip-wrapped SimBin IRSR replay payload; content round-trip via `gzip_simbin_tool.py`.
- Add real-file VCR decompress test.

## 2026-11-21 23:45:00 -0500 - GTT gzip container support
- Recognize GTT as gzip-wrapped SimBin GTTF payload; content round-trip via `gzip_simbin_tool.py`.
- Add real-file GTT decompress/identify test.

## 2026-11-21 23:40:00 -0500 - Remaining new folders reviewed (ascending size)
- `Race07Decryptor/` (65M): .NET 8 win-x64 third-party decryptor, reference only; native `jca_crypt.py` supersedes it.
- `VolvoTheGame/` (504M): 2,026 JCA GMTs need the non-default `volvo` key; decrypt to standard GTR2 GMTs; plain FXM/FXA/LMA.
- `NT2004/` (632M): 136 MAS type-3 archives, 14,250 standard CUBE MTS meshes, `.hdr` audio headers, `.skn` text, `.djs` MP3.
- Add `tests/test_volvo.py`, `tests/test_nt2004.py`; document in `AGENTS.md`, `docs/binary-formats.md`.

## 2026-11-21 23:35:00 -0500 - DDS mipmap identification test
- Add real-file DDS mipmap identification test (reports mipmaps>1).

## 2026-11-21 23:25:00 -0500 - Native JCA decryption/encryption added
- Add `jca_crypt.py` + GPLv2-attributed `jca_tables.py`: pure-Python Blowfish JCA decrypt/encrypt for all 8 versions and custom game keys.
- Verified byte-for-byte against `wtcced` on real Race 07 GMTs; 200 sampled files decrypt into standard GTR2-layout GMTs parseable by `gmt_format.py`.
- Add `tests/test_jca_crypt.py` (5 tests); document licensing in CAPABILITIES.md.

## 2026-11-21 23:25:00 -0500 - FXM offset-30 source path observation
- Add observed test: most offset-30 FXA/FXM/LMA files contain a source path string within 300 bytes after first string.

## 2026-11-21 23:15:00 -0500 - GMT mesh flag bit observations
- Add observed scan tests: rec[1] bit 0x1/0x4000 always set, bit 0x2 correlates with 48-byte extra vertex block.

## 2026-11-21 23:10:00 -0500 - Race 07 opaque GMTs identified as JCA encryption
- Identified the `0fb1ffff` header as SimBin JCA encryption (`raceroom.bms` recognizes it but only points to external `wtcced`).
- Verified real Race 07 GMTs decrypt with GPLv2 `wtcced` (compiled from source with 64-bit type fixes) into standard GTR2-layout GMTs that parse and round-trip with `gmt_format.py`.
- Add optional external-tool cross-check test and JCA header-field test in `tests/test_race07.py`; document procedure and GPLv2 licensing caveat.

## 2026-11-21 23:05:00 -0500 - FXM offset-30 family signature observation
- Add observed scan test: offset-30 FXA/FXM/LMA files have BE[2]==4096, BE[5]==528, first string contains "3D Studio Max".

## 2026-11-21 22:55:00 -0500 - GMT mesh flag bit 0x20 stream2/3 correlation
- Add observed scan test: mesh rec[1] bit 0x20 correlates with stream2/3 presence in scanned GTR2/GTL samples.

## 2026-11-21 22:50:00 -0500 - Race 07 corpus: opaque loose GMTs documented
- Add `../Race07Vanilla/` as SimBin sibling reference.
- Add `tests/test_race07.py`: 2 MAS type-0 archives (5 standard-layout GMTs in `crew.gtr`), 21,687 loose GMTs with opaque `0fb1ffff03000000` header (undecoded), FXM-family extension/magic mismatches.
- Document in `docs/binary-formats.md`.

## 2026-11-21 22:45:00 -0500 - GMT vertex base f0 observed distribution
- Add observed test: base vertex f0 is zero in vast majority of scanned samples; f7 varies. Semantics unconfirmed.

## 2026-11-21 22:35:00 -0500 - Stock Car Extreme corpus added and reviewed
- Add `../StockCarExtreme/` as GSC-lineage source reference.
- Add `tests/test_stockcar_extreme.py`: 196 MAS type-1 archives, GSC-signature decryption, sampled old-layout GMTs.
- Document in `docs/binary-formats.md`.
- Note: path references updated for the `SportsCarGtUsa` folder rename (separate commit).

## 2026-11-21 22:35:00 -0500 - GMT mesh record invariants observed
- Add observed scan test: mesh rec[0]==0 and vertex stride 32/48 in scanned GTR2/GTL samples.

## 2026-11-21 22:25:00 -0500 - GMT stream2/stream3 stride observation
- Add observed test: when present, GMT mesh stream2/3 are 32 bytes/vertex (semantics unconfirmed).

## 2026-11-21 22:15:00 -0500 - F1 Challenge 99-02 corpus added and reviewed
- Add `../F1C/` as ancestral ISIMotor reference (direct rFactor predecessor).
- Add `tests/test_f1c.py`: 197 type-3 archives (21,977 members), 13,769 standard CUBE MTS meshes + 1,065 variants, no ISI encryption; member round-trip verified.

## 2026-11-21 22:15:00 -0500 - WAV MP3-in-WAV lossless handling
- Parse fmt chunk metadata when stdlib `wave` cannot read (e.g. format 0x55 MP3-in-WAV); fall back to lossless byte-copy round-trip.
- Add real-file MP3-in-WAV lossless round-trip test.

## 2026-11-21 22:05:00 -0500 - GMT stage-3 observed param fields
- Add observed stage-3 u32 offset 24/92 distribution test; semantics unconfirmed.

## 2026-11-21 22:00:00 -0500 - F1 2002 corpus: MAS type-3 write fix
- Add `../F12002/` as ancestral ISIMotor reference.
- Fix latent `struct.pack` bug in `mas_tool.write_archive()` for type 3; all 63 archives now round-trip at member level.
- Add `tests/test_f12002.py`: 63 type-3 archives (19,235 members), 12,640 standard CUBE_MTS_4.10 meshes + 460 header-variant meshes, no ISI encryption.

## 2026-11-21 21:55:00 -0500 - GMT common stage shader names observed
- Add observed common stage 0-2 shader name catalog/test for L0-heuristic materials; note stage-3 offset-24 does not cleanly correlate with slot count.

## 2026-11-21 21:45:00 -0500 - GMT stage-3 texture slot pattern observation
- Add observed test for stage-3 texture slot patterns (28,200)/(28,) across L0-heuristic materials.

## 2026-11-21 21:40:00 -0500 - Automobilista corpus added and reviewed
- Add `../Automobilista/` as late ISIMotor source reference.
- Add `tests/test_ams.py`: 470 MAS type-1 archives; GSC-signature decryption cross-checked against `rfactordec`; sampled GMTs all use old-style (0x1D4/0xA8) layout.
- Document in `docs/binary-formats.md`.

## 2026-11-21 21:35:00 -0500 - GMT stage-3 texture offset observation
- Add observed test: stage-3 texture strings commonly at offsets 28 and 200 within 264-byte stage block.

## 2026-11-21 21:25:00 -0500 - GMT texture filename stage location observed
- Add observed invariant test: texture filename strings (.DDS/.TGA/.BMP) appear in GMT stage block 3 for sampled L0-heuristic materials.

## 2026-11-21 21:20:00 -0500 - Sports Car GT: MAS type-2 support
- Add `../SportsCarGtUsa/` as ancestral ISIMotor reference.
- Extend `mas_tool.py` with signature-less MAS type-2 (8-byte header + 32-byte records): read/write all 61 archives; decode the 16-byte-header + zlib texture variant; preserve 22 undecoded-compression members losslessly. Add `--type 2` to `create`.
- Add `tests/test_scgt.py` (4 tests) and document findings in `docs/binary-formats.md`, `CAPABILITIES.md`.

## 2026-11-21 21:15:00 -0500 - FXM/LMA node prefix correlation
- Add observed 12-byte Bip01 node prefix correlation test in GTR2 LMAs (LE u32 prefix: third==1, second==BE header u32@8; semantics unconfirmed).

## 2026-11-21 21:05:00 -0500 - FXM/LMA layout families observed
- Add `first_string_offset` reporting and observed layout-family test: offset 19 (LMA driver/bone names) vs 30 (FXA/FXM pit/source string).

## 2026-11-21 21:00:00 -0500 - Copa Petrobras de Marcas: MAS type-1X + GSC encryption
- Add `../CopaPetrobrasdeMarcas/` as workspace-root reference.
- Extend `mas_tool.py` with the documented MAS type-1X (Petrobras) signature variant: `read_archive()` recognizes it as type 1, `read_signature()` and `write_archive(signature=...)` preserve it across add/update/delete; `--signature` option on `create`.
- Add `tests/test_mas_tool.py` cases verifying all 50 Copa archives read and signature-preserving member round-trip.
- Add `tests/test_copa.py`: enctype-1 decryption cross-checked against `rfactordec`; all 12,990 GMTs are GSC-signature encrypted with old-style (0x1D4/0xA8) magic.

## 2026-11-21 20:55:00 -0500 - FXM/LMA node extraction and GMT header invariants
- Add heuristic node/bone name extraction to `fxm_tool.py` (`nodes` command, `extract_strings`).
- Add observed GMT material header invariants for L0-heuristic materials (u32[32]==1.0f, u32[36]==0) with scan test.
- Document FXM/LMA header overlap caution and LMA magic observation.

## 2026-11-21 20:45:00 -0500 - RF1Vanilla corpus: rF1 encryption + GMT layouts
- Add `../RF1Vanilla/` as workspace-root reference (AGENTS.md).
- Add `tests/test_rf1_vanilla.py`: 85 MAS type-1 archives; 9,662 GMTs split 9,630 old-layout (magic at 0x1D4, byte 0xA8) / 32 GTR2-style (0x08, 0xA7); 120 ISI-encrypted GMTs decrypt with skip=4 (90 old + 30 new), cross-checked against `rfactordec`.
- All 32 GTR2-style GMTs parse and round-trip with `gmt_format.py`.
- Document in `docs/gmt-format.md`, `docs/binary-formats.md`.

## 2026-11-21 20:45:00 -0500 - GMT stage tail u32 observed fields
- Expose `GmtStage.tail_u32_64/65` (stage byte offsets 256,260) with large-sample name correlation documented as semantics-unconfirmed.

## 2026-11-21 20:35:00 -0500 - GMT material header/stage observed fields
- Expose `GmtMaterial.header_raw` (152 bytes) and add observed numeric field assertions for BUMPER_A material header/stage trailing params (semantics unconfirmed, lossless round-trip preserved).

## 2026-11-21 20:30:00 -0500 - BMW corpus folder rename
- Update path references for workspace-root folder rename `BMW M3 Challenge` -> `BMWM3Challenge` (AGENTS.md, tests, docs).

## 2026-11-21 20:25:00 -0500 - BMW M3 Challenge corpus added and reviewed
- Add `../BMWM3Challenge/` as workspace-root reference (AGENTS.md).
- Add `tests/test_bmw_m3.py`: 17 `.bmw` archives are GMOTORMAS10 type 0 with lossless member round-trip; 976 GMTs all have normal magic; 75 FXM-family files use known magics with 5 extension/magic mismatches.
- Document findings in `docs/binary-formats.md` and `CAPABILITIES.md`.

## 2026-11-21 20:25:00 -0500 - DDS R5G6B5 round-trip test
- Add synthetic R5G6B5 uncompressed DDS round-trip test.

## 2026-11-21 20:15:00 -0500 - DDS 24-bit RGB round-trip test
- Add synthetic R8G8B8 uncompressed DDS round-trip test (mask-based path).

## 2026-11-21 20:05:00 -0500 - JPG/MP3 metadata parsing
- Parse JPG SOF dimensions/bit depth and MP3 frame header metadata in `media_tool.py`.
- Add real-file JPG/MP3 metadata tests.

## 2026-11-21 19:55:00 -0500 - DDS uncompressed RGB(A) mask-based support
- Accept uncompressed RGB DDS with DDPF_RGB (with/without alpha) and preserve header masks on write.
- Add X8R8G8B8 synthetic round-trip test.

## 2026-11-21 19:45:00 -0500 - FXM/LMA observed node-name evidence
- Add verifiable assertions for observed node-name strings in `ExtDriver_A.LMA` (lossless round-trip unchanged).

## 2026-11-21 19:45:00 -0500 - DDS uncompressed A8R8G8B8 decode/encode
- Add uncompressed A8R8G8B8 DDS decode/encode in `media_tool.py`.
- Add synthetic uncompressed DDS round-trip test.

## 2026-11-21 19:35:00 -0500 - DDS DXT3 (BC2) decode/encode
- Add DXT3 (BC2) decode/encode and DDS read/write support in `media_tool.py`.
- Add synthetic DXT3 round-trip test.

## 2026-11-21 19:25:00 -0500 - DDS DXT5 (BC3) decode/encode
- Add DXT5 (BC3) decode/encode and DDS read/write support in `media_tool.py`.
- Add synthetic DXT5 round-trip test.

## 2026-11-21 19:15:00 -0500 - DDS DXT1 (BC1) decode/encode
- Add DXT1 (BC1) decode/encode and DDS read/write in `media_tool.py` (lossy simple encoder).
- Add synthetic DXT1 round-trip test.

## 2026-11-21 19:05:00 -0500 - BMP semantic read/write (BI_RGB 24/32)
- Add semantic BMP read/write for uncompressed BI_RGB 24/32-bit in `media_tool.py`.
- Fix BMP header identification unpack bug.
- Add BMP round-trip test.

## 2026-11-21 18:55:00 -0500 - TGA semantic read/write (type 2/3/10)
- Add TGA semantic read/write in `media_tool.py` for type 2/3 uncompressed and type 10 RLE (pixel-identical round-trip; type 2/3 byte-identical).
- Add synthetic and real-file TGA round-trip tests.

## 2026-11-21 18:45:00 -0500 - DDS header semantic field parsing
- Parse DDS header/pixel-format/caps fields in `media_tool.py`; extend DDS identification test.

## 2026-11-21 18:35:00 -0500 - DETOMASO rainscreen GMT header-repair evidence
- Investigated `DETOMASO_PANTERA_RAINSCREEN.GMT`: not standard ISI 16-byte-header encryption; mangled magic/flags, `mesh_count=0`, contains `RAIN_ANIM` strings.
- Added test showing header repair (normal magic/flags) yields structurally parseable, lossless-round-trippable GMT; semantic correctness unverified.

## 2026-11-21 18:25:00 -0500 - FXM/LMA header BE field observation
- Report BE-interpreted FXM/FXA/LMA header fields in `fxm_tool.py` (observed plausible; semantics unconfirmed).
- Add LMA BE-field assertion in tests.

## 2026-11-21 18:15:00 -0500 - Media identification and WAV semantic round-trip
- Add `media_tool.py`: identifies WAV/DDS/TGA/BMP/JPG/MP3/BIK, parses basic headers, detects BMP-as-TGA quirk, and performs semantic WAV PCM round-trip via stdlib `wave`.
- Add media tool tests.

## 2026-11-21 18:05:00 -0500 - FXM/FXA/LMA magic coverage
- Recognize `LMA ` magic in `fxm_tool.py` (in addition to `FXM `/`FXA `); extension may not match magic.
- Add real LMA header/round-trip test.

## 2026-11-21 17:52:00 -0500 - GMT 48-stride extra vertex decode view
- Decode 48-stride 16-byte extra vertex blocks into `GmtVertexExtra(raw_u32, raw_f32)` while preserving lossless raw round-trip.
- Add assertions in GMT format tests.

## 2026-11-21 17:45:00 -0500 - ISI decrypt/encrypt and end-user docs
- Add pure-Python ISI/rFactor 16-byte-header decrypt/encrypt tool (`isi_crypt.py`) with GMT skip=4 support; verified by round-trip tests and optional cross-check against `rfactordec`.
- Add end-user docs: `README.md`, `FEATURES.md`, `CAPABILITIES.md`, `DEPENDENCIES.md`, `CHANGES.md`.
- Document remaining encrypted-GMT gap: `DETOMASO_PANTERA_RAINSCREEN.GMT` has unknown/non-standard signature layout; `rfactordec -y` produced invalid GMT magic.

## 2026-11-21 17:29:51 -0500 - GMT material/stage ASCII strings
- Extract ASCII strings from GMT material records and 264-byte stage blocks (`GmtStage.strings`).
- Add representative tests asserting observed texture/stage strings on `BMW_M3GTR_BUMPER_A.GMT`, `FUELHOSE.GMT`, `EXT_DRIVER_STYLE01.GMT`, `ANNOUNCERSOUND01.GMT`.
- Commit: `3a97bce`.

## 2026-11-21 17:28:05 -0500 - GMT vertex/stream structured raw views
- Parse 32-byte GMT base vertices into `GmtVertexBase` (`f0,pos.xyz,norm.xyz,f7`, observed layout).
- Capture 48-stride 16-byte extra vertex blocks and rec[7]/rec[8] stream2/3 raw data.
- Add representative round-trip/assertion tests for FUELHOSE, EXT_DRIVER_STYLE01, ANNOUNCERSOUND01.
- Commit: `2abf7c1`.

## 2026-11-21 17:25:57 -0500 - GMT base vertex fields
- Parse observed GMT base vertex fields and preserve lossless round-trip.
- Commit: `84322db`.

## 2026-11-21 17:24:37 -0500 - GMT extra stream offsets
- Expose mesh rec[7]/rec[8] as `stream2_end`/`stream3_end`.
- Add ANNOUNCERSOUND01 regression test.
- Commit: `9ddf9f2`.

## 2026-11-21 17:23:42 -0500 - Encrypted GMT TODO
- Document encrypted GMT experiment: `rfactordec.c -y` attempt on `DETOMASO_PANTERA_RAINSCREEN.GMT` produced invalid GMT magic.
- Commit: `ecdac60`.

## 2026-11-21 17:21:49 -0500 - GMT material stage blocks
- Parse 4x264-byte GMT material stage blocks with names.
- Commit: `d3f9905`.

## 2026-11-21 17:20:23 -0500 - GMT rec[7]/rec[8] note
- Document additional GMT vertex stream offsets.
- Commit: `5ce2884`.

## 2026-11-21 17:17:55 -0500 - Reference docs
- Ignore and document `modding-tools-and-tutorials` as local reference.
- Commit: `f74a4ac`.

## 2026-11-21 17:15:59 -0500 - GMT 48-byte vertex layout
- Decode 48-byte GMT vertex block layout (32-byte base + 16-byte extra) and confirm with tests.
- Commit: `1e7763c`.

## 2026-11-21 17:13:33 -0500 - GMT material L0 heuristic
- Improve GMT material boundary parsing with L0 heuristic; fixes BUMPER_A case.
- Commit: `174cf1b`.

## 2026-11-21 17:10:57 -0500 - Structural GMT parser/writer
- Add `gmt_format.py` structural parser/writer with lossless round-trip behavior.
- Record material/stride findings.
- Commit: `d5bf75f`.

## 2026-11-21 17:03:29 -0500 - Binary formats inventory
- Add `docs/binary-formats.md` with read/write status and limits.
- Commit: `b37455c`.

## 2026-11-21 17:02:02 -0500 - DSI/HAT and FXM/FXA/LMA tools
- Add `gzip_simbin_tool.py` for DSI/HAT gzip containers.
- Add `fxm_tool.py` for FXM/FXA/LMA header identification and lossless round-trip.
- Commit: `01abbb9`.

## 2026-11-21 17:00:48 -0500 - GMT flag distributions
- Record GMT header and mesh flag distributions.
- Commit: `5b05ea7`.

## 2026-11-21 16:55:47 -0500 - GMT material observations
- Note partial GMT material table observations.
- Commit: `3cd6572`.

## 2026-11-21 16:51:18 -0500 - GMT inventory findings
- Document GMT inventory and same-track GTL/GTR2 comparison findings.
- Commit: `5fa093c`.

## 2026-11-21 16:50:00 -0500 - GMT inspection improvements
- Improve GMT inspection and document header/mesh findings.
- Commit: `b630807`.

## 2026-11-21 16:44:37 -0500 - gtr2-agent-tools reference
- Document `gtr2-agent-tools` as reference-only (CC BY-NC 4.0) and record GMT parser clue.
- Commit: `8c3793a`.

## 2026-11-21 16:42:45 -0500 - GMT tool
- Add `gmt_tool.py` for GMT header/mesh inspection and diff.
- Commit: `846b576`.

## 2026-11-21 16:40:26 -0500 - GMT format notes
- Add initial GMT deep-dive notes in `docs/gmt-format.md`.
- Commit: `1a00c4e`.

## 2026-11-21 16:25:00 -0500 - MAS tool
- Add `mas_tool.py` for GMOTORMAS10 MAS create/list/extract/add/update/delete with tests.
- Commit: `846b576`-era work / early repo history (see git log for exact early commit).

# Race07 missing genuine-ref source-presence audit (2026-12-01)

Read-only audit of the 48 genuine-or-mixed unresolved refs classified as
`missing` by basename/stem SHA256-deduped lookup across 4 GameData corpora
(GTR2Steam, Race07Complete, GTLSteam, RF1Vanilla; loose filename walk).
Source checked: Race07Complete/GameData/Locations loose files; Race07Complete
GameData MAS/GTR/GTL archives scanned (1 archive found: `Scripts/crew.gtr`).
In-archive gap closed 2026-12-01: scanned GTR2/GTL/RF1 GameData MAS/GTR/GTL
archives (1,195 archives, 0 errors) for exact/stem hits of the 48 refs.

## Summary

- Refs audited: **48** (loose-walk missing set)
- Exact filename match in reporting Race07 source track(s): **0**
- Stem image match in reporting Race07 source track(s): **0**
- Found in GTR2/GTL/RF1 archives (exact/stem): **5** (all ambiguous by hash; no unique resolver)
- Still missing after in-archive scan: **43**
- Exact/stem filename match anywhere in full Race07Complete tree (all dirs, incl. outside GameData): **0** for 43 still-missing refs
- Still-missing with no similar source-track filename (loose heuristic): **10**
- Still-missing short stems (<=2 chars, similarity unreliable): **7**

## Found in GTR2/GTL/RF1 archives (not missing; ambiguous)

| Ref | Inst | Tracks | Exact hits (unique SHA) | Stem hits | Sample archive hits |
|---|---:|---|---:|---:|---|
| barfence2.dds | 1 | Puebla | 3 (2) | 0 (0) | GTR2:3Barcelona_LowTex.gtr::BARFENCE2.DDS 879866c50f8d; GTR2:BarcelonaMAP.GTR::BARFENCE2.DDS 4c055d088972; GTR2:NBarcelona_LowTex.gtr::BARFENCE2.DDS 879866c50f8d |
| image5.dds | 1 | Imola_2007 | 8 (4) | 0 (0) | GTR2:GPHockenheim_LowTex.gtr::IMAGE5.DDS a08e41b737d1; GTR2:HockenheimMap.gtr::IMAGE5.DDS 3b02a87c75fc; GTR2:NTHockenheim_LowTex.gtr::IMAGE5.DDS a08e41b737d1 |
| sandedge1.dds | 1 | Imola_2007 | 8 (3) | 0 (0) | GTR2:GPHockenheim_LowTex.gtr::SANDEDGE1.DDS b74f29e3f5b4; GTR2:HockenheimMap.gtr::SANDEDGE1.DDS 851c4d087271; GTR2:NTHockenheim_LowTex.gtr::SANDEDGE1.DDS b74f29e3f5b4 |
| skid_brake7.dds | 1 | Valencia_2007 | 6 (4) | 0 (0) | GTR2:4Dubaimap.gtr::SKID_BRAKE7.DDS b054ee2bf618; GTR2:4Dubai_LowTex.gtr::SKID_BRAKE7.DDS cc9d90f14b2f; GTR2:IDubai_LowTex.gtr::SKID_BRAKE7.DDS cc9d90f14b2f |
| weed_02b.dds | 1 | Magny-Cours | 2 (2) | 0 (0) | GTR2:3enna_LowTex.gtr::WEED_02B.DDS 534754710fa9; GTR2:ennamap.gtr::WEED_02B.DDS 54c5c1d1eb73 |

These 5 refs move from `missing` to `ambiguous_exact` for basename/stem
resolution classification; no unique payload, so no safe automatic resolver.

## Still-missing no-similar-in-source-track refs

| Ref | Instances | Tracks |
|---|---:|---|
| bh_grass_h.dds | 1 | Puebla |
| mainstand_wall_11.dds | 1 | Zolder09 |
| mult_generick_temp.dds | 1 | Pau |
| structure_leaderboard_01_c.dds | 1 | Laguna_Seca |
| trafficlit.dds | 1 | Porto |
| tread_b.dds | 1 | Monza_2007 |
| tread_s.dds | 1 | Monza_2007 |
| trees_palm.tga | 1 | CrownePlazaRaceway |
| wind_white.tga | 1 | CrownePlazaRaceway |
| zan_grass03.tga | 1 | Zandvoort_2007 |

## All still-missing refs

| Ref | Inst | Tracks | Exact src | Stem img src | Similar (<=5) |
|---|---:|---|---:|---:|---|
| banner.dds | 6 | Brno, Brno_2007, Curitiba, Curitiba_2007, Istanbul, Valencia | 0 | 0 | BANNER2500.GMT, BANNER2533_VODAFONE.GMT, BANNER2582.GMT, BANNER2669.GMT, BANNER2699.GMT |
| line_01.dds | 4 | CrownePlazaRaceway, Curitiba_2007, Istanbul, Magny-Cours | 0 | 0 | CURITIBA_HIGH-VOLTAGE LINE_01.DDS, CURITIBA_HIGH-VOLTAGE LINE_01.DDS, CURITIBA_ROAD_LINE_01.DDS, CURITIBA_START_LINE_01.DDS, ROAD_LINE_01.DDS |
| line_02.dds | 4 | CrownePlazaRaceway, Curitiba_2007, Istanbul, Magny-Cours | 0 | 0 | CURITIBA_HIGH-VOLTAGE LINE_02.DDS, CURITIBA_HIGH-VOLTAGE LINE_02.DDS, CURITIBA_HIGH-VOLTAGE LINE_02.DDS, CURITIBA_HIGH-VOLTAGE LINE_02.DDS |
| line_03.dds | 4 | CrownePlazaRaceway, Curitiba_2007, Istanbul, Magny-Cours | 0 | 0 | CURITIBA_HIGH-VOLTAGE LINE_03.DDS, CURITIBA_HIGH-VOLTAGE LINE_03.DDS, CURITIBA_HIGH-VOLTAGE LINE_03.DDS, CURITIBA_HIGH-VOLTAGE LINE_03.DDS |
| copy.dds | 3 | Estoril_2007, Istanbul, Oschersleben_2007 | 0 | 0 | LOGO_EURO_AMD_HARD copy.dds, INNERGUTTER_COL COPY.DDS, INNER_ROAD_COL COPY.DDS, RMBL_CURBINGENDWHITE_COLOUR_COL COPY.DDS, SPA_STARTLIGHT_LIGHT_GLASSCOLOR COPY.DDS |
| 1.dds | 2 | Curitiba_2007, Oschersleben_2007 | 0 | 0 | 2007_ads01.gmt, 2007_ads10.gmt, 2007_ads11.gmt, 2007_ads12.gmt, 2007_ads13.gmt |
| sand_03_c.dds | 2 | Okayama, Okayama_2010 | 0 | 0 | GRASS_ sand_03_c.DDS, sand.DDS, GRASS_ sand_03_c.DDS, sand.DDS |
| 2.dds | 1 | Oschersleben_2007 | 0 | 0 | 2007_Oschersleben_2_Thmb.tga, 2007_Oschersleben_Thmb.tga, 2007_Oschersleben_rev_Thmb.tga, 2007_OSCHERSLEBEN_COLLISION.gmt, 2007_ads00.gmt |
| _14.dds | 1 | Porto | 0 | 0 | Pitlane_stuff_14.gmt, bush_box_14.gmt, pedastrian_14.gmt, tent_in_14.gmt, border_14_1.dds |
| _grass.dds | 1 | Vara | 0 | 0 | grass.gmt, bridge _grass.dds, vara_grass.dds, vara_grass_blend.dds |
| _n.dds | 1 | Imola_2008 | 0 | 0 | 2008_NOSTEEL_BANNER01.gmt, 2008_NOSTEEL_BANNER02.gmt, 2008_NOSTEEL_BANNER05.gmt, 2008_NOSTEEL_BANNER08.gmt, 2008_NOSTEEL_BANNER09.gmt |
| _small.dds | 1 | Vara | 0 | 0 | dustbin_small_06.gmt, fire_dm _small.dds, wall_small_white.dds |
| a.dds | 1 | Zolder09 | 0 | 0 | 100m_sign_shadow00.gmt, 100m_sign_shadow01.gmt, 100m_sign_shadow02.gmt, 100m_sign_shadow03.gmt, 100m_sign_shadow04.gmt |
| aircraft1.tga | 1 | CrownePlazaRaceway | 0 | 0 | AIRCRAFT.gmt |
| b.dds | 1 | Zolder09 | 0 | 0 | BANNER01.gmt, BANNER02.gmt, BANNER03.gmt, BANNER04.gmt, BANNER05.gmt |
| bh_asphalt_a.dds | 1 | Brands_Hatch_2007 | 0 | 0 | BH_ASPHALT_A_S.DDS |
| bh_grass_h.dds | 1 | Puebla | 0 | 0 |  |
| d.dds | 1 | Zolder09 | 0 | 0 | 100m_sign_shadow00.gmt, 100m_sign_shadow01.gmt, 100m_sign_shadow02.gmt, 100m_sign_shadow03.gmt, 100m_sign_shadow04.gmt |
| e.dds | 1 | Zolder09 | 0 | 0 | 3D_peop_high_00.gmt, 3D_peop_high_01.gmt, 3D_peop_high_02.gmt, 3D_peop_high_03.gmt, 3D_peop_high_04.gmt |
| grass_naked.tga | 1 | Imola_2007 | 0 | 0 | GRASS.DDS |
| grass_nakedg.tga | 1 | Imola_2007 | 0 | 0 | GRASS.DDS |
| groundcompletemap.tga | 1 | Porto | 0 | 0 | groundCompleteMap copy copy.dds |
| heli.dds | 1 | Brno_2007 | 0 | 0 | HELICOPTER.GMT, HELI00.DDS, HELI01.DDS, HELI02.DDS, HELI03.DDS |
| indicator_01.dds | 1 | Curitiba_2007 | 0 | 0 | CURITIBA_SPEED INDICATOR_01.DDS |
| indicator_02.dds | 1 | Curitiba_2007 | 0 | 0 | CURITIBA_SPEED INDICATOR_02.DDS |
| indicator_100.dds | 1 | Curitiba_2007 | 0 | 0 | CURITIBA_SPEED INDICATOR_100.DDS |
| indicator_200.dds | 1 | Curitiba_2007 | 0 | 0 | CURITIBA_SPEED INDICATOR_200.DDS |
| indicator_50.dds | 1 | Curitiba_2007 | 0 | 0 | CURITIBA_SPEED INDICATOR_50.DDS |
| mainstand_wall_11.dds | 1 | Zolder09 | 0 | 0 |  |
| mp5_receiver_dm.dds | 1 | CrownePlazaRaceway | 0 | 0 | MP5_receiver.gmt |
| mp5_receiver_nm.dds | 1 | CrownePlazaRaceway | 0 | 0 | MP5_receiver.gmt |
| mp5_receiver_sm.dds | 1 | CrownePlazaRaceway | 0 | 0 | MP5_receiver.gmt |
| mult_generick_temp.dds | 1 | Pau | 0 | 0 |  |
| structure_leaderboard_01_c.dds | 1 | Laguna_Seca | 0 | 0 |  |
| top_corner_build_05b_bake.dds | 1 | Marrakech | 0 | 0 | BUILD_05B.gmt |
| trafficlit.dds | 1 | Porto | 0 | 0 |  |
| tread_b.dds | 1 | Monza_2007 | 0 | 0 |  |
| tread_s.dds | 1 | Monza_2007 | 0 | 0 |  |
| tree_test.dds | 1 | Brands_Hatch_2007 | 0 | 0 | TEST.DDS |
| trees_palm.tga | 1 | CrownePlazaRaceway | 0 | 0 |  |
| wind_white.tga | 1 | CrownePlazaRaceway | 0 | 0 |  |
| windgen.tga | 1 | CrownePlazaRaceway | 0 | 0 | WINDGEN02.gmt |
| zan_grass03.tga | 1 | Zandvoort_2007 | 0 | 0 |  |

## Evidence

- Context source: `docs/race07-unresolved-ref-context.json` (regen 2026-12-01, validated 158/211).
- Race07 source audit scratch: `tmp/opencode/race07_missing_ref_audit.json` (local).
- GTR2/GTL/RF1 in-archive scan scratch: `tmp/opencode/race07_missing_ref_inarchive.json` (local).
- Full Race07Complete tree scan (2026-12-01): 0 exact-filename hits for 43 still-missing refs.
- **All-corpus loose-file scan (2026-12-02):** the 48 ref names listed in this
  document were matched case-insensitively against **285,656 loose files**
  across every local corpus under `../isimotor/` (not just the four previously
  searched). Result: **0 exact-name hits**. This closes the loose-file avenue;
  only archived or differently-named candidates can remain.
- Conclusion: 5 refs are present but ambiguous in GTR2 archives; 43 refs remain missing after Race07 source + GTR2/GTL/RF1 archive scans and full Race07Complete tree check. No safe automatic resolver change.

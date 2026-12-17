#!/usr/bin/env python3
"""Report verified conversion coverage by source family and file type.

This is a *status dashboard*, not a converter. All numbers come from the
full-tier regression tests and docs already in this repository; it prints a
compact, reproducible summary of what is convertible, what is offline-validated,
and what remains blocked. Use ``--json`` for machine-readable output.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

# Status values: "validated" = full offline validation passes on sampled data;
# "partial" = a bounded conversion path exists but coverage is limited;
# "read-only" = decoded/inspected but no converter; "blocked" = no path.
FAMILIES = (
    {"family": "Race 07", "source": "Race07Complete", "format": "whole-game driver",
     "status": "validated", "coverage": "100/100 items converted, 0 failures",
     "validation": "manifest + per-item validate_output", "tool": "race07_whole_game.py",
     "gap": "structural only; in-game acceptance; 107 distinct unresolved texture names (150 instances: 44 missing source, 61 ambiguous cross-track, 2 fragment artifacts) from full 2026-12-13 sweep"},
    {"family": "rFactor 1", "source": "RF1Vanilla", "format": "GMT meshes",
     "status": "validated", "coverage": "253/253 archived members",
     "validation": "validate_conversion + independent reader",
     "tool": "rf1_to_gtr2.py", "gap": "in-game acceptance; per-track config values"},
    {"family": "rFactor 1", "source": "RF1Vanilla", "format": "whole-game driver",
     "status": "validated", "coverage": "16/16 locations converted, 0 failures",
     "validation": "manifest + per-location validate_gtr2_tree",
     "tool": "rf1_whole_game.py",
     "gap": "generic template values; in-game acceptance"},
    {"family": "GT Legends", "source": "GTLSteam", "format": "whole-game driver",
     "status": "validated", "coverage": "11/11 locations converted, 0 failures",
     "validation": "manifest + per-location validate_gtr2_tree",
     "tool": "gtl_whole_game.py",
     "gap": "same-name/generic template values; in-game acceptance"},
    {"family": "GT Legends", "source": "GTLSteam", "format": "HAT heights",
     "status": "partial", "coverage": "1/2 GTL layouts have a GTR2 reference",
     "validation": "hat_height_match + validate_hat",
     "tool": "media_tool.py hat-transfer-heights",
     "gap": "in-game acceptance; 1/2 layouts lack a stock HAT reference"},
    {"family": "GT Legends", "source": "GTLSteam", "format": "vehicle batch conversion",
     "status": "validated",
     "coverage": "full 29/29 model roots: 96 cars, 3,607 meshes, 13,903 archive members, 201 textures, 0 invalid/failed/unresolved; source physics preserved; mid-name style tokens (<N>) resolved",
     "validation": "convert_car + validate_output + vehicle_package_report --source-compare",
     "tool": "race07_vehicle_to_gtr2.py / vehicle_batch.py",
     "gap": "audio/UI packaging and runtime acceptance pending; non-digit style variants handled via numbered members"},
    {"family": "GTR 2004", "source": "GTR1Vanilla", "format": "third-magic GMT meshes",
     "status": "validated", "coverage": "full corpus: 36,128 scanned -> 36,128 written, 0 failures (descriptor, object-mesh fallback, and 3 GMOTOR_GMT_1.00 geometry containers decoded; 3 GMOTOR meshes verified with UVs; Barcelona/Spa packages audit 0 problems)",
     "validation": "parse + material tail + verify_gmt_geometry/UVs + track_package_report", "tool": "gtr1_to_gmt.py / batch_convert.py",
     "gap": "in-game acceptance; material-template fidelity and runtime validation pending"},
    {"family": "GTR 2004", "source": "GTR1Vanilla", "format": "vehicle batch conversion",
     "status": "partial",
     "coverage": "full 19/19 model roots: 232 cars, 2,855 meshes, 5,113 archive members, 960 textures, 0 invalid/failed; 214 report-level unresolved CAS refs classified by audit as 152 external/shared mesh refs (0 package problems); 3 gear-ratio warnings",
     "validation": "convert_car + validate_output + vehicle_package_report --source-compare",
     "tool": "race07_vehicle_to_gtr2.py / vehicle_batch.py",
     "gap": "external/shared mesh refs and audio/UI packaging plus runtime acceptance pending"},
    {"family": "Race 07 DLC", "source": "Race07Complete", "format": "RaceGMT meshes",
     "status": "validated", "coverage": "643/643 meshes",
     "validation": "parse + material tail", "tool": "race_gmt.py --to-gtr2",
     "gap": "column 4 unassigned; in-game acceptance"},
    {"family": "Race 07 DLC", "source": "Race07Complete", "format": "whole track tree",
     "status": "partial", "coverage": "67/67 tracks converted, 0 validation failures",
     "validation": "validate_output (archive/GMT/plaintext/TRK linkage)",
     "tool": "race07_to_gtr2.py",
     "gap": "structural + partial runtime: Curitiba drives cleanly; Brno "
            "loads intermittently (CUBE FLAG_TOT registration race, sky "
            "whiteout, pit-box wedge); FootController crash fixed at "
            "converter source 2026-12-11; 107 distinct unresolved texture "
            "names remain (150 instances; 44 missing source, 61 ambiguous "
            "cross-track, 2 fragment artifacts)"},
    {"family": "Race 07", "source": "Race07Complete", "format": "vehicle batch conversion",
     "status": "validated",
     "coverage": "full 119/119 model roots: 823 cars, 7,577 meshes, 19,713 archive members, 5,547 textures, 0 invalid/failed/unresolved; nested CAS search paths and external series .hdc/.aud/.cam config refs resolved package-local; bare GearFile emitted in package root",
     "validation": "convert_car + validate_output + vehicle_package_report --source-compare",
     "tool": "race07_vehicle_to_gtr2.py / vehicle_batch.py",
     "gap": "6 non-fatal derived-power warnings + 4 missing/invalid tire-radius warnings; audio/UI packaging and runtime acceptance pending"},
    {"family": "Race 07 DLC", "source": "Race07Complete", "format": "car tree",
     "status": "partial", "coverage": "33 cars converted, 0 validation failures",
     "validation": "validate_output (archive/GMT/keys/CAS linkage)",
     "tool": "race07_vehicle_to_gtr2.py",
     "gap": "structural + partial runtime: BMW 320si full laps + pit-in "
            "stop; Amazon/SEAT Leon 2008/BMW_2002 session entry + pit-lane "
            "drive; Cadillac session entry + auto-mode engagement; manual "
            "scripted engagement stalls on Cadillac (auto mode works); "
            "FootController null crash fixed at converter source 2026-12-11 "
            "(6 critical HDC keys appended to binary .hdc)"},
    {"family": "Race 07 / GTL / GTR2", "source": "Race07Complete,GTLSteam,GTR2Steam",
     "format": "engine/gearbox physics", "status": "partial",
     "coverage": "146 JCA .eng/.grb sources decrypt; block/single-key transfer",
     "validation": "section-aware block comparison", "tool": "text_convert.py --phys-to-template",
     "gap": "no in-game physics validation; other physics formats unmapped"},
    {"family": "F1 2002 / F1 2001 / F1C / NASCAR", "source": "F12001,F12002,F1C,NascarSimRacing,NT2003,NT2004",
     "format": "CUBE MTS 4.10/4.20 meshes", "status": "validated",
     "coverage": "CUBE vertex-buffer decoder: full batch family 90,419/90,419 converted (0 skipped; 2026-12-16 prefixed versioned-header fix recovered the 3 former not_cube_mts members) across F12001/F12002/F1C/NascarSimRacing/NT2003/NT2004, incl. prefixed payloads; embedded material tables emitted to GTR2 material records",
     "validation": "parse + index bounds + submesh/UV/material preservation", "tool": "mts_format.to_gtr2_gmt",
     "gap": "template material fallback for unparseable/absent material tables; runtime acceptance"},
    {"family": "F1 2000/2001/2002", "source": "F12000,F12001,F12002,F1CS2000",
     "format": "track packages", "status": "partial",
     "coverage": "18 packages each: F1 2000 14,177 converted / 0 failed; F1 2001 v6 18 packages 13,897 converted / 0 failed / 19,381 written, 18/18 audit-clean/0 problems (18 TRKs, 10,245 mesh refs, 17,822 AIW waypoints; f12001_track_packages_v6_20261216.json); F1 2002 16,180 / 0; F1CS2000 14,177 / 0",
     "validation": "track_to_gtr2 reports + disk counts", "tool": "track_to_gtr2.py",
     "gap": "F1 2001 track packages regenerated 2026-12-16 with fixed MTS parser (18/18 audit-clean, 0 problems; f12001_track_packages_v6_20261216.json); shared-archive packages and MTS materials regenerated; source-side AIW wp_score warnings; runtime acceptance"},
    {"family": "NASCAR family", "source": "NascarSimRacing,NT2003,NT2004",
     "format": "track packages + MTS", "status": "validated",
     "coverage": "NASCAR SimRacing 125/125 layouts (120,939 converted/167,295 written); NT2003 60/60 (25,968/56,692); NT2004 26/26 folders (14,095/18,542); 0 failed; MTS family 90,419/90,419; NT2004 vehicles via main.dmp RAR overlay: 68/68 roots/68 cars/9,540 meshes/18,279 members/1,058 textures, 0 invalid/audit problems (42.84 s; nt2004_all_vehicles_20261216.json)",
     "validation": "track_package_report disk counts", "tool": "track_to_gtr2.py / mts_format.py",
     "gap": "source-side AIW bitfields warnings (NT2003); vehicle batches clean after multi-token/no-space `.mts` CAS rewrite + loose `.mts` conversion: NSR 181 cars/594 meshes/3,328 members/1,533 textures (0 unresolved, `nsr_post_loose_mts_20261215.json`), NT2003 69 cars/391/1,365/760 (0 unresolved, `nt2003_post_token_fix_20261215.json`), NT2004 68/68 cars via main.dmp RAR config overlay (`nt2004_all_vehicles_20261216.json`); 3/5 non-fatal physics validation warnings; audio/fidelity and runtime acceptance pending"},
    {"family": "F1 2000-2002 / F1C", "source": "F12000,F1CS2000,F12001,F12002,F1C",
     "format": "vehicle batch classification", "status": "partial",
     "coverage": "F1 2001 full batch clean: 1/1 model root, 29 cars, 770 meshes, 1,067 archive members, 29 textures, 0 invalid/failed/unresolved (7.26 s; f12001_full_batch_20261216.json); F1 2002 full batch clean: 1/1 root, 29 cars, 748 meshes, 1,203 members, 129 textures, 0 invalid/failed/unresolved (7.06 s; f12002_full_batch_20261216.json); F1 2000 and F1CS2000 legacy .VHS/.VEH cars converted via f12000_car_to_gtr2.py: 25/25 cars clean in each corpus (531 team VRLs/corpus converted, 21/car, 0 audit problems; f12000_all_vehicles_20261216.json, f1cs2000_all_vehicles_20261216.json); F1C RAR config overlay in main.dmp: 44/44 roots/88 cars/5,154 meshes/18,174 members/352 textures, 0 invalid/audit problems (33.36 s; f1c_all_vehicles_20261216.json)",
     "validation": "vehicle_batch --source-compare + vehicle_package_report", "tool": "race07_vehicle_to_gtr2.py / vehicle_batch.py / f12000_car_to_gtr2.py",
     "gap": "F1C/NT2004 RAR config archives: vehicle batches clean and track overlays converted (F1C 67/67, NT2004 37/37 audit-clean; reports f1c_track_config_overlay_20261216.json, nt2004_track_config_overlay_20261216.json); 21 F1C non-fatal gear-ratio warnings; 3 advisory track material warnings triaged (`material_warning_triage_f1c_nt2004_20261216.json`: BLUE GRAVEL/GREENTARMAC source-side no-rename/audit 0); F1 2001/2002 audio/UI and runtime acceptance pending"},
    {"family": "F1 Challenge 99-02 / NASCAR Thunder 2004", "source": "F1C,NT2004",
     "format": "RAR-overlay track packages", "status": "validated",
     "coverage": "F1C 67/67 layouts (17 locations): 431 archives, 43,129 converted/44,778 copied/87,907 written, 67 TRK/AIW/GDB, 72,723 AIW waypoints, 37,630 TRK mesh refs, 0 audit problems (417.45 s; 1 advisory material warning); NT2004 37/37 event layouts (24 locations): 172 archives, 19,079/10,146/29,225, 37 TRK/AIW/GDB, 34,322 AIW waypoints, 17,701 mesh refs, 0 audit problems (80.75 s; 2 advisory material warnings)",
     "validation": "rar_track_to_gtr2.py + track_to_gtr2.build config overlay + track_package_report", "tool": "rar_track_to_gtr2.py / track_to_gtr2.py",
     "gap": "RAR configs extracted from misnamed main.dmp via unar; parent AIW/CAM fallback used for NT2004 events; advisory material warnings 3 triaged source-side no-rename (`material_warning_triage_f1c_nt2004_20261216.json`); runtime acceptance pending"},
    {"family": "Sports Car GT", "source": "SportsCarGtUsa", "format": "VRL meshes + .VEH/CDB car package + Scene.mas layout configs",
     "status": "partial", "coverage": "13,292/13,293 batch members; `scgt_car_to_gtr2.py` representative G01BMWA package strict-valid/audit-clean (6 VRLs/0 problems); `scgt_scene.py` parses 160 SCN/27 track AIWs (13,809 waypoints)/2 terrain/5 PRT; GDB synthesis from SCN metadata",
     "validation": "parse + material tail + validate_output/vehicle_package_report + scene parser tests", "tool": "vrl_to_gmt / batch_convert.py / scgt_car_to_gtr2.py / scgt_scene.py",
     "gap": "single invalid member classified (VEGA.MAS/FNCE02.VRL internally inconsistent); SCGT GTR2 TRK/AIW synthesis blocked on missing GTR2 waypoint fields + unverified old VRL transforms; expanded target evidence (F1C/NT2004 RAR AIWs: wp_score sector formula, wp_perp F1C match, wp_width ordering 13,809/13,809, wp_dwidth non-derivable; scgt_aiw_expanded_target_evidence_20261216.json) does not resolve old 4-field wp_score/GRID/PITS/TELEPORT; GDB metadata synthesis implemented; in-game acceptance"},
    {"family": "F1 2000 / 2001", "source": "F12000,F12001", "format": "textures",
     "status": "validated", "coverage": "315 + 5,243 sampled textures",
     "validation": "valid BMP headers", "tool": "mas_tool.py extract --as-bmp",
     "gap": "four tiny transparency blobs"},
    {"family": "BMW M3 Challenge", "source": "BMWM3Challenge", "format": "mesh carry-over",
     "status": "partial", "coverage": "26/26 same-name GMTs byte-identical to GTR2; full 2/2 vehicle dirs strict-valid + audit-clean: 17 .car, 57 meshes, 305 archive members (6 .gtr incl. shared STEX/TALENT), 33 textures, 0 failed/unresolved; source physics preserved",
     "validation": "hash comparison + convert_car/validate_output + vehicle_package_report --source-compare", "tool": "corpus_diff.py / vehicle_to_gtr2.py / vehicle_batch.py",
     "gap": ".bmw=GMOTORMAS10 (GTR2-identical); whole-game track path done (1/1 item, 0 invalid); audio/UI packaging and in-game acceptance pending"},
    {"family": "RaceRoom", "source": "RaceRoomTheGame,RaceRoomTheGame2,VolvoTheGame",
     "format": "loose JCA GMT meshes", "status": "partial",
     "coverage": "full GMT corpus COMPLETE: 16,629/16,629 written, 0 errors (RaceRoom1 4,226; RaceRoom2 10,377 = 9,405 as-is + 972 racegmt-converted; Volvo 2,026); track packages complete for Hockenheim GP/National/Short, Imola_2008, Laguna_Seca, Nurburgring, Chayka, Gothenburg; full post-packaging batches clean: Volvo 8/8 models/16 cars/444 meshes/962 members/210 textures (50.23 s), RaceRoom1 3/3/38/192/512/240 (35.29 s), RaceRoom2 6/6/102/459/1,239/593 (73.62 s), all 0 invalid",
     "validation": "parse_gmt meshes + material tail + track_package_report", "tool": "raceroom_to_gtr2.py",
     "gap": "N30 complete: NumPy JCA fast path + Volvo/RaceRoom1/RaceRoom2 post-packaging batches clean; 1 non-fatal derived-power physics warning each on RaceRoom1/2; audio/UI packaging and in-game acceptance pending; RaceGMT\\0 variants via race_gmt.to_gtr2_gmt"},
    {"family": "rFactor 1", "source": "RF1Vanilla", "format": "vehicle batch conversion",
     "status": "validated",
     "coverage": "full 13/13 model roots: 272 .veh->.car, 1,535 meshes, 4,127 archive members, 527 textures, 0 invalid, source physics preserved; per-vehicle upgrade .hdc/.eng variants emitted (rTrainer 1+1, Rayzor 3+3, etc.); stock-shared DamageFile=damage -> damage.dmg fallback applied 27 times; 2 remaining .hdc refs (parent-shared doublewishbone.pm) + 1 .veh ref (Default.sfx) + 1 gear-ratio warning + 1 failed mesh group (30 source-side rF3.mas members) reported (`rf1_post_damage_fallback_20261215.json`)",
     "validation": "convert_car + validate_output + strict multi-archive validator + vehicle_package_report --source-compare",
     "tool": "race07_vehicle_to_gtr2.py / vehicle_batch.py",
     "gap": "virtual engine modifiers (GeneralTorqueMult/GeneralPowerMult/GeneralEngineBrakeMult/TorqueCurveShift) reported not implemented; non-digit style tokens and .cam camera/spinner fields remain; rF3.mas 30 source-side encrypted/non-decodable GMT members and parent-shared doublewishbone.pm remain classified; audio/UI/talent packaging and runtime acceptance pending"},
    {"family": "Top Race 2009", "source": "SimuladorTopRace2009", "format": "GMT meshes + track packages",
     "status": "partial", "coverage": "full GMT corpus: 18,311 scanned -> 18,190 written (gsc family); 24/24 track layouts packaged: 36,588 GMTs converted, 2 failed, 24 TRKs; full vehicle batch 2/2 model roots: 41 cars, 154 meshes, 592 archive members, 241 textures, 0 invalid/unresolved",
     "validation": "finite+plausible geometry + track_package_report + vehicle_package_report", "tool": "batch_convert.py --family gsc / track_to_gtr2.py",
     "gap": "120 material-prefix notes (BLACKDIRT); 1 no_gsc_geometry; audio/UI and runtime acceptance pending"},
    {"family": "Superleague F2009", "source": "SuperleagueFormula2009", "format": "config parsers + track packages",
     "status": "partial", "coverage": "6/6 track layouts packaged: 3,636 GMTs converted, 0 failed, 5,961 written; full GMT corpus 3,773 -> 3,734 written; full vehicle batch 2/2 model roots: 19 cars, 128 meshes, 445 archive members, 91 textures, 0 invalid; 3 unresolved .hdc refs non-fatal",
     "validation": "simbin_text_tool parse_veh/rcd/cam/scn + track_package_report + vehicle_package_report", "tool": "simbin_text_tool.py / track_to_gtr2.py",
     "gap": "39 terrain material-prefix notes; 3 `.hdc` refs non-fatal; audio/UI and runtime acceptance pending"},
    {"family": "TC 2000", "source": "TC2000", "format": "RCD/talent configs + track packages",
     "status": "partial", "coverage": "24/24 track layouts packaged: 30,332 GMTs converted, 2 failed, 44,406 written; full GMT corpus 18,888 -> 18,574 written; full vehicle batch 1/1 model root: 36 cars, 277 meshes, 685 archive members, 185 textures, 0 invalid/unresolved; 14 .hdv all converted (.hdv->.hdc)",
     "validation": "parse_rcd + validate_rcd + track_package_report + vehicle_package_report", "tool": "simbin_text_tool.py / track_to_gtr2.py",
     "gap": "313 material-prefix notes; audio/UI and runtime acceptance pending"},
    {"family": "GSC family", "source": "GameStockCar,StockCarExtreme,Automobilista,CopaPetrobrasdeMarcas",
     "format": "batch GMT conversion", "status": "partial",
     "coverage": "full corpus COMPLETE: 182,709 scanned -> 177,599 written (EXIT=0; 177,599 unique files on disk); bounded sample 500/500; track packages AMS 122/122, SCE 70/70, Top Race 24/24, TC 2000 24/24, Superleague 6/6, Copa 6/6, Lexus 3/3, GSC 13/13 (21,799 converted, 0 failed); full AMS vehicle batch 45 model roots: 43/45 roots and 1,307/1,310 cars clean (1,310 cars total, 12,026 meshes, 27,469 archive members, 6,529 textures; 0 failed/unresolved meshes/CAS/HDC/MAS; 0x20004031 GMT magic recovered; 3 cars source-side missing HDV names absent loose and in AMS.exe)",
     "validation": "re-parse + material checks + byte-exact UVs", "tool": "batch_convert.py --family gsc / track_to_gtr2.py",
     "gap": "4,826 no_gsc_geometry (post-decrypt, no usable submeshes); material-prefix notes advisory; track packages regenerated 2026-12-14 with shared refs; full GSC/Copa/SCE/AMS vehicle packaging batches verified (GSC 2/2 35 cars, Copa 2/2 18 cars, SCE 21/21 503 cars/20 clean, AMS 45 roots/43 clean/1,307 of 1,310 cars clean; 2 AMS roots source-side invalid for 3 absent HDV descriptors); runtime acceptance"},
    {"family": "Vehicle-side batch", "source": "RF1, GSC, SCE, AMS, Copa, BMW + legacy corpora", "format": "vehicle packaging + audit", "status": "partial",
     "coverage": "2026-12-15/16 post-packaging batches: RF1 13/13 model roots (272 cars/1,535 meshes/4,127 members/527 textures clean); GSC 2/2 (35/221/669/204 clean); Copa 2/2 (18/910/1,234/52 clean); SCE 21/21 (503 cars/3,617/8,584/2,473; 20 clean, F_Vee source-side zero-face GMT); BMW 2/2 (17/57/305 clean); GTL 29/29 (96/3,607/13,903/201 clean); GTR1 19/19 (232/2,855/5,113/960, 0 invalid; 152 external refs); Top Race 2/2 (41/154/592/241 clean); Superleague 2/2 (19/128/445/91, 0 invalid); TC2000 1/1 (36/277/685/185, 0 invalid, 14/14 hdv); Lexus 1/1 (11/94/217/11, 0 invalid); AMS full 45 roots: 43/45 roots and 1,307/1,310 cars clean (1,310 cars/12,026 meshes/27,469 members/6,529 textures, 0 failed/unresolved meshes/CAS/HDC/MAS; 2 roots/3 cars source-side missing HDV names absent loose+AMS.exe), embedded overlay 1,307/1,310 core-complete; Volvo 8/8 (16/444/962/210 clean); RaceRoom1 3/3 (38/192/512/240 clean); RaceRoom2 6/6 (102/459/1,239/593 clean); Race07 119/119 (823/7,577/19,713/5,547 clean, 185.23 s); F1 2001/2002 1/1 each (29/770/1,067/29 and 29/748/1,203/129 clean); SCGT 56/56 VEH clean",
     "validation": "strict validate_output + vehicle_package_report (car/CAS/archive/mesh/material/physics closure + source compare) + vehicle_source_gap_report",
     "tool": "race07_vehicle_to_gtr2.py / vehicle_batch.py / vehicle_package_report.py / source_vfs.py",
     "gap": "AMS full batch complete (43/45 roots clean; 3 cars source-side missing HDV names absent loose+AMS.exe); F1 2001/2002 clean; F1 2000/F1CS2000 legacy VHS/VEH cars clean (25/25 each); F1C/NT2004 configs unlocked from main.dmp RARs: F1C 44/44 roots/88 cars/5,154 meshes/18,174 members/352 textures, NT2004 68/68 roots/68 cars/9,540 meshes/18,279 members/1,058 textures, all 0 invalid/audit problems (f1c_all_vehicles_20261216.json, nt2004_all_vehicles_20261216.json); earlier MAS-only scan had 0 config members but RARs carry F1C 68 AIW/71 GDB/68 SCN and NT2004 26 AIW/42 GDB/38 SCN; track overlays now converted by rar_track_to_gtr2.py (F1C 67/67, NT2004 37/37 audit-clean); Volvo/RaceRoom1-2/Race07/AMS/GTL/GTR1/BMW/NSR/NT2003 clean; virtual upgrade engine modifiers/style tokens, audio/UI and runtime acceptance pending; Race07 6 non-fatal derived-power warnings (tire-radius warnings cleared); SCGT full car batch 56/56 clean; track geometry/TRK/GDB conversion implemented (ATLN1 audit-clean), old-schema AIW synthesis blocked (N32)"},
    {"family": "Lexus IS F Track Time", "source": "LexusIsfTrackTime", "format": "old-layout GMTs",
     "status": "validated", "coverage": "oldgmt full run 1,712/1,712 written; carryover 1,573 validated; full vehicle batch 1/1 model root: 11 cars, 94 meshes, 217 archive members, 11 textures, 0 invalid/unresolved; 1 gear-ratio warning",
     "validation": "old_to_new_semantic re-parse + vehicle_package_report", "tool": "batch_convert.py --family oldgmt",
     "gap": "runtime acceptance"},
)

RUNTIME_BANNER = (
    "Partial runtime acceptance (2026-12-11): converted TRK/AIW ran in a "
    "dedicated-server session; converted GTL track (NTHockenheim) loaded "
    "and driven a full lap in the client 2026-12-06. Converted cars now "
    "reach client acceptance on sampled items: BMW 320si 2008 (full laps "
    "+ pit-in stop), Amazon/SEAT Leon 2008/BMW_2002 (session entry + "
    "pit-lane drive), Cadillac (session entry + auto-mode engagement). "
    "Converted track Curitiba drives cleanly; Brno loads intermittently "
    "(CUBE FLAG_TOT registration race, sky whiteout, pit-box wedge). "
    "FootController null crash fixed at converter source 2026-12-11 (6 "
    "critical HDC keys). Runtime experiments must use the UMU-Proton+DXVK "
    "path in docs/gtr2-runtime-setup.md (plain Wine 11.21 fails). "
    "Broad acceptance and many tracks remain open — see "
    "docs/current-mission.md."
)


def runtime_banner() -> str:
    return RUNTIME_BANNER


BLOCKERS = (
    {"issue": "in-game acceptance", "state": "partial",
     "detail": "converted cars now reach client acceptance on sampled "
               "items: BMW 320si 2008 (full laps + pit-in stop on "
               "Anderstorp and GP Hockenheim); Amazon, SEAT Leon 2008 "
               "and BMW_2002 (session entry + pit-lane drive); Cadillac "
               "(session entry + auto-mode engagement; manual scripted "
               "engagement stalls deterministically). Converted track: "
               "Curitiba drives cleanly; Brno loads intermittently (CUBE "
               "FLAG_TOT registration race; sky whiteout; pit-box wedge) "
               "— FootController crash RESOLVED at converter source "
               "2026-12-11 (6 HDC keys). Runtime path: UMU-Proton+DXVK, "
               "not plain Wine. See docs/current-mission.md WS1. "
               "Dedicated server never opens track meshes even for stock content"},
    {"issue": "GMT f0 exact encoding", "state": "open",
     "detail": "mod-256 low-byte signal and family-level material association only"},
    {"issue": "RaceGMT column 4", "state": "open",
     "detail": "no relationship to decoded geometry, UVs, normals or axes"},
    {"issue": "replay small_b identity", "state": "open",
     "detail": "slow continuous state channel correlated with smoothed steering; not fixed-point quantized and uncorrelated with yaw-rate derivatives, no unit mapping"},
    {"issue": "FXM animation binding", "state": "partial",
     "detail": "TRS keyframes decode; .ani files give explicit GMT/LMA/Motions bindings (7,489 records), but in-game animation playback is untested"},
    {"issue": "AMS embedded EXE vehicle configs", "state": "resolved",
     "detail": "solved 2026-12-15: .index path→GUID + .keyMan GUID→key mapping + lzma86head decodes all 365 AMS vehicle configs; source_vfs overlays AMS (1,307/1,310 core-complete, 364 embedded entries, 0 decode failures; 3 HDVehicle missing); full AMS vehicle batch 2026-12-16: 43/45 model roots and 1,307/1,310 cars clean (12,026 meshes/27,469 members/6,529 textures, 0 failed/unresolved meshes/CAS/HDC/MAS); remaining F_Ultimate_N.hdv, Ultima_Gamepad.hdv, Ultima_testphysics.hdv are absent from both loose GameData/Vehicles and AMS.exe resources (source-side). SCE/Copa embedded text configs also decode and overlay cleanly"},
)


def whole_game_summary(directory: str | Path) -> dict:
    """Aggregate per-dimension coverage from any whole-game driver manifest."""
    base = Path(directory)
    manifest_path = next((base / name for name in
                          ("manifest.json", "rf1-manifest.json",
                           "gtl-manifest.json")
                          if (base / name).is_file()), None)
    if manifest_path is None:
        return {"error": f"no whole-game manifest in {base} "
                         "(expected manifest.json, rf1-manifest.json or "
                         "gtl-manifest.json)"}
    try:
        manifest = json.loads(manifest_path.read_text())
    except (OSError, ValueError) as exc:
        return {"error": f"unreadable manifest: {exc}"}
    coverage: Counter = Counter()
    for entry in manifest.values():
        # Race07 stores derived coverage; the rF1/GTL drivers store the raw
        # per-item conversion report, whose integer counters are comparable.
        dimensions = entry.get("coverage")
        if dimensions is None:
            dimensions = {k: v for k, v in (entry.get("report") or {}).items()
                          if isinstance(v, int) and not isinstance(v, bool)}
        for key, value in (dimensions or {}).items():
            if isinstance(value, (int, float)):
                coverage[key] += value
    versions = {str(entry.get("version", ""))[:16] for entry in manifest.values()}
    result = {
        "directory": str(directory),
        "items": len(manifest),
        "tracks": sum(k.startswith("track:") for k in manifest),
        "cars": sum(k.startswith("car:") for k in manifest),
        "valid": sum(entry.get("ok") is True for entry in manifest.values()),
        "errors": sum("error" in entry for entry in manifest.values()),
        "distinct_pipeline_versions": len(versions - {""}),
        "coverage": dict(sorted(coverage.items())),
    }
    if "split_artifact_refs_ignored" in coverage:
        result["split_artifact_refs_ignored"] = int(
            coverage["split_artifact_refs_ignored"])
    report_names = {"manifest.json": "conversion-report.json",
                    "rf1-manifest.json": "rf1-conversion-report.json",
                    "gtl-manifest.json": "gtl-conversion-report.json"}
    report_path = base / report_names[manifest_path.name]
    if report_path.is_file():
        try:
            report = json.loads(report_path.read_text())
            delta = ((report.get("summary") or {}).get("run_delta"))
            if delta is not None:
                result["run_delta"] = delta
        except (OSError, ValueError):
            pass
    return result


def vehicle_report_summary(report_path: str | Path) -> dict:
    """Summarize statuses and aggregate package-audit findings from a batch report."""
    path = Path(report_path)
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        return {"error": f"unreadable vehicle report: {exc}"}
    if not isinstance(data, dict) or not isinstance(data.get("results"), list):
        return {"error": "vehicle report has no results list"}
    results = [r for r in data["results"] if isinstance(r, dict)]
    from vehicle_batch import summarize_audits

    summary = data.get("summary") if isinstance(data.get("summary"), dict) else {}
    audit_summary = summary.get("audit_summary")
    if not isinstance(audit_summary, dict):
        audit_summary = summarize_audits(results)
    return {
        "path": str(path),
        "items": len(results),
        "statuses": dict(Counter(r.get("status", "unknown") for r in results)),
        "audit_summary": audit_summary,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", action="store_true", help="emit JSON")
    ap.add_argument("--runtime-results", metavar="DIR",
                    help="dedicated-server Results directory to summarise")
    ap.add_argument("--expect-scene", metavar="NAME",
                    help="expected .trk basename for --runtime-results")
    ap.add_argument("--expect-length", type=float, metavar="METRES",
                    help="expected track length for --runtime-results")
    ap.add_argument("--whole-game", metavar="DIR",
                    help="whole-game output dir; report manifest coverage")
    ap.add_argument("--vehicle-report", metavar="JSON",
                    help="vehicle_batch report JSON; summarize package audits")
    args = ap.parse_args(argv)
    if args.vehicle_report:
        result = vehicle_report_summary(args.vehicle_report)
        if args.json:
            print(json.dumps(result, indent=2))
        elif "error" in result:
            print("Vehicle report: " + result["error"])
        else:
            audit = result["audit_summary"]
            print(f"Vehicle report: {result['path']}")
            print("  statuses: " + ", ".join(
                f"{key}={value}" for key, value in
                sorted(result["statuses"].items())))
            print(
                f"  packages: {audit.get('packages', 0)} "
                f"(with problems: {audit.get('packages_with_problems', 0)}), "
                f"problems: {audit.get('problems', 0)}")
            print(
                f"  cars: {audit.get('cars', 0)}, "
                f"cas: {audit.get('cas_files', 0)}, "
                f"local archives: {audit.get('local_archives', 0)}, "
                f"archive members: {audit.get('archive_members', 0)}, "
                f"GMT sampled: {audit.get('gmt_sampled', 0)}")
            issues = audit.get("counts") or {}
            print("  issues: " + (", ".join(
                f"{key}={value}" for key, value in issues.items()
                if value) or "none"))
            compare = audit.get("source_compare") or {}
            print(
                "  source compare: compared="
                f"{compare.get('compared', 0)}, "
                f"errors={compare.get('errors', 0)}, "
                f"differences={compare.get('differences', 0)}")
        return 0
    if args.runtime_results:
        from runtime_sandbox import parse_session_results, acceptance_report

        results = parse_session_results(args.runtime_results)
        verdict = acceptance_report(results, args.expect_scene or "",
                                    args.expect_length)
        if args.json:
            print(json.dumps({"sessions": results, "verdict": verdict},
                             indent=2))
        else:
            print(f"Runtime sessions: {verdict['sessions']}")
            print(f"Scene matches:    {verdict['scene_matches']}")
            print(f"Length matches:   {verdict['length_matches']}")
            print("Accepted: " + ("yes" if verdict["accepted"] else "no"))
        return 0
    whole_game = (whole_game_summary(args.whole_game)
                  if args.whole_game else None)
    report = {"families": list(FAMILIES), "blockers": list(BLOCKERS),
              "legend": {"validated": "offline validation passes on sampled data",
                         "partial": "bounded conversion path exists",
                         "read-only": "decoded but no converter",
                         "blocked": "no path without new evidence"}}
    if whole_game is not None:
        report["whole_game"] = whole_game
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("ISIMotor -> GTR2 conversion status (offline validation + "
              "partial runtime)\n")
        for family in FAMILIES:
            print(f"{family['source']:24s} {family['format']:26s} "
                  f"{family['status']:9s} {family['coverage']}")
            print(f"  tool: {family['tool']}")
            print(f"  gap:  {family['gap']}")
        print("\nOpen blockers:")
        for blocker in BLOCKERS:
            print(f"  [{blocker['state']:7s}] {blocker['issue']}: {blocker['detail']}")
        if whole_game is not None:
            print("\nWhole-game conversion:")
            if "error" in whole_game:
                print("  " + whole_game["error"])
            else:
                print(f"  items: {whole_game['items']} "
                      f"(tracks {whole_game['tracks']}, cars {whole_game['cars']}), "
                      f"valid {whole_game['valid']}, errors {whole_game['errors']}, "
                      f"pipeline versions {whole_game['distinct_pipeline_versions']}")
                coverage_text = ", ".join(
                    f"{key}={value}" for key, value in
                    whole_game["coverage"].items()) or "none"
                print("  coverage: " + coverage_text)
                delta = whole_game.get("run_delta")
                if delta is not None:
                    print(f"  last run delta: new problems="
                          f"{delta['items_with_new_problems']}, new items="
                          f"{delta['new_items']}, new unresolved refs="
                          f"{delta['new_unresolved_refs']}")
        print("\n" + RUNTIME_BANNER)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

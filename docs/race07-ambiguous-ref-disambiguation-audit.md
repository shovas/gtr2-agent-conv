# Race07 ambiguous-ref disambiguation audit (2026-12-01)

Read-only context disambiguation for top high-instance ambiguous genuine-or-mixed
unresolved refs. Source: `docs/race07-unresolved-ref-context.json` (regen 2026-12-01,
validated 158/211). Candidates: exact-filename matches in GTR2Steam, Race07Complete,
GTLSteam, RF1Vanilla GameData loose files; SHA256 and DDS header dims recorded.

No resolver changes made. A candidate is "uniquely plausible" only with strong
track/material/format evidence; none found.

## banner.dds, line_01.dds, line_02.dds, line_03.dds

Top report instances (6,4,4,4) but classified as **missing** (0 exact/stem image
candidates in 4-corpora loose walk; no GTR2/GTL/RF1 archive hits from missing-ref
audit). Disambiguation not applicable.

## cone.dds (ambiguous_exact, 4 report instances, 4 unique SHA256)

Reporting contexts: Hill (Cone01-02.gmt), MidOhio (ConeChic01-24, Cone_01-51),
Poznan (Cone01-20), Zolder09 (Cone04-05). Materials empty in context extract.

| Candidate SHA256 (16) | Count | Bytes | Dims | Sample paths |
|---|---:|---:|---|---|
| 61e41d0063068738 | 2 | 2184 | DDS header not parsed | Race07Complete/.../Curitiba_2007/TEXTURES/CONE.DDS; Oschersleben_2007/TEXTURES/CONE.DDS |
| eddd941e76b57d33 | 2 | 11080 | 64x256 DXT1 | Race07Complete/.../Hockenheim/Textures/CONE.DDS; Jyllandsringen/Textures/CONE.DDS |
| ea33ffc874b9752e | 1 | 1808 | DDS header not parsed | Race07Complete/.../Magny-Cours/TEXTURES/CONE.DDS |
| d4c5a066bf86ebeb | 1 | 8536 | DDS header not parsed | Race07Complete/.../Nurburg/TEXTURES/CONE.dds |

Evidence: no candidate in reporting tracks; 4 distinct payloads; material context
empty. **No unique plausible candidate.**

## ambulance.dds (ambiguous_exact, 3 report instances, 3 unique SHA256)

Reporting contexts: Imola_2008, Okayama, Okayama_2010 (AMB1_GLASS*, ambulance_*.gmt).

| Candidate SHA256 (16) | Count | Bytes | Dims | Sample paths |
|---|---:|---:|---|---|
| efc0207c93ac252b | 1 | 174720 | 512x512 DXT1 | Race07Complete/.../Chayka/Textures/ambulance.dds |
| 3cfea170e7b780d7 | 2 | 14064 | DDS header not parsed | Race07Complete/.../Laguna_Seca/Textures/ambulance.dds; Road_America/Textures/ambulance.dds |
| 3454a8e5dd6e1e9f | 1 | 174904 | 512x512 DXT1 | Race07Complete/.../Portimao09/TEXTURAS/ambulance.dds |

Evidence: no candidate in reporting tracks; 3 distinct payloads; ambulance livery
likely track-specific. **No unique plausible candidate.**

## asphalt_tem.dds (ambiguous_exact, 3 report instances, 2 unique SHA256)

Reporting contexts: Karlskoga/Karlskoga_10 (t_area_ground.gmt), Valencia_2007
(Track_road01.gmt, track_road08.gmt).

| Candidate SHA256 (16) | Count | Bytes | Dims | Sample paths |
|---|---:|---:|---|---|
| 6895939035a67cfa | 1 | 124088 | DDS header not parsed | Race07Complete/.../Nurburg/TEXTURES/asphalt_tem.DDS |
| 470fcc93cee79d65 | 1 | 489856 | DDS header not parsed | Race07Complete/.../Porto/Textures/asphalt_tem.DDS |

Evidence: no candidate in reporting tracks; 2 distinct payloads; asphalt texture
is track/material-specific. **No unique plausible candidate.**

## border01.dds (ambiguous_exact, 3 report instances, 3 unique SHA256)

Reporting contexts: Karlskoga/Karlskoga_10 (t_area_ground.gmt), Valencia_2007
(Track_road01.gmt, track_road08.gmt).

| Candidate SHA256 (16) | Count | Bytes | Dims | Sample paths |
|---|---:|---:|---|---|
| d0ddefab8ef07c55 | 1 | 22024 | 512x64 DXT1 | Race07Complete/.../Chayka/Textures/border01.dds |
| 5b2ec3d4370d4736 | 1 | 33760 | DDS header not parsed | Race07Complete/.../Nurburg/TEXTURES/border01.dds |
| 9a40325961efe66c | 1 | 35864 | DDS header not parsed | Race07Complete/.../Porto/Textures/border01.dds |

Evidence: no candidate in reporting tracks; 3 distinct payloads; border texture
likely track-specific. **No unique plausible candidate.**

## Same-track candidate scan (2026-12-01)

Read-only scan over ambiguous genuine-or-mixed refs. Method: for each ambiguous
ref, collect exact or stem image candidates across the 4 GameData corpora (loose
filename walk), then check whether any candidate path is under
`Locations/<reporting-track>/` for any reporting track from the context.

Result: **71 ambiguous refs scanned by loose walk, 0 with a same-reporting-track
candidate**. The 5 additional ambiguous_exact refs identified only via GTR2
in-archive scan (`barfence2.dds`, `image5.dds`, `sandedge1.dds`,
`skid_brake7.dds`, `weed_02b.dds`) also have no reporting-track-local candidate
(their GTR2 archive hits are in Barcelona/Hockenheim/Dubai/Enna, while reporting
tracks are Puebla/Imola_2007/Imola_2008/Valencia_2007/Magny-Cours). Combined:
**0/76 ambiguous refs have a same-reporting-track candidate**.

## Conclusion

The top high-instance ambiguous refs audited have no reporting-track-local
candidate and no strong material/dimension evidence for a unique selection. The
full ambiguous set (76 refs: 62 ambiguous_exact + 14 ambiguous_stem) also has no
same-reporting-track candidate. Automatic resolution remains unsafe without
external/stronger material evidence.

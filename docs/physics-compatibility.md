# Physics compatibility summary (source vs stock GTR2)

Generated from local corpus envelopes and ISI HDV/Engine docs; values require unit/range review before rescaling (no silent equivalence is assumed).

| Category | Source files | Target files | Shared/Source keys | Out-of-range keys | Status |
|---|---:|---:|---:|---:|---|
| dmg | 231 | 26 | 76/150 | 63 | shared key names only; direct copy requires unit/range review |
| eng | 489 | 30 | 30/111 | 28 | shared key names only; direct copy requires unit/range review |
| grb | 286 | 25 | 2/3 | 2 | shared key names only; direct copy requires unit/range review |
| hdc | 287 | 44 | 235/532 | 217 | shared key names only; direct copy requires unit/range review |
| hed | 196 | 1 | 11/11 | 10 | shared key names only; direct copy requires unit/range review |
| sp | 325 | 26 | 3/3 | 0 | shared key names; no out-of-range scalar values observed |
| tyr | 291 | 15 | 36/75 | 31 | shared key names only; direct copy requires unit/range review |

## Mapping classifications

| Category | safe_direct_transfer | safe_direct_transfer_range_review | direct_transfer_units_undocumented | explicit_constant_mapping | template_default | unsupported_or_unmapped |
|---|---:|---:|---:|---:|---:|---:|
| dmg | 0 | 53 | 13 | 10 | 0 | 74 |
| eng | 0 | 28 | 2 | 0 | 1 | 81 |
| grb | 0 | 2 | 0 | 0 | 0 | 1 |
| hdc | 17 | 217 | 1 | 0 | 1 | 297 |
| hed | 0 | 10 | 1 | 0 | 0 | 0 |
| sp | 0 | 0 | 3 | 0 | 0 | 0 |
| tyr | 0 | 31 | 5 | 0 | 0 | 39 |

## Per-family summary

| Family | Source files | Category: shared/out-of-range |
|---|---:|---|
| ams | 513 | dmg 76/129 (out 62); eng 30/81 (out 28); grb 2/3 (out 2); hdc 226/455 (out 196); hed 11/11 (out 5); sp 3/3 (out 0); tyr 31/53 (out 25) |
| bmw | 11 | dmg 75/75 (out 29); eng 30/30 (out 4); grb 2/2 (out 0); hdc 0/0 (out 0); hed 11/11 (out 0); sp 3/3 (out 0); tyr 36/36 (out 16) |
| copa | 20 | dmg 76/112 (out 58); eng 30/38 (out 19); grb 2/2 (out 1); hdc 216/305 (out 134); hed 11/11 (out 5); sp 3/3 (out 0); tyr 30/39 (out 20) |
| f12000 | 0 | dmg 0/0 (out 0); eng 0/0 (out 0); grb 0/0 (out 0); hdc 0/0 (out 0); hed 0/0 (out 0); sp 0/0 (out 0); tyr 0/0 (out 0) |
| f12001 | 21 | dmg 0/0 (out 0); eng 0/0 (out 0); grb 2/2 (out 2); hdc 119/153 (out 84); hed 0/0 (out 0); sp 3/3 (out 0); tyr 9/14 (out 6) |
| f12002 | 19 | dmg 0/0 (out 0); eng 0/0 (out 0); grb 2/2 (out 2); hdc 143/231 (out 104); hed 0/0 (out 0); sp 3/3 (out 0); tyr 19/25 (out 11) |
| f1c | 1 | dmg 0/0 (out 0); eng 0/0 (out 0); grb 0/0 (out 0); hdc 0/0 (out 0); hed 0/0 (out 0); sp 3/3 (out 0); tyr 0/0 (out 0) |
| f1cs2000 | 0 | dmg 0/0 (out 0); eng 0/0 (out 0); grb 0/0 (out 0); hdc 0/0 (out 0); hed 0/0 (out 0); sp 0/0 (out 0); tyr 0/0 (out 0) |
| gsc | 16 | dmg 76/104 (out 58); eng 30/38 (out 20); grb 2/2 (out 1); hdc 230/314 (out 136); hed 11/11 (out 5); sp 3/3 (out 0); tyr 32/41 (out 18) |
| gtl | 161 | dmg 75/76 (out 31); eng 30/30 (out 10); grb 2/2 (out 1); hdc 0/0 (out 0); hed 11/11 (out 0); sp 3/3 (out 0); tyr 36/36 (out 23) |
| gtr1 | 88 | dmg 75/75 (out 1); eng 30/30 (out 8); grb 2/2 (out 2); hdc 0/0 (out 0); hed 11/11 (out 0); sp 3/3 (out 0); tyr 36/36 (out 19) |
| lexus | 10 | dmg 76/107 (out 50); eng 30/35 (out 15); grb 2/2 (out 1); hdc 228/322 (out 109); hed 11/11 (out 0); sp 3/3 (out 0); tyr 31/38 (out 11) |
| nsr | 27 | dmg 76/98 (out 46); eng 23/23 (out 11); grb 2/2 (out 1); hdc 192/233 (out 107); hed 11/11 (out 8); sp 3/3 (out 0); tyr 33/41 (out 18) |
| nt2003 | 210 | dmg 62/62 (out 31); eng 20/21 (out 13); grb 2/2 (out 2); hdc 167/189 (out 102); hed 0/0 (out 0); sp 3/3 (out 0); tyr 23/29 (out 15) |
| nt2004 | 1 | dmg 0/0 (out 0); eng 0/0 (out 0); grb 0/0 (out 0); hdc 0/0 (out 0); hed 0/0 (out 0); sp 3/3 (out 0); tyr 0/0 (out 0) |
| race07 | 537 | dmg 73/98 (out 17); eng 30/30 (out 28); grb 2/2 (out 2); hdc 0/0 (out 0); hed 11/11 (out 0); sp 3/3 (out 0); tyr 36/38 (out 28) |
| raceroom | 20 | dmg 73/98 (out 17); eng 30/30 (out 20); grb 2/2 (out 2); hdc 0/0 (out 0); hed 11/11 (out 0); sp 3/3 (out 0); tyr 36/36 (out 23) |
| raceroom2 | 39 | dmg 73/98 (out 17); eng 30/30 (out 23); grb 2/2 (out 2); hdc 0/0 (out 0); hed 11/11 (out 0); sp 3/3 (out 0); tyr 36/36 (out 28) |
| rf1 | 138 | dmg 76/107 (out 50); eng 30/66 (out 27); grb 2/2 (out 2); hdc 233/396 (out 203); hed 11/11 (out 4); sp 3/3 (out 0); tyr 33/42 (out 24) |
| sce | 171 | dmg 76/129 (out 61); eng 30/38 (out 25); grb 2/2 (out 2); hdc 222/389 (out 177); hed 11/11 (out 5); sp 3/3 (out 0); tyr 31/40 (out 24) |
| superleague | 17 | dmg 76/107 (out 51); eng 30/42 (out 22); grb 2/2 (out 1); hdc 229/364 (out 138); hed 11/11 (out 4); sp 3/3 (out 0); tyr 31/40 (out 22) |
| tc2000 | 23 | dmg 76/107 (out 49); eng 28/32 (out 14); grb 2/2 (out 1); hdc 221/280 (out 78); hed 11/11 (out 0); sp 3/3 (out 0); tyr 31/39 (out 16) |
| toprace | 17 | dmg 76/107 (out 49); eng 30/32 (out 20); grb 2/2 (out 2); hdc 227/312 (out 121); hed 11/11 (out 0); sp 3/3 (out 0); tyr 32/40 (out 17) |
| volvo | 45 | dmg 73/78 (out 14); eng 29/29 (out 2); grb 2/2 (out 1); hdc 0/0 (out 0); hed 11/11 (out 0); sp 3/3 (out 0); tyr 36/38 (out 19) |

## Explicit evidence-backed mappings

| Category | Key | Conversion |
|---|---|---|
| dmg | aerodiv | `0.0000050` → `1.25e-5` (`gtl_to_gtr2.GTR2_DMG_CONSTANTS`) |
| dmg | aeromin | `2750.0` → `1100.0` (`gtl_to_gtr2.GTR2_DMG_CONSTANTS`) |
| dmg | frontwingcollparams | `(1750.0, 550.0, 1.00)` → `(10000.0, 2400.0, 1.00)` (`gtl_to_gtr2.GTR2_DMG_CONSTANTS`) |
| dmg | part0collparams | `(1750.0, 550.0, 1.00)` → `(7200.0, 1000.0, 0.80)` (`gtl_to_gtr2.GTR2_DMG_CONSTANTS`) |
| dmg | part2collparams | `(1750.0, 550.0, 1.00)` → `(7200.0, 1000.0, 0.80)` (`gtl_to_gtr2.GTR2_DMG_CONSTANTS`) |
| dmg | rearwingcollparams | `(1750.0, 550.0, 1.00)` → `(7500.0, 2000.0, 1.00)` (`gtl_to_gtr2.GTR2_DMG_CONSTANTS`) |
| dmg | wallskidthresh | `1500.0` → `2500.0` (`gtl_to_gtr2.GTR2_DMG_CONSTANTS`) |
| dmg | wheel0collparams | `(11150.0, 110.0, 1.00)` → `(11250.0, 110.0, 1.00)` (`gtl_to_gtr2.GTR2_DMG_CONSTANTS`) |
| dmg | wheel1collparams | `(11150.0, 110.0, 1.00)` → `(11250.0, 110.0, 1.00)` (`gtl_to_gtr2.GTR2_DMG_CONSTANTS`) |
| dmg | wheeldetach | `20000.0` → `18000.0` (`gtl_to_gtr2.GTR2_DMG_CONSTANTS`) |

## Documented key/unit compatibility matrix

| Category | Key | Unit / meaning | Doc | Source range | Target range | Classification |
|---|---|---|---|---|---|---|
| eng | engineinertia | kg*m^2 rotational inertia; rotational inertia of engine components | Engine File (INI, ENG).md:94 | [0.0008, 2.0] | [0.155, 0.31] | safe_direct_transfer_range_review |
| eng | fuelconsumption | litres/radian (throttle * rad/s -> litres/s); affected by throttle position and engine speed | Engine File (INI, ENG).md:78 | [2.98576136277996e-06, 0.000219244054259244] | [3.35e-05, 7.8e-05] | safe_direct_transfer_range_review |
| eng | fuelestimate | dimensionless lap-estimate factor; fudge factor for differences between vehicle types (used for lap estimates and AI pit scheduling) | Engine File (INI, ENG).md:91 | [0.28, 2.28] | [0.63, 1.2] | safe_direct_transfer_range_review |
| eng | idlerpmlogic | rpm range; attempt to maintain idle speed between these RPMs | Engine File (INI, ENG).md:100 | [576.0, 4400.0] | [1050.0, 2250.0] | safe_direct_transfer_range_review |
| eng | idlethrottle | throttle multiplier; throttle multiplier to help maintain idle speed | Engine File (INI, ENG).md:97 | [0.01, 1.0] | [1.0, 1.0] | safe_direct_transfer_range_review |
| eng | launchefficiency | 0..1 efficiency; efficiency (0.0-1.0) of launch control, or 0.0 if N/A | Engine File (INI, ENG).md:103 | [0.0, 1.075] | [0.0, 0.969] | safe_direct_transfer_range_review |
| eng | launchrpmlogic | rpm range; holds RPM in this range before launch (used for AI even if launch control is N/A!) | Engine File (INI, ENG).md:104 | [1400.0, 17500.0] | [4000.0, 6464.0] | safe_direct_transfer_range_review |
| eng | launchvariables | RPM/Nm/litres (see doc comment); level of traction control used (0-3) and whether auto-upshifting is enabled (add 4); default=7 | Engine File (INI, ENG).md:105 | [0.0, 5.0] | - | unsupported_or_unmapped |
| eng | revlimitrange | rpm range/step | Engine File (INI, ENG).md:110 | [0.0, 19000.0] | [0.0, 8750.0] | safe_direct_transfer_range_review |
| eng | revlimitsetting | rpm step index; Defines the rpm at which the rev limiter cuts in and the aim point for max revs for auto-upshifting. | Engine File (INI, ENG).md:111 | [0.0, 15.0] | [0.0, 2.0] | safe_direct_transfer_range_review |
| eng | rpmtorque | rpm, Nm closed-throttle back-torque, Nm full-throttle torque; rpm, closed-throttle back-torque (Nm), full-throttle torque (Nm) | Engine File (INI, ENG).md:22 | [-2600.0, 23000.0] | [-565.0, 11000.0] | safe_direct_transfer_range_review |
| hdc | abs | SI units (kg, m, kPa, N); angles degrees; engine RPM; levels of aids. First value is typically | HDV File.md:288 | [0.0, 0.02] | - | unsupported_or_unmapped |
| hdc | abs4wheel | SI units (kg, m, kPa, N); angles degrees; engine RPM; 0 = old-style single brake pulse, 1 = more effective 4-wheel ABS | HDV File.md:733 | [0.0, 1.0] | [1.0, 1.0] | safe_direct_transfer_range_review |
| hdc | absgrip | SI units (kg, m, kPa, N); angles degrees; engine RPM; Grip multiplied by 1st number and added to 2nd | HDV File.md:736 | [-0.15, 3.0] | [0.2, 1.0] | safe_direct_transfer_range_review |
| hdc | abslevel | SI units (kg, m, kPa, N); angles degrees; engine RPM; Effect of grip on brakes for low ABS and high ABS | HDV File.md:737 | [0.2, 1.0] | [0.3, 0.9] | safe_direct_transfer_range_review |
| hdc | adjustsusprates | SI units (kg, m, kPa, N); angles degrees; engine RPM; Adjust suspension rates due to motion ratio (0 = direct measure of spring/damper rates, 1 = wheel rates) | HDV File.md:554 | [0.0, 1.0] | [1.0, 1.0] | safe_direct_transfer_range_review |
| hdc | aiaimspeedsperwp | speeds (simulation units) for waypoint spacing (~5m); Speeds at which to look ahead X waypoints (spaced roughly 5 meters apart). | HDV File.md:166 | [12.0, 220.0] | - | unsupported_or_unmapped |
| hdc | aicornerreductionbase | SI units (kg, m, kPa, N); angles degrees; engine RPM; (pointspeed/this number)= % deceleration we can expect through a point | HDV File.md:170 | [1.0, 180.0] | - | unsupported_or_unmapped |
| hdc | aidamperfast | SI units (kg, m, kPa, N); angles degrees; engine RPM; Contribution of average fast damper into simple AI damper | HDV File.md:180 | [0.0, 1.2] | [0.4, 1.2] | safe_direct_transfer_range_review |
| hdc | aidamperslow | SI units (kg, m, kPa, N); angles degrees; engine RPM; Contribution of average slow damper into simple AI damper | HDV File.md:179 | [0.4, 1.0] | [0.4, 1.2] | safe_direct_transfer |
| hdc | aidownforcebias | SI units (kg, m, kPa, N); angles degrees; engine RPM; Bias between setup and hard-coded value (0.0-1.0) | HDV File.md:182 | [-0.5, 0.875] | [0.0, 0.5] | safe_direct_transfer_range_review |
| hdc | aidownforcezarm | SI units (kg, m, kPa, N); angles degrees; engine RPM; Hard-coded center-of-pressure offset from vehicle CG | HDV File.md:181 | [0.0, 0.5] | [0.15, 0.15] | safe_direct_transfer_range_review |
| hdc | aievensuspension | SI units (kg, m, kPa, N); angles degrees; engine RPM; Averages out spring and damper rates to improve stability (0.0 - 1.0) | HDV File.md:177 | [0.0, 1.0] | [0.0, 0.0] | safe_direct_transfer_range_review |
| hdc | aifuelmult | SI units (kg, m, kPa, N); angles degrees; engine RPM; PLR file override for AI fuel usage - only positive value will override, see PLR for default | HDV File.md:186 | [-1.0, 1.0] | - | unsupported_or_unmapped |
| hdc | aiminpassespertick | SI units (kg, m, kPa, N); angles degrees; engine RPM; Minimum passes per tick (can use more accurate spring/damper/torque values, but takes more CPU) | HDV File.md:173 | [2.0, 30.0] | [2.0, 2.0] | safe_direct_transfer_range_review |
| hdc | aiperfusage | SI units (kg, m, kPa, N); angles degrees; engine RPM; PLR file overrides for (brake power usage, brake grip usage, corner grip usage) used by AI to estimate per | HDV File.md:187 | [-1.0, 1.02] | - | unsupported_or_unmapped |
| hdc | airotationthreshold | SI units (kg, m, kPa, N); angles degrees; engine RPM; Rotation threshold (rads/sec) to temporarily increment passes per tick | HDV File.md:174 | [0.08, 1.0] | [0.12, 0.12] | safe_direct_transfer_range_review |
| hdc | aislipreaction | SI units (kg, m, kPa, N); angles degrees; engine RPM; prediction factor for front wheel grip loss (higher numbers increase sensitivity), how quickly AI increase | HDV File.md:169 | [0.1, 750.0] | - | unsupported_or_unmapped |
| hdc | aispringrate | SI units (kg, m, kPa, N); angles degrees; engine RPM; Spring rate adjustment for AI physics | HDV File.md:178 | [0.4, 1.0] | [0.9, 1.0] | safe_direct_transfer_range_review |
| hdc | aitableparams | SI units (kg, m, kPa, N); angles degrees; engine RPM; PLR file overrides for (max load, min radius) used when computing performance estimate tables - only posit | HDV File.md:188 | [-1.0, 40000.0] | - | unsupported_or_unmapped |
| hdc | aitorquestab | SI units (kg, m, kPa, N); angles degrees; engine RPM; Torque adjustment to keep AI stable | HDV File.md:183 | [0.25, 2.0] | [1.25, 1.25] | safe_direct_transfer_range_review |
| hdc | alignwheels | SI units (kg, m, kPa, N); angles degrees; engine RPM; Correct for minor graphical offsets | HDV File.md:563 | [0.0, 1.0] | [1.0, 1.0] | safe_direct_transfer_range_review |
| hdc | allowfinaldrivechanges | SI units (kg, m, kPa, N); angles degrees; engine RPM; Whether to allow final drive ratio changes | HDV File.md:781 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | allowgearingchanges | SI units (kg, m, kPa, N); angles degrees; engine RPM; Whether to allow gear ratio changes | HDV File.md:778 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | allowmanualoverride | SI units (kg, m, kPa, N); angles degrees; engine RPM; Whether to allow manual shift overrides when using auto shifting | HDV File.md:762 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | allownoantisway | SI units (kg, m, kPa, N); angles degrees; engine RPM; Whether first setting gets overridden to mean no antisway bar | HDV File.md:582 | [0.0, 1.0] | [1.0, 1.0] | safe_direct_transfer_range_review |
| hdc | alltires | SI units (kg, m, kPa, N); angles degrees; engine RPM; Option for changing all tires (all other tire choices should be 0); default=0 | HDV File.md:221 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | applyslowtofastdampers | SI units (kg, m, kPa, N); angles degrees; engine RPM; Whether to apply slow damper settings to fast damper settings | HDV File.md:548 | [0.0, 1.0] | [0.0, 0.0] | safe_direct_transfer_range_review |
| hdc | autoblip | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:298 | [0.0, 0.025] | - | unsupported_or_unmapped |
| hdc | autodownshiftgripthresh | SI units (kg, m, kPa, N); angles degrees; engine RPM; Auto downshift waits until all driven wheels have this much grip (reasonable range: 0.4-0.9) | HDV File.md:726 | [0.1, 0.67] | [0.63, 0.63] | safe_direct_transfer_range_review |
| hdc | autolift | SI units (kg, m, kPa, N); angles degrees; engine RPM; the fuel tank. Do not use negative values. | HDV File.md:297 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | autopit | SI units (kg, m, kPa, N); angles degrees; engine RPM; mass, and are modeled as extra weight in | HDV File.md:296 | [0.0, 0.005] | - | unsupported_or_unmapped |
| hdc | autoshift | SI units (kg, m, kPa, N); angles degrees; engine RPM; Penalties should only be applied to | HDV File.md:290 | [0.0, 4.0] | - | unsupported_or_unmapped |
| hdc | autoupshiftgripthresh | SI units (kg, m, kPa, N); angles degrees; engine RPM; Auto upshift waits until all driven wheels have this much grip (reasonable range: 0.4-0.9) | HDV File.md:725 | [0.2, 0.7] | [0.63, 0.63] | safe_direct_transfer_range_review |
| hdc | basedropoff | SI units (kg, m, kPa, N); angles degrees; engine RPM; RFM Drafting override: Higher number - more drafting effect (default=0.185) | HDV File.md:475 | [0.05, 0.185] | - | unsupported_or_unmapped |
| hdc | bodyaft | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero forces from moving rearwards | HDV File.md:454 | [-2.0, 1.25] | [-0.8, 0.5] | safe_direct_transfer_range_review |
| hdc | bodycenter | SI units (kg, m, kPa, N); angles degrees; engine RPM; Center of body aero forces (offset from center of rear axle at ref plane) | HDV File.md:459 | [-3.6, 0.95] | [-2.3, 0.5] | safe_direct_transfer_range_review |
| hdc | bodydown | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero forces from moving down | HDV File.md:453 | [-0.1, 6.0] | [0.0, 1.1] | safe_direct_transfer_range_review |
| hdc | bodydraftliftmult | SI units (kg, m, kPa, N); angles degrees; engine RPM; Effect of draft on body's lift response | HDV File.md:441 | [1.0, 2.0] | - | unsupported_or_unmapped |
| hdc | bodydragbase | SI units (kg, m, kPa, N); angles degrees; engine RPM; Base drag | HDV File.md:430 | [0.1351, 1.5] | [0.25, 0.34] | safe_direct_transfer_range_review |
| hdc | bodydragheightavg | SI units (kg, m, kPa, N); angles degrees; engine RPM; Drag increase with average ride height | HDV File.md:431 | [0.0, 1.25] | [0.22, 0.22] | safe_direct_transfer_range_review |
| hdc | bodydragheightdiff | SI units (kg, m, kPa, N); angles degrees; engine RPM; Drag increase with front/rear ride height difference | HDV File.md:432 | [-0.1, 1.05] | [0.47, 0.9] | safe_direct_transfer_range_review |
| hdc | bodyfore | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero forces from moving forwards (lift value important, but drag overwritten) | HDV File.md:455 | [-0.5616, 1.127] | [-0.247, 0.435] | safe_direct_transfer_range_review |
| hdc | bodyleft | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero forces from moving left | HDV File.md:450 | [-2.5, 0.3] | [-0.66, 0.0] | safe_direct_transfer_range_review |
| hdc | bodymaxheight | SI units (kg, m, kPa, N); angles degrees; engine RPM; Maximum ride height that affects drag/lift | HDV File.md:433 | [0.075, 0.4] | [0.2, 0.2] | safe_direct_transfer_range_review |
| hdc | bodyright | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero forces from moving right | HDV File.md:451 | [0.0, 2.5] | [0.0, 0.66] | safe_direct_transfer_range_review |
| hdc | bodyrot | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero torque from rotating | HDV File.md:458 | [0.0, 300.0] | [4.0, 10.25] | safe_direct_transfer_range_review |
| hdc | bodyup | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero forces from moving up | HDV File.md:452 | [-6.0, 4.0] | [-1.1, 0.0] | safe_direct_transfer_range_review |
| hdc | brakecooling | SI units (kg, m, kPa, N); angles degrees; engine RPM; Minimum brake cooling rate (base and per unit velocity) (at max disc thickness) | HDV File.md:960 | [2.68e-05, 0.03765] | [2.68e-05, 0.0191] | safe_direct_transfer_range_review |
| hdc | brakediscinertia | SI units (kg, m, kPa, N); angles degrees; engine RPM; Inertia per meter of thickness | HDV File.md:940 | [0.0, 6.88044] | [0.001, 1.25] | safe_direct_transfer_range_review |
| hdc | brakediscrange | SI units (kg, m, kPa, N); angles degrees; engine RPM; Disc thickness | HDV File.md:936 | [0.0, 3.0] | [0.0, 0.035] | safe_direct_transfer_range_review |
| hdc | brakediscsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:937 | [0.0, 2.0] | [0.0, 0.0] | safe_direct_transfer_range_review |
| hdc | brakeductcooling | SI units (kg, m, kPa, N); angles degrees; engine RPM; Brake cooling rate per brake duct setting (at max disc thickness) | HDV File.md:961 | [0.0, 0.0002] | [0.00012, 0.0002] | safe_direct_transfer_range_review |
| hdc | brakeductdrag | SI units (kg, m, kPa, N); angles degrees; engine RPM; Effect of brake duct setting on drag | HDV File.md:471 | [0.0, 0.008] | [0.0, 0.003] | safe_direct_transfer_range_review |
| hdc | brakeductlift | SI units (kg, m, kPa, N); angles degrees; engine RPM; Effect of brake duct setting on lift | HDV File.md:472 | [0.0, 0.021] | [0.0, 0.00425] | safe_direct_transfer_range_review |
| hdc | brakeductrange | SI units (kg, m, kPa, N); angles degrees; engine RPM; Brake duct range | HDV File.md:469 | [0.0, 15.0] | [0.0, 7.0] | safe_direct_transfer_range_review |
| hdc | brakeductsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Brake duct setting | HDV File.md:470 | [0.0, 11.0] | [2.0, 3.0] | safe_direct_transfer_range_review |
| hdc | brakefaderange | degrees C; Temperature outside of optimum that brake grip drops to half (too hot or too cold) | HDV File.md:943 | [400.0, 1100.0] | [450.0, 500.0] | safe_direct_transfer_range_review |
| hdc | brakefailure | SI units (kg, m, kPa, N); angles degrees; engine RPM; Average and variation in disc thickness at failure | HDV File.md:951 | [0.0, 0.02] | [0.00072, 0.0133] | safe_direct_transfer_range_review |
| hdc | brakeheating | SI units (kg, m, kPa, N); angles degrees; engine RPM; Heat added linearly with brake torque times wheel speed (at max disc thickness) | HDV File.md:959 | [0.00015, 0.0072] | [0.00045, 0.0006] | safe_direct_transfer_range_review |
| hdc | brakeoptimumtemp | degrees C; Optimum brake temperature in Celsius (peak brake grip) | HDV File.md:942 | [250.0, 550.0] | [450.0, 500.0] | safe_direct_transfer_range_review |
| hdc | brakepadrange | SI units (kg, m, kPa, N); angles degrees; engine RPM; Pad type (not implemented) | HDV File.md:938 | [0.0, 5.0] | [0.0, 5.0] | safe_direct_transfer |
| hdc | brakepadsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:939 | [0.0, 2.0] | [2.0, 2.0] | safe_direct_transfer_range_review |
| hdc | brakepressurerange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:705 | [0.0, 61.0] | [0.0, 21.0] | safe_direct_transfer_range_review |
| hdc | brakepressuresetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Defines the brake pressure as a percentage of the brake torque defined in the [FRONTLEFT] and so on sectio | HDV File.md:706 | [0.0, 45.0] | [10.0, 20.0] | safe_direct_transfer_range_review |
| hdc | braketorque | SI units (kg, m, kPa, N); angles degrees; engine RPM; Maximum brake torque at zero wear and optimum temp | HDV File.md:954 | [0.0, 11500.0] | [2308.0, 4000.0] | safe_direct_transfer_range_review |
| hdc | brakewearrate | meters/second at optimum temperature; Meters of wear per second at optimum temperature | HDV File.md:950 | [0.0, 5.85e-11] | [1.215e-11, 1.215e-11] | safe_direct_transfer |
| hdc | braking | SI units (kg, m, kPa, N); angles degrees; engine RPM; allowed to run with. Penalties should | HDV File.md:292 | [0.0, 0.02] | - | unsupported_or_unmapped |
| hdc | bumpstage2 | SI units (kg, m, kPa, N); angles degrees; engine RPM; Speed where damper bump moves from slow to fast | HDV File.md:866 | [0.05, 4.0] | [0.09, 0.1] | safe_direct_transfer_range_review |
| hdc | bumpstopdamper | SI units (kg, m, kPa, N); angles degrees; engine RPM; Initial damping rate of bumpstop | HDV File.md:862 | [0.0, 10000.0] | [1050.0, 2000.0] | safe_direct_transfer_range_review |
| hdc | bumpstoprisingdamper | SI units (kg, m, kPa, N); angles degrees; engine RPM; Rising damper rate of bumpstop (multiplied by deflection squared) | HDV File.md:863 | [0.0, 9000000.0] | [21900000.0, 21900000.0] | safe_direct_transfer_range_review |
| hdc | bumpstoprisingspring | SI units (kg, m, kPa, N); angles degrees; engine RPM; Rising spring rate of bumpstop (multiplied by deflection squared) | HDV File.md:861 | [0.0, 120000000.0] | [1250000000.0, 1250000000.0] | safe_direct_transfer_range_review |
| hdc | bumpstopspring | SI units (kg, m, kPa, N); angles degrees; engine RPM; Initial spring rate of bumpstop | HDV File.md:860 | [0.0, 320000.0] | [125000.0, 250000.0] | safe_direct_transfer_range_review |
| hdc | bumptravel | SI units (kg, m, kPa, N); angles degrees; engine RPM; Travel to bumpstop with zero packers and zero ride height (5mm compression) | HDV File.md:835 | [-0.12, 0.07] | [-0.05, -0.02] | safe_direct_transfer_range_review |
| hdc | camberrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:892 | [-8.0, 161.0] | [-6.0, 81.0] | safe_direct_transfer_range_review |
| hdc | cambersetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Camber range and setting. Relates to the limits and factors set by CamberLatLong in the tbc file. | HDV File.md:893 | [0.0, 140.0] | [8.0, 42.0] | safe_direct_transfer_range_review |
| hdc | centerwheelsonbodyx | SI units (kg, m, kPa, N); angles degrees; engine RPM; Correct for minor unintentional graphical offsets | HDV File.md:566 | [0.0, 0.0] | - | unsupported_or_unmapped |
| hdc | cgheight | m above reference plane; Height of body mass (excluding fuel) above reference plane | HDV File.md:104 | [0.158, 0.8] | [0.225, 0.285] | safe_direct_transfer_range_review |
| hdc | cgoffsetx | SI units (kg, m, kPa, N); angles degrees; engine RPM; X-offset from graphical center to physical center (NOT IMPLEMENTED) | HDV File.md:876 | [-0.03, 0.03] | [-0.03, 0.0] | safe_direct_transfer_range_review |
| hdc | cgrearrange | fraction/step range of weight on rear tires; Fraction of weight on rear tires | HDV File.md:111 | [-1.0, 61.0] | [0.0, 0.6] | safe_direct_transfer_range_review |
| hdc | cgrearsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Defines the value for the longitudinal position of the CoG by calculating the proportion of the weight on  | HDV File.md:112 | [0.0, 30.0] | [0.0, 0.0] | safe_direct_transfer_range_review |
| hdc | cgrightrange | fraction/step range of weight on left tires; Fraction of weight on left tires | HDV File.md:107 | [-1.0, 47.0] | [0.0, 1.0] | safe_direct_transfer_range_review |
| hdc | cgrightsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Defines the value for the lateral position of the CoG by calculating the proportion on the Left Hand Side, | HDV File.md:108 | [0.0, 15.0] | [0.0, 0.0] | safe_direct_transfer_range_review |
| hdc | clutchengagerate | SI units (kg, m, kPa, N); angles degrees; engine RPM; How fast to engage clutch | HDV File.md:751 | [0.4, 3.0] | [0.8, 0.8] | safe_direct_transfer_range_review |
| hdc | clutchfriction | SI units (kg, m, kPa, N); angles degrees; engine RPM; Friction torque of parts between clutch and transmission when in gear (automatically reduced in neutral)Ba | HDV File.md:761 | [0.1, 25.0] | [10.0, 30.0] | safe_direct_transfer_range_review |
| hdc | clutchinertia | SI units (kg, m, kPa, N); angles degrees; engine RPM; Inertia of parts between clutch and transmission | HDV File.md:754 | [0.0005, 0.5] | [0.0111, 0.0148] | safe_direct_transfer_range_review |
| hdc | clutchtorque | SI units (kg, m, kPa, N); angles degrees; engine RPM; Maximum torque that can be transferred through clutch | HDV File.md:757 | [24.4, 4440.0] | [400.0, 1400.0] | safe_direct_transfer_range_review |
| hdc | clutchwear | SI units (kg, m, kPa, N); angles degrees; engine RPM; Unimplemented | HDV File.md:760 | [0.0, 0.0] | [0.0, 0.0] | safe_direct_transfer |
| hdc | coast4wdeffect | SI units (kg, m, kPa, N); angles degrees; engine RPM; and then the rear diff. Sorry, no | HDV File.md:824 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | compoundrestrictions | SI units (kg, m, kPa, N); angles degrees; engine RPM; Whether tire compounds have restrictions: 0=unrestricted 1=one dry compound from qualifying on, 2=front/re | HDV File.md:255 | [0.0, 3.0] | - | unsupported_or_unmapped |
| hdc | correctedinnersuspheight | SI units (kg, m, kPa, N); angles degrees; engine RPM; Instead of moving inner susp height relative with ride height, use this offset (set to -1 for original beh | HDV File.md:536 | [-1.0, 0.254] | [0.225, 0.25] | safe_direct_transfer_range_review |
| hdc | damage | SI units (kg, m, kPa, N); angles degrees; engine RPM; Number of options to fix damage (0=none, 1=bodywork, 2=bodywork+suspension); default=1 | HDV File.md:247 | [1.0, 2.0] | - | unsupported_or_unmapped |
| hdc | damagedtiresonly | SI units (kg, m, kPa, N); angles degrees; engine RPM; Tire change restrictions: 0=any tire can be changed 1=only damaged tires can be changed; default=0 | HDV File.md:253 | [0.0, 0.0] | - | unsupported_or_unmapped |
| hdc | damagefile | damage config file name; .ini file to find physical and graphical damage info | HDV File.md:101 | - | - | safe_direct_transfer |
| hdc | damagetime | SI units (kg, m, kPa, N); angles degrees; engine RPM; Time to fix aero damage, random delay, fix suspension including broken off wheels, concurrent damage fixin | HDV File.md:281 | [0.0, 720.0] | - | unsupported_or_unmapped |
| hdc | dampermult | SI units (kg, m, kPa, N); angles degrees; engine RPM; Take into account suspension motion if damper is not attached to spindle (affects physics but not garage d | HDV File.md:923 | [0.473336426586881, 2.148] | [0.49, 1.0] | safe_direct_transfer_range_review |
| hdc | diffcoastrange | SI units (kg, m, kPa, N); angles degrees; engine RPM; Fraction of coast-side input torque transferred through diff | HDV File.md:810 | [0.0, 101.0] | [0.0, 21.0] | safe_direct_transfer_range_review |
| hdc | diffcoastsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; (not implemented for four-wheel drive) | HDV File.md:811 | [0.0, 50.0] | [0.0, 16.0] | safe_direct_transfer_range_review |
| hdc | diffpowerrange | SI units (kg, m, kPa, N); angles degrees; engine RPM; Fraction of power-side input torque transferred through diff | HDV File.md:806 | [0.0, 101.0] | [0.0, 21.0] | safe_direct_transfer_range_review |
| hdc | diffpowersetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; (not implemented for four-wheel drive) | HDV File.md:807 | [0.0, 45.0] | [0.0, 12.0] | safe_direct_transfer_range_review |
| hdc | diffpreloadrange | SI units (kg, m, kPa, N); angles degrees; engine RPM; Preload torque that must be overcome to have wheelspeed difference | HDV File.md:814 | [0.0, 100000.0] | [0.0, 80.0] | safe_direct_transfer_range_review |
| hdc | diffpreloadsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; (not implemented for four-wheel drive) | HDV File.md:815 | [-100000.0, 124.0] | [0.0, 4.0] | safe_direct_transfer_range_review |
| hdc | diffpumprange | SI units (kg, m, kPa, N); angles degrees; engine RPM; Differential acting on all driven wheels | HDV File.md:797 | [0.0, 101.0] | [0.0, 0.05] | safe_direct_transfer_range_review |
| hdc | diffpumpsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; DiffPump torque and setting defines the rate at which torque transmitted between wheels by the differentia | HDV File.md:798 | [0.0, 100.0] | [0.0, 0.0] | safe_direct_transfer_range_review |
| hdc | diffpumptorque | SI units (kg, m, kPa, N); angles degrees; engine RPM; At 100% pump diff setting, this value is the amount of torque redirected per wheelspeed difference between | HDV File.md:796 | [0.0, 650.0] | [0.0, 0.0] | safe_direct_transfer_range_review |
| hdc | diffuserbase | SI units (kg, m, kPa, N); angles degrees; engine RPM; Base lift and 1st/2nd order with rear ride height | HDV File.md:493 | [-25.0, 226.757369614512] | [-5.825, 107.5] | safe_direct_transfer_range_review |
| hdc | diffusercenter | SI units (kg, m, kPa, N); angles degrees; engine RPM; Center of diffuser forces (offset from center of rear axle at ref plane) | HDV File.md:524 | [-2.1, 0.54] | [-1.6, 0.1] | safe_direct_transfer_range_review |
| hdc | diffuserdraftliftmult | SI units (kg, m, kPa, N); angles degrees; engine RPM; Effect of draft on diffuser's lift response | HDV File.md:511 | [0.15, 1.5] | - | unsupported_or_unmapped |
| hdc | diffuserfrontheight | SI units (kg, m, kPa, N); angles degrees; engine RPM; 1st order with front ride height | HDV File.md:494 | [0.0, 20.0] | [0.0, 0.0] | safe_direct_transfer_range_review |
| hdc | diffuserlimits | SI units (kg, m, kPa, N); angles degrees; engine RPM; Min ride height before stalling begins (0.0=disabled), max rear ride height for computations, max rake dif | HDV File.md:503 | [0.0, 0.3] | [0.01, 0.75] | safe_direct_transfer_range_review |
| hdc | diffuserpeakyaw | SI units (kg, m, kPa, N); angles degrees; engine RPM; Angle of peak, multiplier at peak | HDV File.md:519 | [0.0, 8.0] | - | unsupported_or_unmapped |
| hdc | diffuserrake | SI units (kg, m, kPa, N); angles degrees; engine RPM; Optimum rake (rear - front ride height), 1st order with current difference from opt, 2nd order | HDV File.md:498 | [-20.0, 450.0] | [-10.0, 300.0] | safe_direct_transfer_range_review |
| hdc | diffusersideways | SI units (kg, m, kPa, N); angles degrees; engine RPM; Dropoff with yaw (0.0 = none, 1.0 = max) | HDV File.md:516 | [0.0, 0.8] | [0.3, 0.3] | safe_direct_transfer_range_review |
| hdc | diffuserstall | SI units (kg, m, kPa, N); angles degrees; engine RPM; Function to compute stall ride height (0.0=minimum, 1.0=average), downforce lost when bottoming out (0.0=n | HDV File.md:506 | [-0.425, 1.0] | [0.0, 1.0] | safe_direct_transfer_range_review |
| hdc | downshiftalgorithm | SI units (kg, m, kPa, N); angles degrees; engine RPM; High gear downshift point, low gear downshift point, oval adjustment | HDV File.md:722 | [0.0, 0.96] | [0.6, 0.9] | safe_direct_transfer_range_review |
| hdc | downshiftblipthrottle | SI units (kg, m, kPa, N); angles degrees; engine RPM; Amount of throttle used to blip if controlled by game (instead of player) | HDV File.md:771 | [0.0, 1.0] | [0.5, 0.5] | safe_direct_transfer_range_review |
| hdc | downshiftclutchtime | SI units (kg, m, kPa, N); angles degrees; engine RPM; Time to ease auto-clutch in AFTER downshift (used to be SemiAutoClutchTime) | HDV File.md:770 | [0.0, 1.0] | [0.2, 0.25] | safe_direct_transfer_range_review |
| hdc | downshiftdelay | SI units (kg, m, kPa, N); angles degrees; engine RPM; Delay in selecting lower gear (low for semi-automatic, higher for manual) | HDV File.md:769 | [0.0, 0.25] | [0.1, 0.2] | safe_direct_transfer_range_review |
| hdc | draftbalancemult | SI units (kg, m, kPa, N); angles degrees; engine RPM; Effect of draft on aerodynamic downforce balance of car (bigger numbers exaggerate the effect) | HDV File.md:440 | [0.67, 1.2] | - | unsupported_or_unmapped |
| hdc | driver | SI units (kg, m, kPa, N); angles degrees; engine RPM; Driver change; default=1 | HDV File.md:235 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | drivertime | SI units (kg, m, kPa, N); angles degrees; engine RPM; Time to change driver, random delay, extra delay if vehicle is damaged, concurrent driver changes (0.0=sep | HDV File.md:269 | [0.0, 40.0] | - | unsupported_or_unmapped |
| hdc | engineinertia | kg*m^2 rotational inertia; rotational inertia of engine components | Engine File (INI, ENG).md:94 | [0.105, 0.205] | - | unsupported_or_unmapped |
| hdc | fastbumprange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:928 | [-1250.0, 11904.7619047619] | [11.0, 2000.0] | safe_direct_transfer_range_review |
| hdc | fastbumpsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:929 | [0.0, 18.0] | [0.0, 5.0] | safe_direct_transfer_range_review |
| hdc | fastreboundrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:932 | [-1250.0, 10952.380952381] | [11.0, 4000.0] | safe_direct_transfer_range_review |
| hdc | fastreboundsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Full set of four ranges and settings for the front left shocks (dampers). Denominated in Newtons per metre | HDV File.md:933 | [0.0, 12.0] | [3.0, 10.0] | safe_direct_transfer_range_review |
| hdc | feelerbottom | SI units (kg, m, kPa, N); angles degrees; engine RPM; Bottom feeler | HDV File.md:208 | [-0.25, 0.95] | - | unsupported_or_unmapped |
| hdc | feelerflags | SI units (kg, m, kPa, N); angles degrees; engine RPM; How collision feelers are generated (add): 1=box influence 2=reduce wall-jumping 4=allow adjustment hack 8 | HDV File.md:191 | [0.0, 15.0] | [0.0, 1.0] | safe_direct_transfer_range_review |
| hdc | feelerfront | SI units (kg, m, kPa, N); angles degrees; engine RPM; Front side collision feeler | HDV File.md:200 | [-2.754, 1.0] | - | unsupported_or_unmapped |
| hdc | feelerfrontleft | SI units (kg, m, kPa, N); angles degrees; engine RPM; Front-left corner collision feeler | HDV File.md:196 | [-2.419, 0.98] | - | unsupported_or_unmapped |
| hdc | feelerfrontright | SI units (kg, m, kPa, N); angles degrees; engine RPM; Front-right corner collision feeler | HDV File.md:197 | [-2.419, 0.95] | - | unsupported_or_unmapped |
| hdc | feelerleft | SI units (kg, m, kPa, N); angles degrees; engine RPM; Left side collision feeler | HDV File.md:203 | [-0.25, 1.06] | - | unsupported_or_unmapped |
| hdc | feeleroffset | SI units (kg, m, kPa, N); angles degrees; engine RPM; Offset from cg to use when generating feelers | HDV File.md:194 | [-0.3329559, 0.262636] | - | unsupported_or_unmapped |
| hdc | feelerrear | SI units (kg, m, kPa, N); angles degrees; engine RPM; Rear side collision feeler | HDV File.md:201 | [0.0, 2.66] | - | unsupported_or_unmapped |
| hdc | feelerrearleft | SI units (kg, m, kPa, N); angles degrees; engine RPM; Rear-left corner collision feeler | HDV File.md:198 | [0.0, 2.635] | - | unsupported_or_unmapped |
| hdc | feelerrearright | SI units (kg, m, kPa, N); angles degrees; engine RPM; Rear-right corner collision feeler | HDV File.md:199 | [-0.979, 2.635] | - | unsupported_or_unmapped |
| hdc | feelerright | SI units (kg, m, kPa, N); angles degrees; engine RPM; Right side collision feeler | HDV File.md:202 | [-0.993, 1.06] | - | unsupported_or_unmapped |
| hdc | feelersatcgheight | SI units (kg, m, kPa, N); angles degrees; engine RPM; Whether corner and side feelers are automatically adjusted to CG height | HDV File.md:195 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | feelertopfrontleft | SI units (kg, m, kPa, N); angles degrees; engine RPM; Top front-left collision feeler | HDV File.md:204 | [-1.7, 1.54] | - | unsupported_or_unmapped |
| hdc | feelertopfrontright | SI units (kg, m, kPa, N); angles degrees; engine RPM; Top front-right collision feeler | HDV File.md:205 | [-1.7, 1.54] | - | unsupported_or_unmapped |
| hdc | feelertoprearleft | SI units (kg, m, kPa, N); angles degrees; engine RPM; Top rear-left collision feeler | HDV File.md:206 | [-0.665, 2.659] | - | unsupported_or_unmapped |
| hdc | feelertoprearright | SI units (kg, m, kPa, N); angles degrees; engine RPM; Top rear-right collision feeler | HDV File.md:207 | [-1.0, 2.659] | - | unsupported_or_unmapped |
| hdc | fenderflare | SI units (kg, m, kPa, N); angles degrees; engine RPM; Options for changing left fender flare, right fender flare; default=(0,0) | HDV File.md:229 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | fenderflaretime | SI units (kg, m, kPa, N); angles degrees; engine RPM; Time to adjust fender flare; default=3.5 | HDV File.md:263 | [0.0, 4.5] | - | unsupported_or_unmapped |
| hdc | finaldrivesetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Indexed into GearFile list | HDV File.md:784 | [0.0, 24.0] | [0.0, 2.0] | safe_direct_transfer_range_review |
| hdc | followingexponent | SI units (kg, m, kPa, N); angles degrees; engine RPM; RFM Drafting override: Higher number - lower effect on followers (default=2.0) | HDV File.md:477 | [0.2, 2.0] | - | unsupported_or_unmapped |
| hdc | forwardgears | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:785 | [1.0, 8.0] | [5.0, 6.0] | safe_direct_transfer_range_review |
| hdc | frictiontorque | Nm; Newton-meters of friction between spindle and wheel | HDV File.md:870 | [0.05, 15.0] | [9.5, 12.5] | safe_direct_transfer_range_review |
| hdc | front3rdbumpstage2 | SI units (kg, m, kPa, N); angles degrees; engine RPM; Speed where damper bump moves from slow to fast | HDV File.md:654 | [0.05, 0.5] | - | unsupported_or_unmapped |
| hdc | front3rdbumpstopdamper | SI units (kg, m, kPa, N); angles degrees; engine RPM; Initial damping rate of bumpstop | HDV File.md:652 | [0.0, 2400.0] | - | unsupported_or_unmapped |
| hdc | front3rdbumpstoprisingdamper | SI units (kg, m, kPa, N); angles degrees; engine RPM; Rising damper rate of bumpstop (multiplied by deflection squared) | HDV File.md:653 | [0.0, 700000.0] | - | unsupported_or_unmapped |
| hdc | front3rdbumpstoprisingspring | SI units (kg, m, kPa, N); angles degrees; engine RPM; Rising spring rate of bumpstop (multiplied by deflection squared) | HDV File.md:651 | [0.0, 36000000.0] | - | unsupported_or_unmapped |
| hdc | front3rdbumpstopspring | SI units (kg, m, kPa, N); angles degrees; engine RPM; Initial spring rate of bumpstop | HDV File.md:650 | [0.0, 150000.0] | - | unsupported_or_unmapped |
| hdc | front3rdbumptravel | SI units (kg, m, kPa, N); angles degrees; engine RPM; Travel to bumpstop with zero packers and zero ride height (5mm compression) | HDV File.md:648 | [-0.005, 0.026] | - | unsupported_or_unmapped |
| hdc | front3rdfastbumprange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:662 | [0.0, 3622.75087549813] | - | unsupported_or_unmapped |
| hdc | front3rdfastbumpsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:663 | [0.0, 9.0] | - | unsupported_or_unmapped |
| hdc | front3rdfastreboundrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:666 | [0.0, 5434.12631324719] | - | unsupported_or_unmapped |
| hdc | front3rdfastreboundsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:667 | [0.0, 9.0] | - | unsupported_or_unmapped |
| hdc | front3rdpackerrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:656 | [0.0, 101.0] | - | unsupported_or_unmapped |
| hdc | front3rdpackersetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:657 | [0.0, 27.0] | - | unsupported_or_unmapped |
| hdc | front3rdreboundstage2 | SI units (kg, m, kPa, N); angles degrees; engine RPM; Speed where damper rebound moves from slow to fast | HDV File.md:655 | [-0.5, -0.05] | - | unsupported_or_unmapped |
| hdc | front3rdreboundtravel | SI units (kg, m, kPa, N); angles degrees; engine RPM; prevents rebound travel (for example, when upside down), 55mm max front ride height plus 10mm leeway | HDV File.md:649 | [-0.074, -0.02366] | - | unsupported_or_unmapped |
| hdc | front3rdslowbumprange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:660 | [0.0, 2898.2007003985] | - | unsupported_or_unmapped |
| hdc | front3rdslowbumpsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:661 | [0.0, 14.0] | - | unsupported_or_unmapped |
| hdc | front3rdslowreboundrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:664 | [0.0, 4347.30105059775] | - | unsupported_or_unmapped |
| hdc | front3rdslowreboundsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:665 | [0.0, 14.0] | - | unsupported_or_unmapped |
| hdc | front3rdspringrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:658 | [0.0, 200000.0] | - | unsupported_or_unmapped |
| hdc | front3rdspringsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:659 | [0.0, 35.0] | - | unsupported_or_unmapped |
| hdc | frontantiswaybase | SI units (kg, m, kPa, N); angles degrees; engine RPM; extra anti-sway from tube twisting | HDV File.md:585 | [0.0, 0.0] | [0.0, 0.0] | safe_direct_transfer |
| hdc | frontantiswayrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:590 | [0.0, 100000.0] | [0.0, 80000.0] | safe_direct_transfer_range_review |
| hdc | frontantiswayrate | SI units (kg, m, kPa, N); angles degrees; engine RPM; Not applicable with spring-based antisway | HDV File.md:596 | [0.0, 136000000000.0] | [4.0, 136000000000.0] | safe_direct_transfer_range_review |
| hdc | frontantiswaysetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Front antisway for spring-based as a regular pair of range-and-setting line. Being spring-based it is deno | HDV File.md:591 | [0.0, 60.0] | [0.0, 13.0] | safe_direct_transfer_range_review |
| hdc | frontreartires | SI units (kg, m, kPa, N); angles degrees; engine RPM; Option for changing front tires, rear tires (all other conflicting tire choices should be 0); default=(1,1 | HDV File.md:223 | [0.0, 0.0] | - | unsupported_or_unmapped |
| hdc | fronttirecompoundsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Compound index within brand | HDV File.md:144 | [0.0, 13.0] | [0.0, 1.0] | safe_direct_transfer_range_review |
| hdc | fronttoeinrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:611 | [-3.0, 81.0] | [-2.0, 41.0] | safe_direct_transfer_range_review |
| hdc | fronttoeinsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:612 | [0.0, 36.0] | [18.0, 21.0] | safe_direct_transfer_range_review |
| hdc | frontwheeltrack | SI units (kg, m, kPa, N); angles degrees; engine RPM; If non-zero, forces the front wheels to be specified track width | HDV File.md:571 | [0.0, 1.7115] | [0.0, 1.511] | safe_direct_transfer_range_review |
| hdc | frontwing | SI units (kg, m, kPa, N); angles degrees; engine RPM; Front wing adjustment (front wing repair is covered under Damage); default=1 | HDV File.md:231 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | frontwingtime | SI units (kg, m, kPa, N); angles degrees; engine RPM; Time to adjust front wing, time to replace front wing; default=(8.0,8.0) | HDV File.md:265 | [3.0, 54.0] | - | unsupported_or_unmapped |
| hdc | fuel | SI units (kg, m, kPa, N); angles degrees; engine RPM; Whether fuel pit menu item is available (recommended); default=1 | HDV File.md:219 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | fuelconsumption | litres/radian (throttle * rad/s -> litres/s); affected by throttle position and engine speed | Engine File (INI, ENG).md:78 | [1.6e-05, 3.19e-05] | - | unsupported_or_unmapped |
| hdc | fuelrange | litres/step range | HDV File.md:150 | [0.1, 220.0] | [1.0, 100.0] | safe_direct_transfer_range_review |
| hdc | fuelsetting | litre step index; Fuel quantity per fill (litres) | HDV File.md:151 | [4.0, 109.0] | [49.0, 49.0] | safe_direct_transfer_range_review |
| hdc | fueltankmotion | spring rate per kg, critical damping ratio; Simple model of fuel movement in tank (spring rate per kg, critical damping ratio) | HDV File.md:94 | [0.25, 1308.0] | [0.7, 560.0] | safe_direct_transfer_range_review |
| hdc | fueltankpos | m (relative to rear axle reference plane); Location of tank relative to center of rear axle in reference plane | HDV File.md:93 | [-2.46, 0.47] | [-2.4, 0.4] | safe_direct_transfer_range_review |
| hdc | fueltime | SI units (kg, m, kPa, N); angles degrees; engine RPM; Fuel fill rate (L/s), random delay, nozzle insertion time, nozzle removal time, concurrent fuel filling (0 | HDV File.md:259 | [0.0, 12.0] | - | unsupported_or_unmapped |
| hdc | fwaft | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero forces from moving rearwards | HDV File.md:371 | [-0.04, 0.045] | [-0.02, 0.02] | safe_direct_transfer_range_review |
| hdc | fwcenter | SI units (kg, m, kPa, N); angles degrees; engine RPM; Center of front wing forces (offset from center of front axle in ref plane) | HDV File.md:380 | [-2.9, 0.3] | [-1.0, 0.0] | safe_direct_transfer_range_review |
| hdc | fwdown | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero forces from moving down | HDV File.md:368 | [-0.012, 0.168] | [0.0, 0.045] | safe_direct_transfer_range_review |
| hdc | fwdraftliftmult | SI units (kg, m, kPa, N); angles degrees; engine RPM; Effect of draft on front wing's lift response (larger numbers will tend to decrease downforce when in the  | HDV File.md:354 | [0.0, 5.2] | - | unsupported_or_unmapped |
| hdc | fwdragparams | SI units (kg, m, kPa, N); angles degrees; engine RPM; Base drag and 1st and 2nd order with setting | HDV File.md:340 | [-0.005, 0.08] | [0.0003, 0.0141] | safe_direct_transfer_range_review |
| hdc | fwfore | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero forces from moving forwards (recomputed from settings) | HDV File.md:374 | [0.0, 0.0] | [0.0, 0.0] | safe_direct_transfer |
| hdc | fwleft | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero forces from moving left | HDV File.md:363 | [-0.7, 0.125] | [-0.005, 0.0] | safe_direct_transfer_range_review |
| hdc | fwliftheight | SI units (kg, m, kPa, N); angles degrees; engine RPM; Effect of current height on lift coefficient | HDV File.md:348 | [0.0, 4.32] | [0.335, 0.335] | safe_direct_transfer_range_review |
| hdc | fwliftparams | SI units (kg, m, kPa, N); angles degrees; engine RPM; Base lift and 1st and 2nd order with setting | HDV File.md:343 | [-0.5, 0.032] | [-0.28, 4e-05] | safe_direct_transfer_range_review |
| hdc | fwliftpeakyaw | SI units (kg, m, kPa, N); angles degrees; engine RPM; Angle of peak, multiplier at peak | HDV File.md:360 | [0.0, 9.0] | - | unsupported_or_unmapped |
| hdc | fwliftsideways | SI units (kg, m, kPa, N); angles degrees; engine RPM; Dropoff in downforce with yaw (0.0 = none, 1.0 = max) | HDV File.md:357 | [0.0, 0.68] | [0.0, 0.0] | safe_direct_transfer_range_review |
| hdc | fwmaxheight | SI units (kg, m, kPa, N); angles degrees; engine RPM; Maximum height to take account of for downforce | HDV File.md:337 | [0.0, 1.0] | [0.1, 0.1] | safe_direct_transfer_range_review |
| hdc | fwrange | SI units (kg, m, kPa, N); angles degrees; engine RPM; Front wing range | HDV File.md:322 | [0.0, 60.0] | [0.0, 3.0] | safe_direct_transfer_range_review |
| hdc | fwright | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero forces from moving right | HDV File.md:364 | [0.0, 0.7] | [0.0, 0.005] | safe_direct_transfer_range_review |
| hdc | fwrot | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero torque from rotating | HDV File.md:377 | [0.0, 0.22] | [0.025, 0.08] | safe_direct_transfer_range_review |
| hdc | fwsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Front wing setting | HDV File.md:323 | [0.0, 41.0] | [0.0, 1.0] | safe_direct_transfer_range_review |
| hdc | fwup | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero forces from moving up | HDV File.md:367 | [-0.168, 0.02] | [-0.05, 0.0] | safe_direct_transfer_range_review |
| hdc | garagedisplayflags | SI units (kg, m, kPa, N); angles degrees; engine RPM; How settings are displayed in garage (add): 1=rear downforce value (vs. angle), 2=radiator (vs. grille tap | HDV File.md:58 | [0.0, 175.0] | [7.0, 7.0] | safe_direct_transfer_range_review |
| hdc | gear1setting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:787 | [0.0, 16.0] | [0.0, 1.0] | safe_direct_transfer_range_review |
| hdc | gear2setting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:788 | [1.0, 51.0] | [1.0, 14.0] | safe_direct_transfer_range_review |
| hdc | gear3setting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:789 | [2.0, 77.0] | [2.0, 22.0] | safe_direct_transfer_range_review |
| hdc | gear4setting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:790 | [3.0, 91.0] | [3.0, 27.0] | safe_direct_transfer_range_review |
| hdc | gear5setting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:791 | [4.0, 73.0] | [4.0, 34.0] | safe_direct_transfer_range_review |
| hdc | gear6setting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:792 | [5.0, 70.0] | [5.0, 38.0] | safe_direct_transfer_range_review |
| hdc | gear7setting | SI units (kg, m, kPa, N); angles degrees; engine RPM; The ratios are read from the xxxgears.ini file. The entries are rearranged in descending order if required | HDV File.md:793 | [6.0, 70.0] | - | unsupported_or_unmapped |
| hdc | gearfile | SI units (kg, m, kPa, N); angles degrees; engine RPM; Must come before final/reverse/gear settings! | HDV File.md:775 | - | - | safe_direct_transfer |
| hdc | graphicaloffset | SI units (kg, m, kPa, N); angles degrees; engine RPM; Does not affect physics! This just moves the vehicle body for whatever reasons you may have. | HDV File.md:120 | [-0.1, 0.15] | [-0.02, 0.02] | safe_direct_transfer_range_review |
| hdc | handbrake4wdrelease | SI units (kg, m, kPa, N); angles degrees; engine RPM; Represents the handbrake value where the center diff will be completely disconnected. See "Rhez06.hdv" for | HDV File.md:713 | [0.5, 2.0] | - | unsupported_or_unmapped |
| hdc | handbrakepressrange | SI units (kg, m, kPa, N); angles degrees; engine RPM; Disabled... intended for rally-type cars | HDV File.md:709 | [0.0, 41.0] | [0.0, 21.0] | safe_direct_transfer_range_review |
| hdc | handbrakepresssetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Defines the handbrake pressure. | HDV File.md:710 | [0.0, 20.0] | [0.0, 0.0] | safe_direct_transfer_range_review |
| hdc | idlerpmlogic | rpm range; attempt to maintain idle speed between these RPMs | Engine File (INI, ENG).md:100 | [700.0, 4248.6] | - | unsupported_or_unmapped |
| hdc | individualtires | SI units (kg, m, kPa, N); angles degrees; engine RPM; Option for changing individual tire FL, FR, RL, RR (all other conflicting tire choices should be 0); defau | HDV File.md:227 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | inertia | kg*m^2 (pitch, yaw, roll); All inertia except fuel | HDV File.md:88 | [11.6217094152341, 11504.15143069] | [210.0, 1800.0] | safe_direct_transfer_range_review |
| hdc | invulnerable | SI units (kg, m, kPa, N); angles degrees; engine RPM; typically only be used if the aid improves | HDV File.md:293 | [0.0, 0.0] | - | unsupported_or_unmapped |
| hdc | launchefficiency | 0..1 efficiency; efficiency (0.0-1.0) of launch control, or 0.0 if N/A | Engine File (INI, ENG).md:103 | [0.957, 0.978] | - | unsupported_or_unmapped |
| hdc | launchrpmlogic | rpm range; holds RPM in this range before launch (used for AI even if launch control is N/A!) | Engine File (INI, ENG).md:104 | [9007.6, 13449.9] | - | unsupported_or_unmapped |
| hdc | leadingexponent | SI units (kg, m, kPa, N); angles degrees; engine RPM; RFM Drafting override: Higher number - lower effect on leader (default=2.0) | HDV File.md:476 | [2.0, 80.0] | - | unsupported_or_unmapped |
| hdc | leftcasterrange | SI units (kg, m, kPa, N); angles degrees; engine RPM; Front-left caster | HDV File.md:617 | [-7.0, 121.0] | [-0.0, 29.0] | safe_direct_transfer_range_review |
| hdc | leftcastersetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:618 | [0.0, 110.0] | [8.0, 19.0] | safe_direct_transfer_range_review |
| hdc | leftrighttires | SI units (kg, m, kPa, N); angles degrees; engine RPM; Option for changing left tires, right tires (all other conflicting tire choices should be 0); default=(0,0 | HDV File.md:225 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | lefttrackbarrange | SI units (kg, m, kPa, N); angles degrees; engine RPM; rear-left track bar | HDV File.md:623 | [0.0, 65.0] | - | unsupported_or_unmapped |
| hdc | lefttrackbarsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:624 | [0.0, 20.0] | - | unsupported_or_unmapped |
| hdc | leftwheelbase | SI units (kg, m, kPa, N); angles degrees; engine RPM; If non-zero, forces the left side to use specified wheelbase | HDV File.md:573 | [0.0, 3.503] | [0.0, 0.0] | safe_direct_transfer_range_review |
| hdc | limitfastdampers | SI units (kg, m, kPa, N); angles degrees; engine RPM; Whether to limit the fast damper rate to be less than or equal to the slow damper rate (actual rate, not n | HDV File.md:551 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | mass | kg (all mass except fuel); All mass except fuel | HDV File.md:83 | [155.0, 4950.0] | [780.0, 1445.0] | safe_direct_transfer_range_review |
| hdc | normal | SI units (kg, m, kPa, N); angles degrees; engine RPM; Unrestricted engine | HDV File.md:744 | - | - | safe_direct_transfer |
| hdc | notes | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:97 | - | - | safe_direct_transfer |
| hdc | numpitstopsrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:154 | [0.0, 6.0] | [0.0, 4.0] | safe_direct_transfer_range_review |
| hdc | numpitstopssetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:155 | [0.0, 3.0] | [3.0, 3.0] | safe_direct_transfer_range_review |
| hdc | onboardbrakebias | SI units (kg, m, kPa, N); angles degrees; engine RPM; Whether brake bias is allowed onboard | HDV File.md:740 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | opposite | SI units (kg, m, kPa, N); angles degrees; engine RPM; laptimes for a decent driver. | HDV File.md:294 | [0.0, 0.01] | - | unsupported_or_unmapped |
| hdc | packerrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:900 | [0.0, 101.0] | [0.0, 61.0] | safe_direct_transfer_range_review |
| hdc | packersetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Packers are a field/track method for trimming suspension movement before the bump rubbers are reached. Den | HDV File.md:901 | [0.0, 35.0] | [0.0, 0.0] | safe_direct_transfer_range_review |
| hdc | physicalmodelfile | SI units (kg, m, kPa, N); angles degrees; engine RPM; Calls the .pm file. Must be in VEHDIR or TEAMDIR as defined in the .gen file. | HDV File.md:533 | - | - | safe_direct_transfer |
| hdc | pitstop1range | litres/step range | HDV File.md:156 | [0.0, 220.0] | [1.0, 100.0] | safe_direct_transfer_range_review |
| hdc | pitstop1setting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:157 | [0.0, 150.0] | [64.0, 99.0] | safe_direct_transfer_range_review |
| hdc | pitstop2range | litres/step range | HDV File.md:158 | [0.0, 220.0] | [1.0, 100.0] | safe_direct_transfer_range_review |
| hdc | pitstop2setting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:159 | [0.0, 150.0] | [64.0, 99.0] | safe_direct_transfer_range_review |
| hdc | pitstop3range | litres/step range | HDV File.md:160 | [0.0, 220.0] | [1.0, 100.0] | safe_direct_transfer_range_review |
| hdc | pitstop3setting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Fuel range and settings for each pitstop. The maximum value for the third parameter is the tank capacity i | HDV File.md:161 | [0.0, 64.0] | [64.0, 99.0] | safe_direct_transfer_range_review |
| hdc | power4wdeffect | SI units (kg, m, kPa, N); angles degrees; engine RPM; the center diff, then the front diff, | HDV File.md:823 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | preload4wdeffect | SI units (kg, m, kPa, N); angles degrees; engine RPM; separate settings for each diff. | HDV File.md:825 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | preparation | SI units (kg, m, kPa, N); angles degrees; engine RPM; When crew gives up after request, crew prep time, delay multiplier for how much more time was needed to pr | HDV File.md:257 | [0.5, 180.0] | - | unsupported_or_unmapped |
| hdc | pressure | SI units (kg, m, kPa, N); angles degrees; engine RPM; Tire pressure adjustment FL, FR, RL, RR; default=(0,0,0,0) | HDV File.md:243 | [1.0, 1.0] | - | unsupported_or_unmapped |
| hdc | pressureonthefly | SI units (kg, m, kPa, N); angles degrees; engine RPM; Whether tire pressures can be adjusted WITHOUT changing tires; default=0 | HDV File.md:251 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | pressurerange | kPa/step range | HDV File.md:896 | [0.0, 400.0] | [1.0, 120.0] | safe_direct_transfer_range_review |
| hdc | pressuresetting | pressure step index; Tyre pressure range and setting, in kPa. Incorrect tire pressures can lead to overheating, loss of grip, uneven wear and premature failure. | HDV File.md:897 | [1.0, 120.0] | [30.0, 60.0] | safe_direct_transfer_range_review |
| hdc | pressuretime | SI units (kg, m, kPa, N); angles degrees; engine RPM; Time to adjust tire pressure WITHOUT changing tire; default=2.5 | HDV File.md:277 | [2.0, 6.0] | - | unsupported_or_unmapped |
| hdc | pump4wdeffect | SI units (kg, m, kPa, N); angles degrees; engine RPM; Effect of various diff settings on | HDV File.md:822 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | pushrodbody | SI units (kg, m, kPa, N); angles degrees; engine RPM; Spring/damper connection to body (relative to wheel center) | HDV File.md:879 | [-0.735, 2.0] | [-0.4, 0.4] | safe_direct_transfer_range_review |
| hdc | pushrodspindle | SI units (kg, m, kPa, N); angles degrees; engine RPM; Spring/damper connection to spindle or axle (relative to wheel center) | HDV File.md:878 | [-1.34925706549103, 0.4] | [-0.2, 0.2] | safe_direct_transfer_range_review |
| hdc | radiator | SI units (kg, m, kPa, N); angles degrees; engine RPM; Radiator or grille tape adjustment; default=0 | HDV File.md:239 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | radiatordrag | SI units (kg, m, kPa, N); angles degrees; engine RPM; Effect of radiator setting on drag | HDV File.md:463 | [0.0, 0.01] | [0.002, 0.005] | safe_direct_transfer_range_review |
| hdc | radiatorlift | SI units (kg, m, kPa, N); angles degrees; engine RPM; Effect of radiator setting on lift | HDV File.md:466 | [0.0, 0.011] | [0.0015, 0.004] | safe_direct_transfer_range_review |
| hdc | radiatorrange | SI units (kg, m, kPa, N); angles degrees; engine RPM; Radiator range (front grille tape) | HDV File.md:461 | [-25.0, 100.0] | [0.0, 5.0] | safe_direct_transfer_range_review |
| hdc | radiatorsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Radiator setting | HDV File.md:462 | [-1.0, 9.0] | [2.0, 3.0] | safe_direct_transfer_range_review |
| hdc | radiatortime | SI units (kg, m, kPa, N); angles degrees; engine RPM; Time to adjust radiator/grille tape; default=5.0 | HDV File.md:273 | [0.0, 8.0] | - | unsupported_or_unmapped |
| hdc | rear3rdbumpstage2 | SI units (kg, m, kPa, N); angles degrees; engine RPM; Speed where damper bump moves from slow to fast | HDV File.md:674 | [0.06, 0.5] | - | unsupported_or_unmapped |
| hdc | rear3rdbumpstopdamper | SI units (kg, m, kPa, N); angles degrees; engine RPM; Initial damping rate of bumpstop | HDV File.md:672 | [0.0, 2400.0] | - | unsupported_or_unmapped |
| hdc | rear3rdbumpstoprisingdamper | SI units (kg, m, kPa, N); angles degrees; engine RPM; Rising damper rate of bumpstop (multiplied by deflection squared) | HDV File.md:673 | [0.0, 700000.0] | - | unsupported_or_unmapped |
| hdc | rear3rdbumpstoprisingspring | SI units (kg, m, kPa, N); angles degrees; engine RPM; Rising spring rate of bumpstop (multiplied by deflection squared) | HDV File.md:671 | [0.0, 10000000.0] | - | unsupported_or_unmapped |
| hdc | rear3rdbumpstopspring | SI units (kg, m, kPa, N); angles degrees; engine RPM; Initial spring rate of bumpstop | HDV File.md:670 | [0.0, 150000.0] | - | unsupported_or_unmapped |
| hdc | rear3rdbumptravel | SI units (kg, m, kPa, N); angles degrees; engine RPM; Travel to bumpstop with zero packers and zero ride height (10mm compression) | HDV File.md:668 | [-0.010188, 0.025] | - | unsupported_or_unmapped |
| hdc | rear3rdfastbumprange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:682 | [0.0, 1000.0] | - | unsupported_or_unmapped |
| hdc | rear3rdfastbumpsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:683 | [0.0, 7.0] | - | unsupported_or_unmapped |
| hdc | rear3rdfastreboundrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:686 | [0.0, 2500.0] | - | unsupported_or_unmapped |
| hdc | rear3rdfastreboundsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:687 | [0.0, 7.0] | - | unsupported_or_unmapped |
| hdc | rear3rdpackerrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:676 | [0.0, 101.0] | - | unsupported_or_unmapped |
| hdc | rear3rdpackersetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:677 | [0.0, 95.0] | - | unsupported_or_unmapped |
| hdc | rear3rdreboundstage2 | SI units (kg, m, kPa, N); angles degrees; engine RPM; Speed where damper rebound moves from slow to fast | HDV File.md:675 | [-0.5, -0.06] | - | unsupported_or_unmapped |
| hdc | rear3rdreboundtravel | SI units (kg, m, kPa, N); angles degrees; engine RPM; Prevents rebound travel (for example, when upside-down), 80mm max rear ride height plus 10mm leeway | HDV File.md:669 | [-0.14, -0.06] | - | unsupported_or_unmapped |
| hdc | rear3rdslowbumprange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:680 | [0.0, 4000.0] | - | unsupported_or_unmapped |
| hdc | rear3rdslowbumpsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:681 | [0.0, 11.0] | - | unsupported_or_unmapped |
| hdc | rear3rdslowreboundrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:684 | [0.0, 5000.0] | - | unsupported_or_unmapped |
| hdc | rear3rdslowreboundsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:685 | [0.0, 11.0] | - | unsupported_or_unmapped |
| hdc | rear3rdspringrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:678 | [0.0, 160000.0] | - | unsupported_or_unmapped |
| hdc | rear3rdspringsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:679 | [0.0, 40.0] | - | unsupported_or_unmapped |
| hdc | rearantiswaybase | SI units (kg, m, kPa, N); angles degrees; engine RPM; extra anti-sway from tube twisting | HDV File.md:603 | [0.0, 41000.0] | [0.0, 0.0] | safe_direct_transfer_range_review |
| hdc | rearantiswayrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:606 | [0.0, 80000.0] | [0.0, 10000.0] | safe_direct_transfer_range_review |
| hdc | rearantiswayrate | SI units (kg, m, kPa, N); angles degrees; engine RPM; Not applicable with spring-based antisway | HDV File.md:608 | [0.0, 136000000000.0] | [4.0, 136000000000.0] | safe_direct_transfer_range_review |
| hdc | rearantiswaysetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:607 | [0.0, 35.0] | [0.0, 10.0] | safe_direct_transfer_range_review |
| hdc | rearbrakerange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:701 | [-0.58, 401.0] | [0.005, 121.0] | safe_direct_transfer_range_review |
| hdc | rearbrakesetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Defines the proportion of braking applied to the rear of the car. This one is 45%. | HDV File.md:702 | [0.0, 200.0] | [40.0, 59.0] | safe_direct_transfer_range_review |
| hdc | rearsplitrange | SI units (kg, m, kPa, N); angles degrees; engine RPM; Torque split to the rear, defaults to | HDV File.md:820 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | rearsplitsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; 50:50 if these entries aren't here. | HDV File.md:821 | [0.0, 0.0] | - | unsupported_or_unmapped |
| hdc | reartirecompoundsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Compound index within brand | HDV File.md:145 | [0.0, 13.0] | [0.0, 1.0] | safe_direct_transfer_range_review |
| hdc | reartoeinrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:613 | [-3.0, 81.0] | [-2.0, 41.0] | safe_direct_transfer_range_review |
| hdc | reartoeinsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Toe ranges and settings, front and rear. Toe is denominated in degrees. Note that positive numbers are toe | HDV File.md:614 | [0.0, 50.0] | [21.0, 22.0] | safe_direct_transfer_range_review |
| hdc | rearwheeltrack | SI units (kg, m, kPa, N); angles degrees; engine RPM; If non-zero, forces the rear wheels to be specified track width | HDV File.md:572 | [0.0, 1.65] | [0.0, 1.524] | safe_direct_transfer_range_review |
| hdc | rearwing | SI units (kg, m, kPa, N); angles degrees; engine RPM; Rear wing adjustment (rear wing repair is covered under Damage); default=0 | HDV File.md:233 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | rearwingtime | SI units (kg, m, kPa, N); angles degrees; engine RPM; Time to adjust rear wing, time to replace rear wing; default=(8.0,33.0) | HDV File.md:267 | [3.0, 100.0] | - | unsupported_or_unmapped |
| hdc | reboundstage2 | SI units (kg, m, kPa, N); angles degrees; engine RPM; Speed where damper rebound moves from slow to fast | HDV File.md:867 | [-1.5, -0.05] | [-0.1, -0.09] | safe_direct_transfer_range_review |
| hdc | reboundtravel | SI units (kg, m, kPa, N); angles degrees; engine RPM; Prevents rebound travel (for example, when upside-down), 45mm max front ride height plus 12mm leeway | HDV File.md:836 | [-0.575, 0.05] | [-0.15, -0.12] | safe_direct_transfer_range_review |
| hdc | restrictorplate | SI units (kg, m, kPa, N); angles degrees; engine RPM; Restrictor plate engine | HDV File.md:747 | - | - | safe_direct_transfer |
| hdc | reversesetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:786 | [0.0, 16.0] | [0.0, 0.0] | safe_direct_transfer_range_review |
| hdc | revlimitrange | rpm range/step | Engine File (INI, ENG).md:110 | [1.0, 17600.0] | - | unsupported_or_unmapped |
| hdc | revlimitsetting | rpm step index; Defines the rpm at which the rev limiter cuts in and the aim point for max revs for auto-upshifting. | Engine File (INI, ENG).md:111 | [0.0, 5.0] | - | unsupported_or_unmapped |
| hdc | rideheightrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:917 | [0.0, 61.0] | [0.005, 10.0] | safe_direct_transfer_range_review |
| hdc | rideheightsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Ride height range and setting. This sets the height the car rides above the ground. Typically set to about | HDV File.md:918 | [0.0, 40.0] | [0.0, 7.0] | safe_direct_transfer_range_review |
| hdc | rightcasterrange | SI units (kg, m, kPa, N); angles degrees; engine RPM; Front-right caster | HDV File.md:619 | [-7.0, 121.0] | [-0.0, 29.0] | safe_direct_transfer_range_review |
| hdc | rightcastersetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Caster is mechanical trail and is defined in the hdv. It is denominated in degrees. Positive caster is "le | HDV File.md:620 | [0.0, 110.0] | [8.0, 19.0] | safe_direct_transfer_range_review |
| hdc | righttrackbarrange | SI units (kg, m, kPa, N); angles degrees; engine RPM; rear-right track bar | HDV File.md:625 | [0.0, 65.0] | - | unsupported_or_unmapped |
| hdc | righttrackbarsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; The track bar - otherwise known as a panhard rod - is used to provide lateral location for a solid rear ax | HDV File.md:626 | [0.0, 32.0] | - | unsupported_or_unmapped |
| hdc | rightwheelbase | SI units (kg, m, kPa, N); angles degrees; engine RPM; If non-zero, forces the right side to use specified wheelbase | HDV File.md:574 | [0.0, 3.503] | [0.0, 0.0] | safe_direct_transfer_range_review |
| hdc | rpmtorque | rpm, Nm closed-throttle back-torque, Nm full-throttle torque; rpm, closed-throttle back-torque (Nm), full-throttle torque (Nm) | Engine File (INI, ENG).md:22 | [-370.5, 21500.0] | - | unsupported_or_unmapped |
| hdc | rules | SI units (kg, m, kPa, N); angles degrees; engine RPM; What rules to apply to garage setups (0=none, 1=stock car) | HDV File.md:56 | [0.0, 1.0] | [0.0, 0.0] | safe_direct_transfer_range_review |
| hdc | rwaft | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero forces from moving rearwards | HDV File.md:424 | [-0.4, 0.1] | [-0.4, 0.3] | safe_direct_transfer |
| hdc | rwcenter | SI units (kg, m, kPa, N); angles degrees; engine RPM; Center of rear wing forces (offset from center of rear axle at ref plane) | HDV File.md:427 | [-2.0, 2.2] | [0.0, 0.85] | safe_direct_transfer_range_review |
| hdc | rwdown | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero forces from moving down | HDV File.md:423 | [-0.03, 0.192] | [0.0, 0.0475] | safe_direct_transfer_range_review |
| hdc | rwdraftliftmult | SI units (kg, m, kPa, N); angles degrees; engine RPM; Effect of draft on rear wing's lift response | HDV File.md:417 | [0.1, 1.7] | - | unsupported_or_unmapped |
| hdc | rwdragparams | SI units (kg, m, kPa, N); angles degrees; engine RPM; Base drag and 1st and 2nd order with setting | HDV File.md:415 | [-0.002, 0.18] | [0.0001, 0.009] | safe_direct_transfer_range_review |
| hdc | rwfore | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero forces from moving forwards (recomputed from settings) | HDV File.md:425 | [0.0, 0.0] | [0.0, 0.0] | safe_direct_transfer |
| hdc | rwleft | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero forces from moving left | HDV File.md:420 | [-2.5, 0.25] | [-0.005, 0.0] | safe_direct_transfer_range_review |
| hdc | rwliftparams | SI units (kg, m, kPa, N); angles degrees; engine RPM; Base lift and 1st and 2nd order with setting | HDV File.md:416 | [-0.5255, 0.875] | [-0.4, 0.0001] | safe_direct_transfer_range_review |
| hdc | rwliftpeakyaw | SI units (kg, m, kPa, N); angles degrees; engine RPM; Angle of peak, multiplier at peak | HDV File.md:419 | [0.0, 8.0] | - | unsupported_or_unmapped |
| hdc | rwliftsideways | SI units (kg, m, kPa, N); angles degrees; engine RPM; Dropoff in downforce with yaw (0.0 = none, 1.0 = max) | HDV File.md:418 | [0.0, 0.82] | [0.0, 0.3] | safe_direct_transfer_range_review |
| hdc | rwrange | SI units (kg, m, kPa, N); angles degrees; engine RPM; Rear wing range | HDV File.md:413 | [0.0, 55.0] | [1.0, 12.0] | safe_direct_transfer_range_review |
| hdc | rwright | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero forces from moving right | HDV File.md:421 | [-0.002, 2.5] | [0.0, 0.005] | safe_direct_transfer_range_review |
| hdc | rwrot | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero torque from rotating | HDV File.md:426 | [0.0, 0.3] | [0.0085, 0.11] | safe_direct_transfer_range_review |
| hdc | rwsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Rear wing setting | HDV File.md:414 | [0.0, 49.0] | [6.0, 11.0] | safe_direct_transfer_range_review |
| hdc | rwup | SI units (kg, m, kPa, N); angles degrees; engine RPM; Aero forces from moving up | HDV File.md:422 | [-0.192, 0.05] | [-0.095, 0.0] | safe_direct_transfer_range_review |
| hdc | semiautomatic | SI units (kg, m, kPa, N); angles degrees; engine RPM; Whether throttle and clutch are operated automatically (like a high-end car) | HDV File.md:763 | [0.0, 1.0] | [0.0, 0.0] | safe_direct_transfer_range_review |
| hdc | sideeffect | SI units (kg, m, kPa, N); angles degrees; engine RPM; RFM Drafting override: Negative effects of side-by-side drafting (default=0.35, used to be ~3.0 which was  | HDV File.md:479 | [0.05, 0.35] | - | unsupported_or_unmapped |
| hdc | sidefollowingexponent | SI units (kg, m, kPa, N); angles degrees; engine RPM; RFM Drafting override: Added to regular FollowingExponent to affect the side wake | HDV File.md:481 | [0.5, 3.5] | - | unsupported_or_unmapped |
| hdc | sideleadingexponent | SI units (kg, m, kPa, N); angles degrees; engine RPM; RFM Drafting override: Added to regular LeadingExponent to affect the side wake | HDV File.md:480 | [0.5, 2.0] | - | unsupported_or_unmapped |
| hdc | slowbumprange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:926 | [0.0, 10000.0] | [11.0, 4000.0] | safe_direct_transfer_range_review |
| hdc | slowbumpsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:927 | [0.0, 14.0] | [0.0, 5.0] | safe_direct_transfer_range_review |
| hdc | slowreboundrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:930 | [0.0, 10507.608] | [16.0, 8000.0] | safe_direct_transfer_range_review |
| hdc | slowreboundsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:931 | [0.0, 15.0] | [3.0, 15.0] | safe_direct_transfer_range_review |
| hdc | spininertia | SI units (kg, m, kPa, N); angles degrees; engine RPM; Inertia in pitch direction including any axle but not brake disc | HDV File.md:871 | [0.015625, 29.780104375] | [1.0, 1.85] | safe_direct_transfer_range_review |
| hdc | spinrecovery | SI units (kg, m, kPa, N); angles degrees; engine RPM; Values are fractions of the total vehicle | HDV File.md:295 | [0.0, 0.005] | - | unsupported_or_unmapped |
| hdc | springbasedantisway | SI units (kg, m, kPa, N); angles degrees; engine RPM; 0=diameter-based, 1=spring-based | HDV File.md:579 | [0.0, 1.0] | [1.0, 1.0] | safe_direct_transfer_range_review |
| hdc | springmult | SI units (kg, m, kPa, N); angles degrees; engine RPM; Take into account suspension motion if spring is not attached to spindle (affects physics but not garage d | HDV File.md:904 | [0.400625, 2.148] | [0.49, 1.0] | safe_direct_transfer_range_review |
| hdc | springrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:907 | [0.0, 300000.0] | [7.0, 360000.0] | safe_direct_transfer_range_review |
| hdc | springrubber | SI units (kg, m, kPa, N); angles degrees; engine RPM; Spring rubber adjustment FL, FR, RL, RR; default=(0,0,0,0) | HDV File.md:245 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | springrubberrange | SI units (kg, m, kPa, N); angles degrees; engine RPM; Spring rubbers can potentially be changed at pitstops if available, first value is automatically detached | HDV File.md:911 | [0.0, 5000.0] | - | unsupported_or_unmapped |
| hdc | springrubbersetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Spring rubbers are inserts which may be inserted between the coils of coil-springs, connecting the coils a | HDV File.md:912 | [0.0, 0.0] | - | unsupported_or_unmapped |
| hdc | springrubbertime | SI units (kg, m, kPa, N); angles degrees; engine RPM; Time to adjust spring rubber; default=3.0 | HDV File.md:279 | [3.0, 5.0] | - | unsupported_or_unmapped |
| hdc | springsetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; The spring range and setting for this wheel, sets the spring rate in N/m. These spring are linear in actio | HDV File.md:908 | [0.0, 20.0] | [0.0, 6.0] | safe_direct_transfer_range_review |
| hdc | stability | SI units (kg, m, kPa, N); angles degrees; engine RPM; with the aid off so it should be 0.0. | HDV File.md:289 | [0.0, 0.05] | - | unsupported_or_unmapped |
| hdc | steering | SI units (kg, m, kPa, N); angles degrees; engine RPM; aids that the vehicle would not be | HDV File.md:291 | [0.0, 0.03] | - | unsupported_or_unmapped |
| hdc | steeringffbmult | SI units (kg, m, kPa, N); angles degrees; engine RPM; Factor to increase or decrease the force feedback effect for this car. Presumably included to cater for th | HDV File.md:694 | [0.6, 11.0] | [1.0, 1.2] | safe_direct_transfer_range_review |
| hdc | steerlockrange | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:697 | [0.5, 66.0] | [0.5, 37.0] | safe_direct_transfer_range_review |
| hdc | steerlocksetting | SI units (kg, m, kPa, N); angles degrees; engine RPM; Defines steering lock range and setting. This one provides 15 degrees, which gives a car with a 3.0m wheel | HDV File.md:698 | [2.0, 50.0] | [20.0, 26.0] | safe_direct_transfer_range_review |
| hdc | stopgo | SI units (kg, m, kPa, N); angles degrees; engine RPM; Whether stop/go pit menu item is available (highly recommended); default=1 | HDV File.md:217 | [1.0, 1.0] | - | unsupported_or_unmapped |
| hdc | stopgosimultaneous | SI units (kg, m, kPa, N); angles degrees; engine RPM; Whether stop/go penalties can be served during a regular pit stop (time is added at end); default=0 | HDV File.md:249 | [0.0, 0.0] | - | unsupported_or_unmapped |
| hdc | symmetric | SI units (kg, m, kPa, N); angles degrees; engine RPM; Sets the default for the car to symmetric (i.e. side to side) settings. Set to 0 to enable asymmetric valu | HDV File.md:98 | [0.0, 1.0] | [1.0, 1.0] | safe_direct_transfer_range_review |
| hdc | tc | SI units (kg, m, kPa, N); angles degrees; engine RPM; Weight penalties for using different | HDV File.md:287 | [0.0, 0.02] | - | unsupported_or_unmapped |
| hdc | tirebrand | SI units (kg, m, kPa, N); angles degrees; engine RPM; Must appear before tire compound setting (references .tbc file) | HDV File.md:141 | - | - | safe_direct_transfer |
| hdc | tiretime | SI units (kg, m, kPa, N); angles degrees; engine RPM; Time to change two tires, time to change four tires, random delay on any tire, concurrent tire changes (0. | HDV File.md:261 | [0.0, 40.0] | - | unsupported_or_unmapped |
| hdc | trackbar | SI units (kg, m, kPa, N); angles degrees; engine RPM; Track bar adjustment; default=0 | HDV File.md:241 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | trackbartime | SI units (kg, m, kPa, N); angles degrees; engine RPM; Time to adjust track bar; default=3.5 | HDV File.md:275 | [0.0, 3.5] | - | unsupported_or_unmapped |
| hdc | tractioncontrolgrip | SI units (kg, m, kPa, N); angles degrees; engine RPM; Average driven wheel grip multiplied by 1st number, then added to 2nd | HDV File.md:729 | [-0.1, 2.15] | [0.2, 1.0] | safe_direct_transfer_range_review |
| hdc | tractioncontrollevel | SI units (kg, m, kPa, N); angles degrees; engine RPM; Effect of grip on throttle for low TC and high TC | HDV File.md:730 | [0.2, 1.0] | [0.3, 0.9] | safe_direct_transfer_range_review |
| hdc | undertray00 | SI units (kg, m, kPa, N); angles degrees; engine RPM; Corner offsets from center of wheels in reference plane | HDV File.md:123 | [-2.1, 1.0] | [-1.895, 0.95] | safe_direct_transfer_range_review |
| hdc | undertray01 | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:124 | [-2.05, 0.74] | [-1.995, -0.0] | safe_direct_transfer_range_review |
| hdc | undertray02 | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:125 | [-2.5, 2.0] | [-0.0, 1.855] | safe_direct_transfer_range_review |
| hdc | undertray03 | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:126 | [-2.5, 2.0] | [-0.9, 1.855] | safe_direct_transfer_range_review |
| hdc | undertray04 | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:127 | [-2.2, 1.77] | [-2.295, 0.65] | safe_direct_transfer_range_review |
| hdc | undertray05 | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:128 | [-2.201, 2.2] | [-2.295, -0.0] | safe_direct_transfer_range_review |
| hdc | undertray06 | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:129 | [-1.88, 2.2] | [-0.5, 0.95] | safe_direct_transfer_range_review |
| hdc | undertray07 | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:130 | [-1.0, 1.8] | [-0.95, -0.0] | safe_direct_transfer_range_review |
| hdc | undertray08 | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:131 | [-2.5, 2.17] | [-1.855, 0.35] | safe_direct_transfer_range_review |
| hdc | undertray09 | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:132 | [-2.5, 2.17] | [-1.855, -0.0] | safe_direct_transfer_range_review |
| hdc | undertray10 | SI units (kg, m, kPa, N); angles degrees; engine RPM; Defines the extent of the undertray relative to the centre of the wheels, which is the mid-point between t | HDV File.md:133 | [-2.2, 2.05] | [-2.345, 2.055] | safe_direct_transfer |
| hdc | undertrayparams | spring rate, damper rate, friction coefficient; Undertray spring rate, damper rate, and coefficient of friction | HDV File.md:138 | [0.2, 500000.0] | [4.0, 262500.0] | safe_direct_transfer_range_review |
| hdc | upshiftalgorithm | SI units (kg, m, kPa, N); angles degrees; engine RPM; Fraction of rev limit to auto-upshift, or rpm to shift at (if 0.0, uses rev limit algorithm) | HDV File.md:721 | [0.0, 0.995] | [0.0, 0.97] | safe_direct_transfer_range_review |
| hdc | upshiftclutchtime | SI units (kg, m, kPa, N); angles degrees; engine RPM; Time to ease auto-clutch in AFTER upshift | HDV File.md:767 | [0.0, 0.6] | [0.0, 0.2] | safe_direct_transfer_range_review |
| hdc | upshiftdelay | SI units (kg, m, kPa, N); angles degrees; engine RPM; Delay in selecting higher gear (low for semi-automatic, higher for manual) | HDV File.md:766 | [0.0, 0.25] | [0.1, 0.2] | safe_direct_transfer_range_review |
| hdc | upshiftliftthrottle | SI units (kg, m, kPa, N); angles degrees; engine RPM; Lift to this throttle fraction while upshifting (if controlled by game not player) | HDV File.md:768 | [0.0, 1.0] | [0.0, 0.0] | safe_direct_transfer_range_review |
| hdc | vehiclewidth | SI units (kg, m, kPa, N); angles degrees; engine RPM; RFM Drafting override: Helps determine base width of wake (default=1.9) | HDV File.md:478 | [1.1, 2.5] | - | unsupported_or_unmapped |
| hdc | wedge | SI units (kg, m, kPa, N); angles degrees; engine RPM; Wedge adjustment; default=0 | HDV File.md:237 | [0.0, 1.0] | - | unsupported_or_unmapped |
| hdc | wedgepushrod | SI units (kg, m, kPa, N); angles degrees; engine RPM; Each round of wedge changes rear-left jacking screw by this amount (0.0 to disable, use Rules to allow FR  | HDV File.md:117 | [-0.0005906976744, 0.0] | - | unsupported_or_unmapped |
| hdc | wedgerange | SI units (kg, m, kPa, N); angles degrees; engine RPM; Rounds of wedge | HDV File.md:115 | [-14.4009, 81.0] | - | unsupported_or_unmapped |
| hdc | wedgesetting | SI units (kg, m, kPa, N); angles degrees; engine RPM | HDV File.md:116 | [0.0, 40.0] | - | unsupported_or_unmapped |
| hdc | wedgetime | SI units (kg, m, kPa, N); angles degrees; engine RPM; Time to adjust wedge; default=3.5 | HDV File.md:271 | [0.0, 3.5] | - | unsupported_or_unmapped |
| hdc | wheeldrive | SI units (kg, m, kPa, N); angles degrees; engine RPM; Which wheels are driven: REAR, FOUR (even torque split), or FRONT | HDV File.md:772 | - | - | safe_direct_transfer |

Out-of-envelope keys are reported as warnings, not as proven unit conversions; see `physics_compat_report.py --json` for per-key source/target ranges, source families, source-only keys and the complete key matrix.

# Vehicle conversion and animation

- `.hdv` → `.hdc`: 233 shared keys; `convert_hdv_to_hdc()` preserves template
  comments, CRLF and GTR2-only keys. CLI: `--hdv-to-hdc`.
- ANI: 7,489 Object blocks and 1,576 Motions groups decoded; `validate_ani`
  checks bindings; `validate_ani_assets` resolves 1,652/1,652 stock references;
  conversion preserves the GTL Anderstorp reference set.
- FXM TRS keyframes decode; in-game playback untested.
- Variant teams rely on `.cas` `SearchPath` entries for shared meshes
  (declaration order, direct files only) and on `.hdc` `TireBrand` for a shared
  `.tyr`; both are now resolved conservatively (first matching search dir /
  unique corpus payload only).
- `.eng` / `.grb` value transfer: `text_convert.convert_phys_config()` replaces
  repeated-key blocks (`RPMTorque` torque curves; `ratio`/`bevel` tables within
  `[GEAR_RATIOS]` and `[FINAL_DRIVE]`) with the source's full set of lines and
  value-replaces single shared keys. Template-only keys, comments, section
  headers and CRLF are preserved. All corpora use 250-RPM torque grids with a
  car-specific maximum (33..45 points), so curves are transferred wholesale
  rather than resampled. 146 Race07 `.eng`/`.grb` files are JCA-wrapped and are
  decrypted transparently with `media_tool.decrypt_jca_text()`. CLI:
  `--phys-to-template`.

- **Independent physics checks**: `vehicle_physics_checks.py` derives power,
  per-gear theoretical speed, acceleration, suspension frequency and braking
  from transferred values. `.grb` files are selectable ratio pools: the fitted
  gears are `GearNSetting` indices into the flat `[GEAR_RATIOS]` list (verified
  in-range and strictly descending on all 44 Race07 cars with gear files), and
  `FinalDriveSetting` indexes `[FINAL_DRIVE]` with first-entry fallback when
  out of range. Taking the first pool entries had produced six near-identical
  F3000 ratios; the corrected set is 2.833 → 1.158 (257 km/h top gear).
  Converted Amazon: 200.6 hp derived vs 200 declared (0.3% error), 224.6 km/h
  top gear, no warnings; source torque curve and pools preserved.

Sources: `text_convert.py`, `simbin_text_tool.py`, `anm_format.py`,
`vehicle_physics_checks.py`.

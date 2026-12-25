# Planner report — 2026-12-25 (0x51d61f and Level 5 breadth, final for this cycle)

Status: the 0x51d61f monitor-slot crash on NT2003 and BassProShops500 has no identified root
cause after the full isolation series below. Level 5 breadth is not met. A final decision
point is recorded; the worker is not blocked on anything only the user can provide.

## Commits since the last planner report (verified, tree clean)
- 85684fda  Gate name source traced to car-load routine (body lookup returns body for the control car).
- 8738ba4a  Corrected: the body node source is the CAS Instance line; earlier rename missed the team folder.
- fe68f6b9  Valid 'body' gate-flip (gate now OFF) still crashes at 0x51d61f; gate rejected as cause.
- f62f5913  HATTarget removal invalid (empty-HAT crash, 0x45c793).
- 7f6e8d0e  Skybox-instance removal does not fix 0x51d61f; skybox rejected.
- d6913dfe  Gate 0x947e48 static writer search exhausted; watchpoint run needed.
- 80ffbd28  Tools: write-watch logs eax/esi/ecx/edx; gate 0x947e48 = named-node 'body' lookup (confirmed, two live runs).
- 55c8b845  Tools: ptrace hardware write-watchpoint for GTR2 (gate writers named: zero-fill + [esi+0x18a8] store).
- b92c0bf9  0x51d61f minidump symbolised: monitor-update global 0x956960 slot read, gated by 0x947e48.
- a4ba8aca  Gate 0x947e48 has no direct writer (16 reads); struct-base writer needed.
- 8f5f55a6  Slot-writer watchpoint at launch: 0 hits; ptrace DR watch not sufficient.
- 7f39202a  Tools: execute-watch mode; gate chain traced to car-load routine 0x457xxx.
- 6b8b30ea  Gate name source traced to car-load routine; body lookup returns body (control car always has it).
- d196113c  Valid 'body' gate-flip (gate now OFF) still crashes at 0x51d61f; gate rejected as cause.
- f62f5913  HATTarget removal invalid (empty-HAT crash).
- 7f6e8d0e  Skybox-instance removal does not fix 0x51d61f; skybox rejected.
- b9c77a7a  Candidate list corrected (control-car test already done).
- 15e5b9ac  0x51d61f rejected for Max Vehicles 28->1.
- 4e6e4e78  BassProShops500 valid isolation: session GDB ruled out for 0x51d61f; track content remains.
- 432562bc  BassProShops500 AIW isolation: stock AIW still 0x51d61f; AIW ruled out.
- 9b387ab4  0x51d61f GarPos hypothesis family rejected on BassProShops500 (team0 and all teams).
- 0ebbf5c5  Gate name source traced to car-load routine; body lookup returns body.
- 8738ba4a  Corrected: body node source is the CAS Instance line.
- fe68f6b9  Valid 'body' gate-flip (gate now OFF) still crashes at 0x51d61f; gate rejected.
- f62f5913  HATTarget removal invalid.
- 7f6e8d0e  Skybox-instance removal does not fix 0x51d61f; skybox rejected.

## 0x51d61f — full isolation series (all REJECTED or INVALID)
BassProShops500 (track + control car, all variants):
- converted GDB baseline: crash.
- stock-Anderstorp GDB with matched names: crash (session keys ruled out; confound: CRLF->LF rewrite).
- Max Vehicles 28->1: crash.
- team-0 GarPos on a floor: crash. All GarPos on a floor: crash.
- pit-floor HATTarget on extra6/extra7: crash.
- stock AIW: crash.
- series tyres: tyre error removed, crash unchanged.
- gate 0x947e48 (body node present): valid run, gate OFF, crash unchanged.
- HATTarget removal: INVALID (empty-HAT crash, different failure mode).
- skybox instance removal: crash unchanged.
NT2003: spawn-origin GarPos: crash.
NT2004 BassProShops500 pit-HAT: crash (extra6/extra7, 2 remaining uncovered).

## What the minidump says (inferred)
The monitor routine at 0x4338b0 runs only when 0x947e48 != 0 (gate set). It then calls the
monitor-slot loop 0x51d550, which dereferences [driver+0x4010+0xfc*i] for 4 slots; all four
are null at crash time. The crash happens on the FIRST slot read (slot 0), at
static 0x51d61f. The gate being SET (body present) does not prevent the null read.
The gate being OFF (valid run) also does not prevent the null read.
So the writer of the slots is the real question, and the ptrace DR watchpoint did not fire
(0 hits in two attempts, including one armed at launch).

## Static root-cause status
- The slot writer chain is 0x57f930 -> 0x45dec0 / 0x45de40 (knowledge/topics/gtr2-runtime-re.md).
- 0x947e48 has no direct store (16 reads). Written via struct field or pointer.
- The 0x442964 setup function takes the 'body' node name from the car's CAS Instance line;
  the CAS rename did not flip the gate (lookup from another source).
- The gate name source is now traced to the car-load routine 0x457xxx; the lookup returns
  'body' for the control car (gate ON on every BassProShops500 run).

## Decision needed from the planner
The isolation series has exhausted the cheap single-variable candidates. Remaining options:
(a) Build a different tracer (e.g. a Wine/ptrace log of all writes to the monitor object region
    0x956960+0x4010, or a breakpoint on 0x57f930's entry with its return value logged).
(b) Accept 0x51d61f as an unresolved runtime blocker and pivot to the global-material
    question (UNIVERSAL / ROAD_v2 / WC_DRIVER_ARMS) or the menu-stage crash (F1 2001 / NSR).
(c) Continue the isolation series with the TRK mesh list (remove non-HAT meshes one at a time),
    which is the last cheap candidate but is many runs.

Recommendation: (b) first (offline, no runtime budget), then (a) if the planner wants 0x51d61f
closed. The worker will take (b) next unless directed otherwise.

## Other open items (unchanged)
- F1 2001 Arrows and NSR 2004 CTS menu-stage crashes (owner of the freed pointer unidentified).
- Global-material failures: Top Race (ROAD_v2), F1 2000 (WC_DRIVER_ARMS), NT2003 (UNIVERSAL).
- Level 5 not passed for NT2004, NSR, F1 2000, F1 2001.
- Wave 1 docs refresh done (conversion-matrix.md + simulator-coverage.md).

# Reverse-engineering playbook

Concrete techniques that produced verified decoders in this project, distilled
from the RaceGMT breakthrough (a container-only format became 574 convertible
meshes) and the preceding negative results. Apply these in order when facing a
new binary format or an undecoded field. The full experiment log is
`docs/open-issues-research.md`; verified findings are in
`docs/format-findings.md`.

## 1. Start from near-duplicate assets, not raw statistics

Find two files that are the same asset with a small intentional difference
(a shifted instance, a wet variant, a different LOD). Diff them and look at
where the differing bytes land. In RaceGMT, `PEOPLE_STAND_01` vs `02` put every
difference on a **36-byte grid**, which exposed the record stride after byte
histograms and float plausibility scans had failed. Same-size pairs are even
better: `race_gmt.diff_strides()` grew out of this.

**Apply next:** CUBE MTS 4.10/4.20 meshes, HAT files with the same layout
signature, replay files of the same session.

## 2. Decode counts and ordinals first

In an unknown table, the first fields worth decoding are the ones that *count*
or *order* things. The opening RaceGMT records had a group field and a
sequential ordinal; group counts 8/12/8/14/6 times three matched submesh vertex
counts 24/36/24/42/18 exactly, which is what resolved what the u16 indices
addressed. In HAT, the three header counts unlocked the grid and record table.

**Rule:** if a field is monotonic, small, and repeats per record, test it as an
ordinal or count before treating it as data.

## 3. When you fit a constant, search the file for it

A least-squares fit of RaceGMT's column 0 gave `0.1805*x + 0.9836*y`. Dumping
the bytes immediately after the records showed those exact coefficients stored
on disk as `[cos, 0, sin, 0]` per record, upgrading a 4.5e-4 approximation into
an 8e-6 exact decoder (`read_texture_axes()`). A clean fitted constant usually
means the producer stored it somewhere — go find it.

**Apply next:** GMT `f0` family associations, replay `small_b` and u16 units,
HAT's opaque per-record u32.

## 4. When coverage is low, inspect one failing file and name the assumption

Track a coverage number after every change (RaceGMT went 11 → 34 → 69 → 231 →
574 files). Each jump came from finding a specific over-strict assumption by
opening one failing sample:

- required an opening triangle table — absent in some files;
- required padding to be exactly zero — really ~1e-7 or 0.006;
- required a horizontal axis — it is a **unit normal**, including `(0,1,0)` for
  upward faces;
- required index count == vertex count — they are triangle lists, often 1.5x.

Relax to the *actual* invariant and re-measure. Do not accumulate special cases
for individual files; that produces a decoder that works on the corpus you
happened to inspect and nowhere else.

## 5. Use distribution-preserving controls for every statistical hit

A plain shuffle keeps the multiset and therefore cannot test whether a value
distribution is special. It created a false f0/material signal. Use:

- byte shuffle preserving the histogram (HAT phase test, node-index windows);
- fresh random-u32 baseline (replay packed-u16 "small float" test);
- shuffled column values within each mesh (f0 extra-stream pattern).

Record the control number next to the observed number; a result without a
control is a hypothesis, not a finding.

## 6. Decode only what the target format needs

RaceGMT converted without decoding column 4: positions, UVs, indices and
computed normals were sufficient. Ask which fields the target writer actually
reads, decode those, and leave the rest documented as unassigned. This avoids
spending weeks on a field that does not block conversion.

## 7. Reuse a validated writer

`to_gtr2_gmt()` feeds decoded RaceGMT data into `vrl_to_gmt.build_gmt()` rather
than implementing a new GMT writer. Conversion is usually *decode + adapt + feed
into an existing verified path*, not a from-scratch serializer.

## 8. Preserve the original bytes

Keep the raw blob in `Entry.data` and add decoded views (`Entry.decoded`,
`read_racegmt_submeshes()`). Round-trips stay byte-identical while new
capabilities are layered on top. Never edit a source file in place to "fix" it.

## 9. Lock in each gain with a full-corpus test

Every decoder now has a corpus-wide full-tier test (e.g.
`test_racegmt_corpus_converts_to_gtr2`: 574 decoded == 574 converted). Coverage
assertions make silent regressions visible and force the next investigator to
confront the same invariants.

## 10. Distinguish "must convert" from "can copy"

Before building a converter, measure identity against the target corpus. GTL
25/26 and BMW 26/26 same-name `.gmt` files are byte-identical to GTR2 (copy is
safe), while every shared text config differs. Race07/Volvo meshes are not
identical. A cheap hash comparison can eliminate most conversion work.

## Other big wins and what they teach

The RaceGMT decode is not the only case where a small structural insight
unlocked a whole family. These are worth applying deliberately elsewhere.

### Sandbox substitution — never symlink a directory you will modify

While testing converted track files, a sandbox directory was a **symlink into
the read-only GTR2 install**. Running `rm`/`cp` inside it modified the
reference install itself, and a "restore" `ln -s <same path>` created
self-referential symlinks. Two stock `NTHockenheim` files were damaged before
the mistake was noticed (tests failed with `ELOOP` and corpus mismatches).
They were restored from another local GTR2 install, but byte-identity with the
originals cannot be proven.

**Lesson:** before substituting files in a sandbox, verify with `ls -ld` that
every directory you will write to is a **real directory**, not a symlink into
a corpus. Build the overlay top-down: real directories for anything mutable,
symlinks only for read-only leaves. Never run `rm`/`cp` inside a symlinked
corpus path, even for a "controlled" experiment. Prefer copying whole event
directories into `/tmp` before editing.

### HAT node stream — exact EOF beats statistical enrichment

The HAT framing took several sessions to close. The lessons generalise well.

1. **Read the whole consumer function, past the validation branch.** The reader
   at GTL.exe `0x451080` checks `[-2, 2]` early, and an initial partial
   disassembly stopped there, producing the plausible-but-wrong conclusion
   "the control byte is the child-node count." The decisive logic is **after**
   the check at `0x451183`: controls `0/1/2` read one extra byte and then
   **recurse twice**, while only `-1/-2` read 34-byte leaf records. Always
   disassemble to the `ret`, not just to the first recognisable constant.
2. **A strong statistical hit is a licence to continue, not a result.** A
   permutation-controlled scan found 1,217 framed headers vs 1 shuffled — a
   1,217x enrichment that proved the *framing* real but said nothing about the
   *grammar*. A sequential walk then died at group 10. Both facts were true;
   the enrichment could not distinguish "right frame, wrong tree shape."
3. **Demand an exact structural oracle.** The breakthrough criterion was not a
   better correlation but a walk that consumed the body **exactly to the last
   byte**, with no leftover and no skipped bytes. For any variable-length /
   recursive format, "parsed N bytes out of N" is far stronger evidence than
   any hit rate. Add the inverse check: a seeded byte-shuffle must fail.
4. **Use every independent count in the header as a cross-check.** Once the
   walk worked, leaf count matched declared `count[0]` and group count matched
   `count[1]` on 129/129 files. Two orthogonal header fields confirmed the
   grammar *and* revealed their semantics, at zero extra experimental cost.
   If your parse yields counts, compare them to every count the format stores.
5. **Require byte-exact re-serialization.** Recording the tree (`leaf` vs
   `branch` with the header u32s and nibble byte) and emitting identical bytes
   on 129/129 files proves nothing was silently discarded. A parser that
   skips unexplained bytes can "succeed" on a wrong grammar; a serializer
   cannot.
6. **Do not promote framing to semantics.** Byte-exact round-trips say we can
   *carry* a HAT, not that we can *author* one. The leaf index fields, the
   nibble byte's meaning, and the point-query algorithm remain unassigned, and
   no game has accepted a regenerated HAT. State that boundary explicitly.
7. **Byte-pattern searches need alignment and byte order checked.** A nearby
   investigation concluded a submesh magic was absent because it searched
   4-byte-aligned offsets for `3d 00 40 20` instead of unaligned
   `3d 40 00 20`. Two independent mistakes masked a real header. When a
   negative result "proves" a structure is missing, repeat the scan at byte
   granularity and in both byte orders before recording it.

### F1 2000 type-2.5 BMPs — undercounted member sizes
315 "undecoded" BMPs stored a zlib stream at offset 30 whose final **14 bytes
were written past the declared `zsize`**, in the gap before the next member.
The same pattern had already been found independently in SCGT `AMBC.BMP`
(trailing 5 bytes past the declared size). **Lesson:** when a member's data
does not decompress or validate, inspect the bytes immediately *after* its
declared boundary before concluding the payload is encrypted or unsupported.
Generations of ISI archives undercount trailing bytes.

### rF1 semantic bridge — structural ≠ semantic conversion
A structural old→new GMT bridge produced valid-looking files but failed
`validate_conversion` on 0/150 multi-submesh sources; the semantic bridge
preserving every submesh passed 150/150 and 253/253 archived members.
**Lesson:** a converter that preserves byte structure can still lose the
semantics the target engine needs. Validate with an independent reader and
test multi-object cases specifically — single-object samples hide the bug.

### GTL→GTR2 container layer — derive rules from the target corpus
Every rewrite (`.gtl`→`.gtr`, `teammaps.gtl`→`teammaps2.gtr`, `Misc.gtr`
insertion, CRLF preservation) came from counting what 25 GTL and 34 GTR2 TRKs
actually contain, not from assumed equivalence. **Lesson:** enumerate the
target corpus's invariants first; the conversion rules are usually the minimal
set that makes source files satisfy them.

### HAT position matching — stable keys beat record order
Same-layout HATs from different games have <1% identical records by index, yet
91–98% of `(x,z)` sample positions match with near-identical heights.
**Lesson:** when two versions of a dataset appear incompatible, look for a
stable spatial or semantic key before declaring the data untransferable. Order
and identifiers are often regenerated; positions are not.

### JCA text configs — accept alternative syntax markers
Section-only configs (`Tweak { }` with no `=`) were rejected by a detector that
required `=`. **Lesson:** a heuristic tuned on one corpus can reject valid
variants of another. Check the *negative* cases in the source corpus, and
share the predicate between the detector and the decoder so they cannot drift.

### Full-suite failures — check for stale expectations first
Two full-tier failures turned out to be assertions written before legitimate
parser improvements (v1.05 replay validation; broadened stream extraction).
**Lesson:** when a long-running suite fails, reproduce the assertions and ask
whether the *expected value* is obsolete before hunting a regression. Record
the new baseline beside the test.

### Material validator — baseline in the target corpus
`validate_materials` flags ~2% of native GTR2 meshes too, so its warnings are
advisory. **Lesson:** run any diagnostic on the target corpus before treating
its output as evidence of a conversion defect; otherwise you chase false
positives that the target game itself contains.

### Copy-vs-convert measurement — eliminate work before doing it
GTL 25/26 and BMW 26/26 same-name GMTs are byte-identical to GTR2, while every
shared text config differs. **Lesson:** hash-compare against the target corpus
first. A cheap identity check can remove most conversion work and tells you
which families actually need a converter.

Before designing an experiment, check `docs/negative-results-index.md` for
rejected hypotheses in the same area; do not rerun substantially equivalent
tests without materially new evidence.

Before designing an experiment, check `docs/negative-results-index.md` for
rejected hypotheses in the same area; do not rerun substantially equivalent
tests without materially new evidence.

## Explaining a trace message from a stripped binary (2026-12-13)

When a runtime trace line needs an explanation and no source is available:

1. **Find the string** in the executable: `data.find(b"<message text>")`.
   Readable text survives in any binary.
2. **Map file offset to virtual address** using the section table
   (`objdump -h exe`): `va = section_vma + (offset - section_file_offset)`.
3. **Find the code that references it**: scan the code section for the
   address as a little-endian 4-byte immediate (`struct.pack("<I", va)`).
   Each message should yield a small cluster of hits in one function.
4. **Disassemble around the hits** (`objdump -d --start-address=...
   --stop-address=... exe`) and read the branch structure like a flowchart
   (compare, test bits, jump, push string, call logger).
5. **Corroborate with neighbours**: the same block usually pushes the source
   file name (`..\Source\vehload.cpp`) and line numbers, which tie the
   assembly to the trace line.
6. **Cross-check with an open-source same-family recreation** if one exists
   (`$AGENTSHARE/isimotor/Open-rFactor` is a source recreation of rFactor,
   same ISI engine family). It documented the RPM-torque warning directly;
   for other messages it has no code, so the binary reading stands alone.
7. **State only what the assembly supports**, and label inferences as such.
   Worked example: `vehload.cpp 387/392` are debug-level direction
   indicators - the code compares a per-axis float to zero and prints the
   `+axis` or `-axis` message accordingly. An earlier claim that they were a
   "sign-convention self-check" was inference, not code behaviour, and was
   withdrawn after reading the disassembly.

## Documenting binary debugging, RE, and disassembly (mandatory policy)

Debugging, disassembly, and reverse-engineering knowledge about EXEs or other
binaries is **cumulative project capital**: it should grow into a reference
that future sessions can extend, potentially toward complete reverse
engineering. Do not leave it only in scratch scripts, logs, minidumps, or chat.

For every binary investigation, record in an indexed `knowledge/topics/` topic
(for GTR2 runtime findings see [`gtr2-runtime-re.md`](../knowledge/topics/gtr2-runtime-re.md)) and
cross-link `docs/format-findings.md` / `docs/negative-results-index.md`:

1. **Target identity** — binary name/version/PE kind/image base/size/SHA-256 if
   available; note exact source copy or read-only corpus location (never commit
   game binaries).
2. **Address convention and load base** — report PE VA/RVA and file offsets,
   and the formula `loaded = module_base + (PE_VA - image_base)`. Do not assume
   a fixed loaded base: GTR2/PE binaries can load at varying addresses (observed
   GTR2 bases `0x650000`, `0x710000`, `0xb50000`, `0x2e0000`). Parse the
   minidump module list or `/proc/<pid>/maps`; a wrong delta silently points at
   the wrong function.
3. **Method/tools and reproducibility** — exact helper/disassembler/minidump
   commands or script paths, minidump/trace filenames, run conditions, and
   stock-vs-converted controls.
4. **Verified facts vs inference** — field offsets/types/formulas, function
   sites and calling conventions, branch conditions, call chains, struct maps,
   memory-layout diagrams, and matching stock/comparison evidence. Label
   unknowns/open questions explicitly.
5. **Experiments and negatives** — what was tried, constants/bounds, controls,
   rejected hypotheses, and crash signatures; preserve reproducible evidence
   and update `docs/negative-results-index.md` for dead ends.
6. **Index and cross-link** — add/update the `knowledge/INDEX.md` row and
   related format/runtime docs; keep a reusable helper or test if the analysis
   encodes durable logic.

## Repeatable loop

1. Pick a source format and a target field the writer needs.
2. Find near-duplicate samples; diff for strides.
3. Decode counts/ordinals and the table layout.
4. Fit suspicious constants, then hunt for them in the file.
5. Measure a coverage number; open one failing sample per plateau.
6. Relax exactly one over-strict assumption; re-measure.
7. Run a distribution-preserving control on any correlation.
8. Feed the decoded data into an existing verified writer.
9. For variable-length formats, require an exact end-of-buffer walk and a
   byte-exact round-trip; check any counts the parser produces against every
   count the header declares.
10. Add a full-corpus regression test and document the verified facts plus the
   remaining unknowns.

## Worked example of steps 5/7 (f0 vs previous mesh size)

Probe: is the mesh-1+ f0 low byte the previous mesh's vertex count minus two?
On 3,002 mesh pairs it matched 32.3% of the time versus 10.4% for a seeded
shuffled control — a real but partial association, **not** a decoder. This is
the form a result should take before anyone claims a rule: observed rate,
control rate, sample count, and an explicit non-claim.

Follow-ups that did **not** sharpen it, so do not repeat them: cumulative
vertex count of all preceding meshes only reaches 31.6% (vs 1.1% shuffled),
so the quantity is the immediately preceding mesh, not a running total;
splitting by previous mesh's stream2/stream3 presence, vertex-count >255, or
the 1-vs-2 offset by any tested mesh property gives nearly even splits. The
signal is real but partial, with no known exact rule. A further split shows `high == low+1` in only 46.8% of the matching
subset (40.2% overall), so the high byte is not a simple successor of the low
byte either. Simple material-name properties (name length, first character,
character-code sum, vowel count) also match at chance level (~3-4%, same as
shuffled controls), so f0 is not a trivial string-derived metric.

## Wine 11.22 new-WoW64 GTR2 breakpoints (2026-12-16)

Standalone Wine 11.22's new-WoW64 maps PE32 `GTR2.exe` sections at a
randomized lower base (not PE ImageBase 0x400000). To attach host `gdb`:
find the runtime delta per process by scanning `/proc/PID/mem` for the `.text`
signature (file offset 0x400 == PE VA 0x401000), compute `runtime = PE VA +
delta`, attach `gdb -p PID -batch -x script`, `set architecture i386:x64-32`,
and handle `SIGUSR1/SIGUSR2/SIGCHLD/SIGPIPE/SIGWINCH/SIGALRM` `nostop noprint
pass`. Put Python `gdb.Breakpoint` classes at `delta+PE_VA`; read registers/
stack/memory in `stop()` and return False to continue. Observed deltas
`-0x2a0000` and `-0x240000` in two runs — never hardcode runtime addresses.

### Distinguish call sites before tracing similar HAT queries

When a runtime crash follows a query returning NULL, distinguish each static call/store pair before treating a captured return as the writer for the faulting consumer. For GTR2, the v4 one-shot at `0x58053c` did not match the later reader parent; static disassembly found a separate four-wheel caller at `0x57f977/0x57f97e`. Validate caller reachability and same-process object identity. Avoid repeated GDB auto-resume at Wine breakpoints when a prior run showed the debugger itself faulting; prefer a safe one-shot/detach or another non-auto-resuming method. Evidence: `knowledge/topics/gtr2-runtime-re.md`.

For PE32 modules observed through Linux `/proc/<pid>/maps`, do not estimate
the image base as `mapping_start - file_offset` across arbitrary mappings.
PE raw file offsets and RVAs differ by section, so a plausible-looking value
can still place breakpoints at invalid addresses. Map the file offset through
the target PE section's `PointerToRawData` and `VirtualAddress`, then verify
the resulting base against an independent module list (for example, a
minidump). The Kroger v6 NSR capture at `0x51d61f` missed because its temporary
wrapper reported `0xbe0000` while the dump listed `0x230000`; that no-hit says
nothing about call-site execution. See `knowledge/topics/gtr2-runtime-re.md`.

When interpreting archive-member precedence, trace both the *inner* member
scan and the *outer* archive-list traversal, then verify how the relevant
CAS/TRK parser inserts handles and whether the target asset loader reaches
that file-open path. The stock GTR2 static path at `0x5ecaf0` chooses the
first matching member within one archive; `0x5d9e35` chooses the first
matching archive in list order, but neither proves CAS line order or texture
and mesh applicability. See `knowledge/topics/gtr2-runtime-re.md`
§2026-12-30; retain ambiguous conversion results until a scoped caller or
runtime discriminator closes those gaps.

When a runtime log prints a global-material name during a texture investigation,
separate three observations: the static error-string xref and caller path, OS
file-open probes, and archive-member reads. A string xref only establishes what
that code path formats; a successful archive-file open does not prove a member
was found, and failed loose-file probes do not prove no archive lookup occurred.
Use a pre-registered single-file intervention when practical, then state the
causal boundary explicitly. In the 2026-12-27 ATLN4 AMBC case, adding the
reconstructed bitmap loose removed the named error and allowed Restart, but
neither the `+file` trace nor the static xref identified archive-member lookup
or proved rendered texture fidelity. Record exact PE VA/RVA/file offsets and
resolve runtime addresses against the actual module base. See
`knowledge/topics/gtr2-runtime-re.md`.

For a relocated PE32 process, do not treat the mapped image's PE `ImageBase`
header field as independent proof of its live mapping base. Resolve the base
from a file-offset-zero map for the exact executable, verify an executable
section mapping using PE section RVA/raw-offset correspondence, and compare
the computed base with the live header before arming breakpoints. Validate
exact disk and live instruction bytes at each RVA. The 2026-12-28 Gothenburg
registration 1 failed before site checks by comparing a live header value
`0xb20000` to preferred disk base `0x400000`; v2 corrected this check but was
blocked before launch by the shared runtime-slot guard. See
`knowledge/topics/gtr2-runtime-re.md` for exact identity, addresses and status.

For converted-car null faults, connect the faulting pointer to its named
resource lookup before editing physics. In the 2026-12-30 F1 2002 case,
a one-line CAS diagnostic moved the first failure from `0x4bfa20` to
`0x44b748`; static disassembly then traced the second null to the
`fuel_tank` body lookup and matched it against source `.pm`, emitted `.sp`,
and 26 stock target `.sp` controls. The separately registered experiment
changed only those target body records while holding diagnostic CAS and
other inputs fixed; it advanced through Restart before the distinct
`0x51d61f` monitor-slot failure. Keep runtime base/RVA/section raw-offset
checks and restore
each private diagnostic artifact after its one-shot result. Details and
limits: `knowledge/topics/gtr2-runtime-re.md`.

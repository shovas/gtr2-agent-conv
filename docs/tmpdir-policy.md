# TMPDIR / scratch cleanup policy

## Policy

- **Use TMPDIR for disposable scratch only.** For this environment, prefer
  `$HOME/tmp` / `$HOME/tmp/opencode` (as configured in AGENTS). Do not use
  TMPDIR for artifacts we intend to keep across sessions.
- **Keep-worthy artifacts go outside TMPDIR.** Create a descriptive folder under
  `../` (repo-adjacent, outside the git worktree unless explicitly intended) for
  anything that should be retained: reports, curated evidence exports, reusable
  datasets, or handoff artifacts. Do not move large regenerable whole-game
  outputs there by default.
- **Cleanup grace period: 24 hours.** Files/directories under TMPDIR that are our
  scratch artifacts and are no longer needed may be deleted after a 24-hour grace
  period. Before deletion, confirm they are not referenced by active work,
  running jobs, or documented handoff paths that still need them.
- **Never delete blindly.** Do not remove files you did not create/identify as
  scratch, files with unclear ownership, active lock/temp files in use, or
  anything the user asked to keep. When in doubt, list candidates first.

## Review (2026-12-01)

TMPDIR root: `/home/matt_ollama/tmp` (26G total, dominated by `opencode/`).

### Moved to `../` keep folders

None. No TMPDIR artifacts were identified as irreplaceable long-term keepers.
Evidence worth retaining has been captured in repo docs (`docs/`, `knowledge/`).
Large whole-game outputs under `opencode/` are regenerable scratch; if a
specific report/manifest must be preserved, extract only the small
report/manifest files into a named `../` folder rather than moving full outputs.

### Deletion candidates (not deleted; older than 24h, appears scratch)

Top-level `/home/matt_ollama/tmp`:
- `.bun-1017-*.so/.node` (Nov 21-28) - bun runtime scratch, likely safe if no bun process uses them.
- `git-ssh-config-for-github-gtr2-agent-conv` (Nov 22) - small temp ssh config.
- `mas_tool_test/` (7.6M, Nov 21) - test scratch.
- `text-26112401.txt` (Nov 24) - small scratch text.
- `tmp*.gmt` (Nov 28-29) - small GMT scratch files.
- `tmp.bSN3bM0iUE/` (Nov 22, empty).
- `tools.unsorted.irrelevant/` (48M, Nov 21) - labeled irrelevant/scratch.

`/home/matt_ollama/tmp/opencode/` (selected large/old scratch; all older than 24h unless noted):
- `race07_whole/` (4.3G, Nov 29) - regenerable whole-game output; contains stale report/manifest evidence already referenced by docs.
- `gsc_whole/` (1.4G), `gsc_whole_proto/` (1.3G), `gsc_whole_one/` (161M) - regenerable GSC outputs.
- `rf1_whole/`, `rf1_whole_proto/` (430M each), `gtl_whole*` (375M each) - regenerable outputs.
- `stem-fix-check*`, `stem-determinism`, `encrypted-gmt-fix` (284-413M) - old check dirs.
- `GE-Proton8.tar.gz` (428M) - downloaded archive; keep only if still needed.
- Many `tmp*` dirs/files and old logs (Nov-Dec 1) - scratch; apply 24h grace.

### Not deletion candidates without explicit confirmation

- Anything currently referenced by active processes or recent handoff paths.
- `race07_whole/conversion-report.json` / `manifest.json` if needed as baseline evidence (extract before deleting directory).
- Any file whose ownership/purpose is unclear.

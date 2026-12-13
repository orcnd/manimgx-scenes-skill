# Test notes

## Iteration 1 (Sonnet, with and without skill)

The first attempt hit the account usage limit (HTTP 429) before any scene was written, for 0.25 USD.
It was re-run in full after the reset.

| Case | With skill | Without skill |
|---|---|---|
| bubble-sort-bars | 4/4 | 4/4 |
| surface-orbit | 4/4 | 4/4 |
| fix-overlapping-text | 4/4 | 3/4 (reviewed only the storyboard, not a frame of the fixed MP4) |

Executor cost: 1.03 USD. All runs really rendered with manimgx 0.1.1. Every with-skill run used
`render_check.sh` and opened its contact sheet and last frame.

Observations:
- The baseline is strong because `manimgx --help` itself teaches the inspect-then-render loop and the
  prompts ask for a check. Most assertions do not separate the two configs; the frame-review
  assertion in fix-overlapping-text does. The assertions are left unchanged: they match what a user
  would require.
- surface-orbit with_skill lost one render on CE's `add_fixed_orientation_mobjects`, which ManimGX
  lacks. This was added to `references/api-notes.md` and the SKILL.md troubleshooting table.
  Iteration 2 was not run: with_skill was already 100% and the fix is documentation only.

## Manual validation while building

| Case | Result |
|---|---|
| bubble-sort-bars | 10.9 s at 854x480; frames not blank; last frame shows 1 2 3 4 5, all green. |
| surface-orbit | First draft overflowed the frame (3D has no layout check). This was seen only in extracted frames and fixed with axis lengths and zoom=0.8. |
| fix-overlapping-text | `inspect` found 21 overlaps and the end frame showed text stacked at the centre. Fixed with to_edge/next_to/arrange; the re-render is clean. |

Bugs found during the build and fixed: ffmpeg `-sseof` writes no frame for ManimGX MP4s (the last frame
is now picked by index); `Graph(labels=True)` + `set_fill` hid the labels (now `family=False`);
`layout="tree"` raises on graphs with a cycle; light grey meshes wash out.

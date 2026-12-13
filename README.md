# manimgx-scenes

![demo](docs/demo.gif)

A Claude skill for making short explainer animations with [ManimGX](https://github.com/academa-labs/manimgx), the Rust/GPU animation engine with Manim Community Edition's Python API. It covers algorithm walk-throughs, function plots, 3D surfaces with an orbiting camera and STL/OBJ parts. The skill makes the agent plan the beats, render a low-resolution draft, pull frames out of the actual MP4, look at them, fix what is wrong, and only then render the final video. The aim: "the render finished" should never be taken to mean "the video is right". Text piled up in the centre, a surface spilling out of the frame and a black first second all render without errors.

## Install

Claude Code plugin marketplace:

```
/plugin marketplace add orcnd/manimgx-scenes-skill
/plugin install manimgx-scenes@manimgx-scenes-skill
```

With the skills CLI:

```
npx skills add orcnd/manimgx-scenes-skill
```

Manual: copy `skills/manimgx-scenes` to `~/.claude/skills/`.

You also need `pip install manimgx` (Python 3.13+) and ffmpeg (for frame checks and GIFs).

## Usage

- "Animate bubble sort on [5,2,4,1,3] with swaps highlighted, short draft MP4."
- "Show z = sin(x)·cos(y) as a 3D surface with the camera orbiting."
- "The text in my scene overlaps, fix it."
- "Make a 20 second clip of BFS on this graph and give me a GIF for the README."
- "Spin my bracket.stl around so I can drop it into a slide."

## How it works

1. Storyboard first: one line per beat with its duration, so the length is known before rendering and the check timestamps are known too.
2. Write the scene with relative layout (`to_edge`, `next_to`, `arrange`), starting from one of five worked examples in `assets/examples/` (bubble sort, graph BFS, function plot, 3D surface orbit, STL part orbit). All of them were rendered and checked.
3. Draft: `manimgx inspect` for ManimGX's own 2D layout check, then `scripts/render_check.sh` renders at 854x480/24 fps. It reports duration, resolution and frame count, extracts frames at chosen times (the last one by frame index, because ffmpeg's `-sseof` fails on these files), flags blank frames by grey-level spread, and builds one contact sheet.
4. The agent opens the contact sheet, writes down what it sees (overlap, clipping, end state, whether the 3D view moved) and fixes the scene with layout calls.
5. Final render at 1920x1080/60 fps when wanted, plus an optional GIF made with ffmpeg palettegen.

`scripts/mesh_load.py` loads ASCII/binary STL and OBJ files into `MeshMobject`, because ManimGX has no mesh file loader. `references/api-notes.md` lists the API differences and gotchas found while testing ManimGX 0.1.1.

### How this differs from the community "manimgx" skill

A short community skill (listed on skillsdirectory.com as NeverSight "manimgx", from learn-skills.dev) points the agent at `manimgx inspect`/`render` and the online docs. This skill adds:

- Checks on the encoded MP4 itself, not only ManimGX's storyboard: duration, resolution, blank-frame scores, the true last frame and a contact sheet, all from one script. This matters most for 3D, where ManimGX does no layout check.
- A planning step (beats and durations) before any code.
- Five rendered example scenes, an STL/OBJ loader and GIF export.
- Verified API notes kept in the skill, so it works offline and records traps the docs do not mention (graph labels vanishing on `set_fill`, `layout="tree"` refusing cycles, 3D axes overflowing the frame).

## Tests

Three cases, run with `claude -p --model sonnet` and graded by Sonnet. Every case renders a real video.

| Case | With skill | Without skill |
|---|---|---|
| bubble-sort-bars: bars, highlighted swaps, sorted last frame verified | 4/4 | 4/4 |
| surface-orbit: 3D surface, orbiting camera, pinned formula | 4/4 | 4/4 |
| fix-overlapping-text: repair a scene whose text piles up, re-render, review a frame | 4/4 | 3/4 |

Model: claude-sonnet via `claude -p --model sonnet`, one iteration. Sonnet without the skill does well
here: ManimGX's own CLI help is written for agents and the prompts ask for a check. The skill's
difference shows in how the check is done. Without it, the overlap fix was confirmed only from
ManimGX's storyboard, not from a frame of the encoded video. With it, all three runs extracted frames
from the actual MP4 with one script call.

Re-run with `claude plugin eval skills/manimgx-scenes`, with `manimgx` and ffmpeg on PATH.

## Credits and licence

MIT, see LICENSE. ManimGX is MIT-licensed by academa-labs (its native wheels bundle x264 and are GPL-3.0-or-later as a whole). Its API follows Manim Community Edition. This skill only calls ManimGX and does not include any of its code.

## Limitations

- Tested with manimgx 0.1.1 on macOS (Apple Silicon). The engine is young, so names may change.
- The visual review is done by the model looking at stills. It catches layout and end-state errors, not motion problems between the sampled frames.
- `mesh_load.py` has no material or colour import, and it thins meshes over 20k triangles by skipping faces. Decimate large CAD exports first.
- Voiceover (`self.say`) and the browser (Pyodide/WebGPU) build are not covered.

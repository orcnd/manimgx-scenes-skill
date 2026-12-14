<p align="center"><img src="assets/header.svg" alt="manimgx-scenes: a 3D surface on axes with a camera orbiting it, inside a film frame" width="100%"></p>

A scene can render without errors and still be wrong.
Text piles up in the centre, a surface spills out of the frame, the first second is black.
This Claude skill makes the agent plan the beats, render a draft, look at real frames from the MP4, and fix them before the final render.

It works with [ManimGX](https://github.com/academa-labs/manimgx), the Rust/GPU animation engine with Manim Community Edition's Python API.
The aim: "the render finished" should never be taken to mean "the video is right".

## On the programme

- Algorithm walk-throughs
- Function plots
- 3D surfaces with an orbiting camera
- STL/OBJ parts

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

## Cue lines

- "Animate bubble sort on [5,2,4,1,3] with swaps highlighted, short draft MP4."
- "Show z = sin(x)·cos(y) as a 3D surface with the camera orbiting."
- "The text in my scene overlaps, fix it."
- "Make a 20 second clip of BFS on this graph and give me a GIF for the README."
- "Spin my bracket.stl around so I can drop it into a slide."

## Why look at frames

<p align="center"><img src="assets/still-wrong.svg" alt="Three scenes that render without errors but are wrong: text piled in the centre, a surface spilling out of the frame, a black first second" width="100%"></p>

## The production loop

<p align="center"><img src="assets/production-loop.svg" alt="Storyboard, write, draft, look, final; problems found in the look step send the scene back to write" width="100%"></p>

| Step | What happens |
|---|---|
| Storyboard | One line per beat with its duration. The length is known before rendering, and so are the check timestamps. |
| Write | Relative layout (`to_edge`, `next_to`, `arrange`), starting from one of five worked examples in `assets/examples/`: bubble sort, graph BFS, function plot, 3D surface orbit, STL part orbit. All of them were rendered and checked. |
| Draft | `manimgx inspect` runs ManimGX's own 2D layout check. Then `scripts/render_check.sh` renders at 854x480/24 fps. |
| Look | The agent opens the contact sheet and writes down what it sees: overlap, clipping, end state, whether the 3D view moved. It fixes the scene with layout calls. |
| Final | 1920x1080/60 fps when wanted, plus an optional GIF made with ffmpeg palettegen. |

<details>
<summary>What render_check.sh reports, and the other helpers</summary>

- `render_check.sh` reports duration, resolution and frame count.
  It extracts frames at chosen times. The last one is picked by frame index, because ffmpeg's `-sseof` fails on these files.
  It flags blank frames by grey-level spread and builds one contact sheet.
- `scripts/mesh_load.py` loads ASCII/binary STL and OBJ files into `MeshMobject`, because ManimGX has no mesh file loader.
- `references/api-notes.md` lists the API differences and gotchas found while testing ManimGX 0.1.1.

</details>

## Next to the community skill

A short community skill (listed on skillsdirectory.com as NeverSight "manimgx", from learn-skills.dev) points the agent at `manimgx inspect`/`render` and the online docs. This skill adds:

| Added | Why it matters |
|---|---|
| Checks on the encoded MP4 itself | Duration, resolution, blank-frame scores, the true last frame and a contact sheet, from one script. Matters most for 3D, where ManimGX does no layout check. |
| A planning step | Beats and durations before any code. |
| Worked material | Five rendered example scenes, an STL/OBJ loader and GIF export. |
| Verified API notes in the skill | Works offline. Records traps the docs do not mention: graph labels vanishing on `set_fill`, `layout="tree"` refusing cycles, 3D axes overflowing the frame. |

## Dailies

<p align="center"><img src="assets/results.svg" alt="Sonnet test results: 100% with the skill, 92% without" width="100%"></p>

Three cases, run with `claude -p --model sonnet` and graded by Sonnet. Every case renders a real video. One iteration.

| Case | With skill | Without skill |
|---|---|---|
| bubble-sort-bars: bars, highlighted swaps, sorted last frame verified | 4/4 | 4/4 |
| surface-orbit: 3D surface, orbiting camera, pinned formula | 4/4 | 4/4 |
| fix-overlapping-text: repair a scene whose text piles up, re-render, review a frame | 4/4 | 3/4 |

- Sonnet without the skill does well here. ManimGX's own CLI help is written for agents, and the prompts ask for a check.
- The difference is how the check is done. Without the skill, the overlap fix was confirmed only from ManimGX's storyboard, not from a frame of the encoded video.
- With the skill, all three runs extracted frames from the actual MP4 with one script call.
- One with-skill run lost a render on `add_fixed_orientation_mobjects`, which ManimGX lacks. The fix is in the API notes; it was not re-run. See `results/notes.md`.

Re-run with `claude plugin eval skills/manimgx-scenes`, with `manimgx` and ffmpeg on PATH.

## Off camera

- Tested with manimgx 0.1.1 on macOS (Apple Silicon). The engine is young, so names may change.
- The visual review is done by the model looking at stills. It catches layout and end-state errors, not motion problems between the sampled frames.
- `mesh_load.py` has no material or colour import. It thins meshes over 20k triangles by skipping faces. Decimate large CAD exports first.
- Voiceover (`self.say`) and the browser (Pyodide/WebGPU) build are not covered.

## Credits

ManimGX is MIT-licensed by academa-labs (its native wheels bundle x264 and are GPL-3.0-or-later as a whole). Its API follows Manim Community Edition. This skill only calls ManimGX and does not include any of its code.

## License

MIT, see LICENSE.

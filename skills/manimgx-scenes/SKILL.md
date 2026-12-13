---
name: manimgx-scenes
description: Write, render and visually verify short explainer animations with ManimGX (the `manimgx` Python package, a Rust/GPU engine with Manim Community Edition's API), including algorithm walk-throughs (sorting, array ops, graph search), function plots, 3D surfaces with an orbiting camera, and STL/OBJ parts shown as meshes. Use this whenever the user wants an animation, explainer video, MP4 or GIF made with ManimGX or "manim" in a project where manimgx is installed, wants a scene rendered and checked, or says text or objects in a ManimGX/Manim scene overlap, run off screen or are unreadable. It plans beats, renders a low-resolution draft, extracts frames from the actual MP4 and looks at them before the final render. Not for 3b1b ManimGL (`manimlib`) projects, and not for plain matplotlib charts or static diagrams.
---

# ManimGX scenes

ManimGX renders Manim CE style Python scenes to MP4 with a Rust/wgpu engine. It bundles fonts, Typst
math and the encoder, so there is no LaTeX or Cairo to install. The traps are in the details:
the CLI is not Manim CE's (`-ql` does not exist), 3D scenes get no layout check, and a scene that
"ran without errors" can still be a black screen, a pile of overlapping text or a surface spilling
out of the frame. So the work here is: plan, draft, **look at real frames**, fix, then render final.

Verified API differences and gotchas: `references/api-notes.md`. Read it before writing 3D, graph or
mesh code, or when a CE habit fails.

## 0. Setup check (once)

```bash
manimgx --version || { python3.13 -m venv .venv && .venv/bin/pip install manimgx; }   # Python 3.13+
command -v ffmpeg ffprobe   # needed for frame checks and GIFs, not for rendering
```

`SKILL_DIR` below is the folder this file is in. The scripts need only bash, ffmpeg and numpy.

## 1. Plan the beats before writing code

Write a short storyboard first (in your reply or a comment at the top of the file). One line per beat:
what is on screen, what changes, how long. Example for a sort:

```
1. title + 5 bars appear                       1.5 s
2. each comparison: pair turns yellow          0.25 s each
3. each swap: pair turns red, slides           0.5 s each  (7 swaps)
4. sorted bars turn green, hold                1 s
total ~ 10 s
```

Why: timing is where explainers go wrong. Adding up the beats tells you if you are inside the
requested length before you render, and it tells you which timestamps to check later.

- One `Scene` class per beat group when the video is long (> 30 s) or has separate chapters; render
  them separately and join with ffmpeg concat. For a short clip one class is right.
- Total length = sum of `run_time`s (default 1 s per `play`) + `wait`s. Budget explicitly.
- Decide the layout zones up front: title at `to_edge(UP)`, main content centred and shifted down a
  little, captions or counters at `to_edge(DOWN)` or a corner. Things that appear later need a zone too.

## 2. Write the scene with relative layout

Never leave several mobjects at the default origin: everything created without a position lands at
the centre, which is the usual cause of "my text overlaps". Place every mobject relative to the
frame or to another mobject:

```python
title = m.Text("How a request is served", font_size=48).to_edge(m.UP)
subtitle = m.Text("from browser to database", font_size=32).next_to(title, m.DOWN, buff=0.2)
steps = m.VGroup(*[m.Text(s, font_size=30) for s in labels]).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.3)
steps.next_to(subtitle, m.DOWN, buff=0.5)
note = m.Text("...", font_size=28).to_edge(m.DOWN)
if steps.height > 4.5: steps.scale_to_fit_height(4.5)      # keep it inside its zone
```

- Frame: 8 units tall, 14.2 wide (16:9). Keep text inside about 7 x 13 to leave margins.
- Text widths: at `font_size=36` a 30-character line is about 7 units wide. Long text needs a smaller
  size, a line break, or `scale_to_fit_width(12)`.
- Objects that replace each other in the same zone should `FadeOut` the old one (or `Transform`)
  rather than stacking.

Worked patterns (all rendered and checked with this skill, in `SKILL_DIR/assets/examples/`):

| File | Shows |
|---|---|
| `bubble_sort.py` | bars + value labels in a `VGroup`, compare highlight, swap by `set_x` to slot positions, sorted bars turn green |
| `graph_bfs.py` | `Graph` with explicit positions, BFS layer by layer, edges and vertices recoloured, frontier text via `Transform` |
| `function_plot.py` | `Axes.plot`, axis labels, `ValueTracker` + `always_redraw` dot and readout |
| `surface_orbit.py` | `ThreeDScene`, `ThreeDAxes` sized to fit, `Surface` coloured by height, pinned formula, ambient orbit |
| `mesh_part.py` | STL/OBJ part via `scripts/mesh_load.py` into `MeshMobject(shade_in_3d=True)`, half orbit with `move_camera` |

Copy the closest one and adapt it rather than starting from a blank file.

### Algorithm scenes

- Keep the data and the mobjects in parallel lists and swap both when you swap (`bars[j], bars[j+1] = b, a`).
  Animating positions without swapping the list is the classic bug: the next comparison highlights the
  wrong bar.
- Record the x slot positions once (`slots = [b.get_x() for b in bars]`) and move to slots; relative
  shifts drift.
- Highlight first (short play), then act (swap/move), then un-highlight: three visibly separate states.
- Mark finished elements (green) so the end state is obvious in the last frame.

### 3D scenes

- Subclass `m.ThreeDScene`; set the view with `self.set_camera_orientation(phi=65*m.DEGREES, theta=-45*m.DEGREES, zoom=0.8)`.
- Orbit: `self.begin_ambient_camera_rotation(rate=0.5)` then `self.wait(5)` (rotation only happens
  while time passes), or `self.move_camera(theta=..., run_time=4)` for an eased, bounded orbit.
- Titles and formulas: `self.add_fixed_in_frame_mobjects(formula)` so they stay flat and readable.
- Size: give `ThreeDAxes` explicit `x_length/y_length/z_length` (around 6, 6, 3) and build the surface
  with `axes.c2p(u, v, f(u, v))`; default sizes overflow the frame once the camera tilts.
- `inspect` and `render` skip layout checks for 3D, so step 4 (looking at frames) is the only check.

### Parts and meshes

ManimGX has `MeshMobject(vertices, triangles)` but no file loader. Use the bundled one:

```python
import sys; sys.path.insert(0, "SKILL_DIR/scripts")   # or copy mesh_load.py beside the scene
from mesh_load import load_mesh
verts, tris = load_mesh("part.stl", size=4.0)            # centred, longest side 4 units; z_up=False for Y-up OBJ
part = m.MeshMobject(verts, tris, fill_color=m.BLUE_D, shade_in_3d=True)
```

`python SKILL_DIR/scripts/mesh_load.py part.stl` prints counts and the bounding box. Meshes above
20k triangles are thinned; decimate big CAD exports first.

## 3. Draft render

```bash
manimgx inspect scene.py SceneName        # fast: 2D layout problems with variable names and line numbers
bash SKILL_DIR/scripts/render_check.sh scene.py SceneName            # draft 854x480 @ 24 fps + checks
```

`inspect` exits 1 and lists problems such as `title (...) and steps[0] (...): texts overlap` with the
source line. Fix every listed problem before going further; they are real.

`render_check.sh` renders (or takes `--video file.mp4`), then prints:

```
duration=10.92s resolution=854x480 fps=24/1 frames=238 size=72K
frame .../frames_BubbleSort/f_00_t0.5.png t=0.5s stddev=12.7
...
frame .../frames_BubbleSort/f_04_t10.857.png t=10.857s stddev=40.8
contact sheet (frames left to right, top to bottom): .../frames_BubbleSort/contact_sheet.png
```

- Default timestamps: 0.5 s, 25 %, 50 %, 75 %, last frame. Pass `-t 2.5,6,end` to hit your beats
  (the storyboard from step 1 tells you where the interesting moments are).
- `stddev` is the grey-level spread of the frame. Under 3 is flagged `BLANK?`: nothing drawn yet, a
  fade still at zero, or a camera looking at nothing.
- Check the duration against the request now, not after the final render.

## 4. Look at the frames, then fix

Open the contact sheet with the Read tool (one image, all frames), and the last frame on its own when
the end state matters. Check, and write down what you saw:

- Every text readable: no overlap, nothing cut at the frame edge, not too small.
- The thing the animation is about is visible: bars present, the surface inside the frame, the
  highlight colour distinguishable.
- The end state is correct, read from the image (e.g. "final frame: bars 1 2 3 4 5, all green").
  State it from the frame, not from the code.
- 3D: two frames at different times show different views (the orbit happened) and nothing is clipped.

Fix with layout calls (`next_to`, `arrange`, `to_edge`, `shift`, `scale_to_fit_*`), not by
guessing coordinates. Re-run step 3 until `inspect` is clean and the frames look right. Two or three
rounds is normal.

When reporting, say what you checked and what you saw, with the frame paths. "Rendered successfully"
alone does not tell the user the video is right.

## 5. Final render and delivery

```bash
bash SKILL_DIR/scripts/render_check.sh scene.py SceneName --final -t end   # 1920x1080 @ 60 fps
bash SKILL_DIR/scripts/render_check.sh --video SceneName.mp4 --gif -t end  # adds SceneName.gif (480 px, 12 fps, palettegen)
```

Only do the final render when the user wants a final file; a draft is enough for "quick", "low res"
or "so I can check". Deliver the MP4 path (it sits beside the scene file), its duration and
resolution, and the frame you checked last.

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `No such option: -q` / `-p` | ManimGX CLI: `-r WxH --fps N`; no preview flag on render |
| Labels vanish when a graph vertex is coloured | `set_fill(color, family=False)` (the label is a child) |
| `The tree layout must be used with trees` | graph has a cycle; pass `layout={v: [x, y, 0], ...}` |
| Surface fills the whole frame | `ThreeDAxes(x_length=6, y_length=6, z_length=3)`, `zoom=0.8` |
| Camera does not move | ambient rotation needs `self.wait()` after it; default `rate=0.02` is tiny |
| `no attribute 'add_fixed_orientation_mobjects'` | not in ManimGX; use `add_fixed_in_frame_mobjects` |
| Mesh is a flat silhouette or white blob | `shade_in_3d=True`, mid-tone colour |
| Last frame not extracted | ffmpeg `-sseof` fails on these MP4s; `render_check.sh` selects by frame index |
| LaTeX package error | math is Typst via mitex; drop `\usepackage`/`\def`, use plain math |

# ManimGX API notes (verified)

Checked against `manimgx` 0.1.1 from PyPI on macOS with Python 3.13, by rendering every example in
`assets/examples/`. Items marked "docs" come from manimgx.academa.ai and were not separately tested.

## Install and CLI

- `python3.13 -m venv .venv && .venv/bin/pip install manimgx` (Python 3.13+). The wheel bundles
  fonts, the Typst math typesetter and the x264 encoder: no LaTeX, no Cairo, no system ffmpeg needed
  to render. (ffmpeg is still needed for this skill's frame checks and GIFs.)
- `manimgx render scene.py [SceneName] -r 854x480 --fps 24` writes `<SceneName>.mp4` **beside the
  scene file**, plus `<SceneName>.storyboard.png` (`-2.png`, `-3.png`... six pictures per sheet) and
  prints one line: `BubbleSort.mp4  10.85 s, 854x480 at 24 fps, 0.1 MB (rendered in 16.2 s)`.
- Default is 1920x1080 at 60 fps. There are no `-ql/-qm/-qh/-p/--format gif` flags: use `-r`/`--fps`,
  and make GIFs with ffmpeg (`scripts/render_check.sh --gif`).
- `-o out.mp4` renames the video. `--preset ultrafast` and `--crf` change encoding only.
- `manimgx inspect scene.py [-t 1.5,end]` runs the scene without encoding video, writes the
  storyboard and lists **2D layout problems**: overlapping texts, text clipped by the frame, lines or
  fills over text, tiny labels. It exits 1 when it finds problems. Each problem names the variable
  and source line, e.g. `title (Text 'How a request...') and steps[0] (Text '1. DNS...'): texts overlap`.
  `render` prints the same report after encoding.
- 3D scenes: `layout: not checked (a 3D scene)`. Overlap and clipping in 3D are only found by looking
  at frames.
- Times: a 7 s draft at 854x480 takes 15-50 s wall time on an Apple Silicon laptop, most of it
  start-up and typesetting. Inspect is not much faster on short scenes, but it skips encoding.
- `manimgx preview scene.py` opens a window that re-runs on save (docs). Not usable headless.
- Python API: `MyScene().render("out.mp4")` returns a `Film`; `m.config.pixel_width`,
  `pixel_height`, `frame_rate`, `background_color` are settable before rendering.

## Imports

- Both `import manimgx as m` (house style of the docs) and `from manimgx import *` work.
- Porting Manim CE code: replace `from manim import *` with `from manimgx import *`. The names match
  for everything used in the examples here.
- `m.np` exists in 0.1.1, but the docs say numpy is not re-exported: write `import numpy as np`.
- Deprecated CE names still work: `ApplyMethod`, `ScaleInPlace`, `MovingCameraScene` (maps to
  `Scene`, whose `self.camera.frame` can be animated).

## Frame and coordinates

- Frame is 8 units high and 14.22 wide at 16:9 (`m.config.frame_height/frame_width`), same as CE.
  With `-r 1080x1920` the short side stays 8 units, so a tall frame is 8 wide and about 14.2 high (docs).
- `to_edge`, `to_corner`, `next_to`, `arrange`, `arrange_in_grid`, `move_to`, `shift`,
  `scale_to_fit_width/height`, `set_x/set_y` all behave as in CE.

## Text and math

- `Text` and `MathTex`/`Tex` are set by Typst. LaTeX math is converted with mitex: ordinary math
  (`\sin`, `\frac`, `^`, `_`, Greek) works; custom packages and `\def` do not (docs).
- `MathTex("x={{y}}")` splits into parts like CE. `Text(t2c={...})` works.
- CJK text works in the native renderer (fonts ship as `manimgx-fonts-cjk`); the browser build does
  not support it (docs).

## Mobjects verified here

`Rectangle`, `Text`, `MathTex`, `VGroup.arrange`, `Graph` (with an explicit `layout={v: [x,y,0]}`),
`Axes.plot`, `Axes.get_axis_labels`, `ValueTracker`, `always_redraw`, `Dot`, `ThreeDAxes`
(`x_length/y_length/z_length`), `Surface` + `set_fill_by_value(axes=..., colorscale=[(color, value)...])`,
`MeshMobject`. Also present (by name, not rendered here): `Swap`, `CyclicReplace`, `BarChart`, `Table`,
`Matrix`, `Code`, `ImageMobject`, `SVGMobject`, `ArrowVectorField`, `StreamLines`, `TracedPath`,
`ImplicitFunction`, `Cube`, `Sphere`, `Cylinder`, `Cone`, `Torus`, `Polyhedron`, `Arrow3D`, `Line3D`.
Not present: `Text3D`.

## Differences that bit while testing

- `Graph(..., layout="tree", root_vertex=...)` raises `ValueError: The tree layout must be used with
  trees` if the graph has any cycle. Pass a position dict instead (it also lets you put BFS layers on rows).
- `Graph(labels=True)` vertices are `LabeledDot`s whose label is a child. `vertex.animate.set_fill(c)`
  recolours the label too and it disappears into the dot. Use `set_fill(c, family=False)`.
- `ThreeDAxes()` with default lengths plus a surface spanning the axes overflows a 16:9 frame at
  `phi=65°`. Use `x_length=6, y_length=6, z_length=3` and/or `set_camera_orientation(..., zoom=0.8)`.
- ffmpeg `-sseof` fails on ManimGX MP4s ("Invalid timestamps", no frame written), and seeking to
  `duration - 0.05` can land past the last frame. Select the last frame by index:
  `-vf "select=eq(n\,N-1)"`. `render_check.sh` does this.
- ffprobe reports a duration about 0.06 s longer than the render line (container padding). Use either;
  the difference does not matter for 5-30 s targets.

## 3D

- `class S(m.ThreeDScene)`; `self.set_camera_orientation(phi=, theta=, gamma=, zoom=, focal_distance=, frame_center=)`
  is instant; `self.move_camera(...same..., run_time=)` animates; `self.begin_ambient_camera_rotation(rate=0.6)`
  (radians per second, default 0.02 is barely visible) until `self.stop_ambient_camera_rotation()`.
- CE's `add_fixed_orientation_mobjects` (labels that face the camera but stay at a 3D point) does **not**
  exist; `ThreeDScene` has only `add_fixed_in_frame_mobjects`. Pin axis labels to the screen or leave them out.
- An ambient rotation only advances while time passes: follow it with `self.wait(n)` or plays.
- `self.add_fixed_in_frame_mobjects(mob)` pins titles/formulas to the screen. Position them
  (`to_corner`) before or after pinning; they do not rotate with the camera.
- `MeshMobject(vertices (n,3), triangles (m,3), fill_color=..., shade_in_3d=True)`: without
  `shade_in_3d` a mesh is flat-coloured and reads as a silhouette. There is **no STL/OBJ loader**;
  `scripts/mesh_load.py` reads ASCII/binary STL and OBJ into those arrays, centred and scaled.
- Light grey meshes wash out to white under the default light; mid-tone colours (`BLUE_D`, `GREY_C`)
  keep the shading visible.

## Not covered or not supported

- No GIF/WebM/PNG-sequence output from the CLI (MP4 only); use ffmpeg.
- Browser build (Pyodide/WebGPU, `npm install manimgx`): boolean shape ops (`Union` etc.) and CJK text
  do not work there (docs).
- Voiceover: `self.say(...)` and `add_sound` exist (docs); not tested here.

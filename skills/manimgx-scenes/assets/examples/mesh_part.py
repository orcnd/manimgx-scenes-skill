"""Pattern: show an STL/OBJ part and orbit the camera around it.
Run beside scripts/mesh_load.py, or put that folder on sys.path as below."""
import os
import sys

import manimgx as m

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from mesh_load import load_mesh  # noqa: E402

PART = os.environ.get("PART", os.path.join(os.path.dirname(os.path.abspath(__file__)), "bracket.stl"))


class PartOrbit(m.ThreeDScene):
    def construct(self):
        verts, tris = load_mesh(PART, size=4.0)
        part = m.MeshMobject(verts, tris, fill_color=m.BLUE_D, shade_in_3d=True)
        title = m.Text(os.path.basename(PART), font_size=32).to_corner(m.UL)
        self.set_camera_orientation(phi=65 * m.DEGREES, theta=-50 * m.DEGREES)
        self.add_fixed_in_frame_mobjects(title)
        self.play(m.FadeIn(part), m.FadeIn(title))
        self.move_camera(theta=130 * m.DEGREES, run_time=4)  # half orbit, eased
        self.wait(0.5)

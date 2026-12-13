import numpy as np
import manimgx as m


class SinCosSurface(m.ThreeDScene):
    def construct(self):
        axes = m.ThreeDAxes(x_range=[-3, 3, 1], y_range=[-3, 3, 1], z_range=[-1.5, 1.5, 0.5],
                            x_length=6, y_length=6, z_length=3)
        surface = m.Surface(
            lambda u, v: axes.c2p(u, v, np.sin(u) * np.cos(v)),
            u_range=[-3, 3], v_range=[-3, 3], resolution=(32, 32),
        )
        surface.set_fill_by_value(axes=axes, colorscale=[(m.BLUE, -1), (m.GREEN, 0), (m.YELLOW, 1)])
        formula = m.MathTex(r"z = \sin(x)\cos(y)", font_size=40).to_corner(m.UL)
        self.set_camera_orientation(phi=65 * m.DEGREES, theta=-45 * m.DEGREES, zoom=0.8)
        self.add_fixed_in_frame_mobjects(formula)
        self.play(m.Create(axes), m.Write(formula))
        self.play(m.Create(surface), run_time=2)
        self.begin_ambient_camera_rotation(rate=0.6)
        self.wait(5)
        self.stop_ambient_camera_rotation()

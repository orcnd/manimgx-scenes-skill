"""Pattern: plot a function on axes, then trace a moving point with a live readout."""
import numpy as np

import manimgx as m


class PlotSine(m.Scene):
    def construct(self):
        axes = m.Axes(x_range=[0, 2 * np.pi, np.pi / 2], y_range=[-1.5, 1.5, 0.5],
                      x_length=10, y_length=4.5, tips=False).to_edge(m.DOWN, buff=0.8)
        labels = axes.get_axis_labels(x_label="x", y_label="y")
        curve = axes.plot(np.sin, color=m.BLUE)
        title = m.MathTex(r"y = \sin(x)", font_size=48).to_edge(m.UP)
        self.play(m.Create(axes), m.FadeIn(labels), m.Write(title))
        self.play(m.Create(curve), run_time=2)
        t = m.ValueTracker(0)
        dot = m.always_redraw(lambda: m.Dot(axes.c2p(t.get_value(), np.sin(t.get_value())), color=m.YELLOW))
        readout = m.always_redraw(lambda: m.MathTex(f"x={t.get_value():.2f}", font_size=36)
                                  .next_to(title, m.DOWN))
        self.add(dot, readout)
        self.play(t.animate.set_value(2 * np.pi), run_time=3, rate_func=m.linear)
        self.wait(0.5)

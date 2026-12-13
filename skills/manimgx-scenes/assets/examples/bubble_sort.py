import manimgx as m


class BubbleSort(m.Scene):
    def construct(self):
        values = [5, 2, 4, 1, 3]
        unit, width, gap = 0.8, 0.9, 0.3
        bars = []
        for v in values:
            rect = m.Rectangle(width=width, height=v * unit, fill_color=m.BLUE, fill_opacity=0.9, stroke_width=0)
            label = m.Text(str(v), font_size=32).next_to(rect, m.UP, buff=0.15)
            bars.append(m.VGroup(rect, label))
        row = m.VGroup(*bars).arrange(m.RIGHT, buff=gap, aligned_edge=m.DOWN).move_to(m.DOWN * 0.5)
        title = m.Text("Bubble sort", font_size=44).to_edge(m.UP)
        self.play(m.FadeIn(title), m.LaggedStart(*[m.FadeIn(b, shift=m.UP * 0.3) for b in bars], lag_ratio=0.15))
        slots = [b.get_center()[0] for b in bars]
        n = len(values)
        for i in range(n - 1):
            for j in range(n - 1 - i):
                a, b = bars[j], bars[j + 1]
                self.play(a[0].animate.set_fill(m.YELLOW), b[0].animate.set_fill(m.YELLOW), run_time=0.25)
                if values[j] > values[j + 1]:
                    self.play(a.animate.set_x(slots[j + 1]), b.animate.set_x(slots[j]),
                              a[0].animate.set_fill(m.RED), b[0].animate.set_fill(m.RED), run_time=0.5)
                    values[j], values[j + 1] = values[j + 1], values[j]
                    bars[j], bars[j + 1] = b, a
                self.play(bars[j][0].animate.set_fill(m.BLUE), bars[j + 1][0].animate.set_fill(m.BLUE), run_time=0.15)
            self.play(bars[n - 1 - i][0].animate.set_fill(m.GREEN), run_time=0.15)
        self.play(bars[0][0].animate.set_fill(m.GREEN), run_time=0.15)
        self.wait(1)

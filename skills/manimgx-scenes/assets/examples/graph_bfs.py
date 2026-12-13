"""Pattern: breadth-first search on a small graph, visited nodes coloured layer by layer."""
import manimgx as m

EDGES = [(1, 2), (1, 3), (2, 4), (2, 5), (3, 6), (5, 6), (4, 7)]
# Explicit positions: layout="tree" refuses graphs with a cycle (5-6 here), and hand placement
# keeps the BFS layers on rows, which is the point of the picture.
POS = {1: [0, 2, 0], 2: [-2, 0.5, 0], 3: [2, 0.5, 0], 4: [-3, -1, 0], 5: [-1, -1, 0], 6: [2, -1, 0],
       7: [-3, -2.5, 0]}


class BFS(m.Scene):
    def construct(self):
        vertices = sorted({v for e in EDGES for v in e})
        g = m.Graph(vertices, EDGES, layout=POS, labels=True,
                    vertex_config={"radius": 0.3, "fill_color": m.GREY_D})
        g.scale_to_fit_height(5).move_to(m.DOWN * 0.4)
        title = m.Text("Breadth-first search from 1", font_size=40).to_edge(m.UP)
        queue_label = m.Text("frontier:", font_size=28).to_corner(m.DL)
        # A labelled vertex is a LabeledDot whose label is its child: set_fill(..., family=False) colours
        # the dot only. Without it the label takes the fill colour and vanishes.
        self.play(m.FadeIn(title), m.Create(g))
        seen, frontier = {1}, [1]
        queue_text = m.Text("1", font_size=28).next_to(queue_label, m.RIGHT)
        self.play(m.FadeIn(queue_label), m.FadeIn(queue_text), g.vertices[1].animate.set_fill(m.YELLOW, family=False))
        while frontier:
            nxt = []
            for u in frontier:
                for a, b in EDGES:
                    v = b if a == u else a if b == u else None
                    if v is not None and v not in seen:
                        seen.add(v)
                        nxt.append(v)
                        self.play(g.edges[(a, b)].animate.set_color(m.YELLOW),
                                  g.vertices[v].animate.set_fill(m.YELLOW, family=False), run_time=0.4)
                self.play(g.vertices[u].animate.set_fill(m.GREEN, family=False), run_time=0.25)
            frontier = nxt
            new_q = m.Text(" ".join(map(str, nxt)) or "(empty)", font_size=28).next_to(queue_label, m.RIGHT)
            self.play(m.Transform(queue_text, new_q), run_time=0.3)
        self.wait(1)

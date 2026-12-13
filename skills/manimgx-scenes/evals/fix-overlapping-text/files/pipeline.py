from manimgx import *


class Pipeline(Scene):
    def construct(self):
        title = Text("How a request is served", font_size=56)
        subtitle = Text("from browser to database and back", font_size=40)

        steps = [
            Text("1. DNS lookup", font_size=36),
            Text("2. TLS handshake", font_size=36),
            Text("3. App server", font_size=36),
            Text("4. Database query", font_size=36),
        ]
        note = Text("Most of the time is spent in step 4", font_size=36, color=YELLOW)

        self.play(Write(title), FadeIn(subtitle))
        for s in steps:
            self.play(FadeIn(s), run_time=0.5)
        self.play(Write(note))
        self.wait(1)

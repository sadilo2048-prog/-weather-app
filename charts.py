
from kivy.uix.widget import Widget
from kivy.graphics import Color, Line, Rectangle
from kivy.metrics import dp


class WeatherChart(Widget):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.values = []
        self.labels = []

        self.bind(
            pos=self.draw_chart,
            size=self.draw_chart
        )

    def set_data(self, values, labels=None):
        self.values = [
            float(v) for v in values
            if v is not None
        ]

        self.labels = labels or []
        self.draw_chart()

    def draw_chart(self, *args):

        self.canvas.clear()

        if len(self.values) < 2:
            return

        with self.canvas:
            Color(0.15, 0.35, 0.55, 1)

            Rectangle(
                pos=self.pos,
                size=self.size
            )

            minimum = min(self.values)
            maximum = max(self.values)

            if maximum == minimum:
                maximum += 1
                minimum -= 1

            margin = dp(15)

            width = self.width - margin * 2
            height = self.height - margin * 2

            points = []

            for i, value in enumerate(self.values):

                x = self.x + margin + (
                    width * i / (len(self.values) - 1)
                )

                y = self.y + margin + (
                    (value - minimum) /
                    (maximum - minimum) * height
                )

                points.extend([x, y])

            Color(0.35, 0.78, 1, 1)

            Line(
                points=points,
                width=dp(2.5),
                cap="round",
                joint="round"
            )

            Color(1, 0.75, 0.25, 1)

            for i in range(0, len(points), 2):
                x = points[i]
                y = points[i + 1]

                from kivy.graphics import Ellipse

                Ellipse(
                    pos=(x - dp(3), y - dp(3)),
                    size=(dp(6), dp(6))
                )

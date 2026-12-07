from kivy.uix.widget import Widget
from kivy.graphics import Color, Line, Ellipse
from kivy.metrics import dp


class WeatherChart(Widget):
    """Minimal luminous temperature curve that sits naturally on glass."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.values = []
        self.labels = []
        self.bind(pos=self.draw_chart, size=self.draw_chart)

    def set_data(self, values, labels=None):
        self.values = [float(v) for v in values if v is not None]
        self.labels = labels or []
        self.draw_chart()

    def draw_chart(self, *args):
        self.canvas.clear()
        if len(self.values) < 2 or self.width <= 0 or self.height <= 0:
            return
        with self.canvas:
            margin = dp(15)
            left, bottom = self.x + margin, self.y + margin
            width, height = self.width - margin * 2, self.height - margin * 2
            # Quiet guide lines; no opaque chart panel over the glass card.
            Color(.72, .81, .94, .13)
            for fraction in (.25, .50, .75):
                gy = bottom + height * fraction
                Line(points=[left, gy, left + width, gy], width=.65)
            minimum, maximum = min(self.values), max(self.values)
            if maximum == minimum:
                maximum += 1
                minimum -= 1
            points = []
            for i, value in enumerate(self.values):
                px = left + width * i / (len(self.values) - 1)
                py = bottom + ((value - minimum) / (maximum - minimum)) * height
                points.extend([px, py])
            Color(.91, .72, .43, .95)
            Line(points=points, width=dp(2.4), cap="round", joint="round")
            # Gold points mark the hourly readings.
            for i in range(0, len(points), 2):
                px, py = points[i], points[i + 1]
                Color(.98, .86, .65, .95)
                Ellipse(pos=(px - dp(2.2), py - dp(2.2)),
                        size=(dp(4.4), dp(4.4)))
